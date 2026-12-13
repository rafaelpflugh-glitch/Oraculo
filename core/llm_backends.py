# -*- coding: utf-8 -*-
"""
ORÁCULO // MOTOR DE BACKEND HÍBRIDO 3 CAMADAS (v28.0)
Suporta:
- Camada 2 Local:
  1. Ollama Local (http://localhost:11434/api/chat) com:
     * Modo Turbo (think=False) vs Modo Deep (think=True) automático no Qwen3
     * Teto anti-loop de raciocínio (num_predict) + 8192 contexto 100% GPU RX 6600
     * Auto-compactação de histórico preservando prefixo estático (KV-Cache hit!)
  2. llama-server / llama.cpp OpenAI-compatible API (http://localhost:8080/v1/chat/completions)
- Camada 3 Escalonamento Grátis (@nuvem / /escalar):
  * FreeLLMAPI local (http://127.0.0.1:31415/v1)
  * NVIDIA NIM gratuito (https://integrate.api.nvidia.com/v1)
  * OpenRouter / Google Colab 96GB / qualquer servidor OpenAI-compatible
"""

import json
import re
import requests

DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_LLAMA_SERVER_URL = "http://localhost:8080"
DEFAULT_CLOUD_URL = "http://127.0.0.1:31415/v1"  # FreeLLMAPI padrão

CLOUD_PRESETS = {
    "freellmapi": {"url": "http://127.0.0.1:31415/v1", "model": "auto", "needs_key": False},
    "easycli": {"url": "http://127.0.0.1:8317/v1", "model": "auto", "needs_key": False},
    "nvidia": {"url": "https://integrate.api.nvidia.com/v1", "model": "meta/llama-3.3-70b-instruct", "needs_key": True},
    "openrouter": {"url": "https://openrouter.ai/api/v1", "model": "meta-llama/llama-3.3-70b-instruct:free", "needs_key": True},
    "strata": {"url": "http://127.0.0.1:8080/v1", "model": "local-gguf", "needs_key": False},
    "kaggle": {"url": "http://127.0.0.1:8080/v1", "model": "local-gguf", "needs_key": False},
    "colab": {"url": "http://127.0.0.1:8080/v1", "model": "local-gguf", "needs_key": False},
}


def check_ollama_online(base_url: str = DEFAULT_OLLAMA_URL) -> tuple[bool, list[str]]:
    try:
        res = requests.get(f"{base_url.rstrip('/')}/api/tags", timeout=0.6)
        if res.status_code == 200:
            return True, [m["name"] for m in res.json().get("models", [])]
    except Exception:
        pass
    return False, []


def check_llama_server_online(base_url: str = DEFAULT_LLAMA_SERVER_URL) -> tuple[bool, list[str]]:
    try:
        clean = base_url.rstrip("/")
        url = f"{clean}/models" if clean.endswith("/v1") else f"{clean}/v1/models"
        res = requests.get(url, timeout=0.35)
        if res.status_code == 200:
            data = res.json()
            models = [m.get("id", "local-gguf") for m in data.get("data", [])]
            return True, models or ["local-gguf"]
    except Exception:
        pass
    return False, []


def compact_history(messages: list[dict], max_turns: int = 12, max_tool_chars: int = 2400) -> list[dict]:
    """
    Preserva intacta a primeira mensagem `system` (para 100% de reaproveitamento do KV-Cache na GPU)
    e compacta mensagens/outputs de ferramentas antigos para economizar tokens e acelerar o prefill.
    """
    if not messages:
        return []
    head = messages[0] if messages[0].get("role") == "system" else None
    body = messages[1:] if head else list(messages)

    if len(body) > max_turns:
        dropped = body[:-max_turns]
        kept = body[-max_turns:]
        summary_bits = []
        for m in dropped:
            if m.get("role") in {"user", "assistant"}:
                txt = str(m.get("content", "")).strip().replace("\n", " ")[:120]
                if txt:
                    summary_bits.append(f"- {m['role']}: {txt}")
        compact_note = {
            "role": "system",
            "content": "[RESUMO COMPACTO DE TURNOS ANTERIORES]:\n" + "\n".join(summary_bits[-6:]),
        }
        body = [compact_note] + kept

    cleaned_body = []
    for idx, m in enumerate(body):
        copy_m = dict(m)
        # Trunca outputs gigantes de ferramentas antigas mantendo as últimas 2 íntegras
        if copy_m.get("role") == "tool" and idx < len(body) - 2:
            c = str(copy_m.get("content", ""))
            if len(c) > max_tool_chars:
                copy_m["content"] = c[:max_tool_chars] + "\n...[saída compactada para economizar contexto]"
        cleaned_body.append(copy_m)

    return ([head] + cleaned_body) if head else cleaned_body


def should_use_deep_thinking(user_input: str, force_mode: str = "auto") -> bool:
    """
    Decide se o qwen3:8b deve ligar `think=True` (raciocínio profundo) ou `think=False` (Modo Turbo 2x-3x mais rápido).
    """
    fm = (force_mode or "auto").lower().strip()
    if fm == "turbo":
        return False
    if fm == "deep":
        return True
    t = (user_input or "").lower()
    deep_triggers = [
        "debug", "corrigir", "refator", "arquitetura", "crie um projeto", "fabrica", "fábrica",
        "engenharia reversa", "explique detalhadamente", "analise profunda", "análise profunda",
        "otimize", "algoritmo", "complexo", "por que falha", "compare", "planeje"
    ]
    return len(t) > 180 or any(k in t for k in deep_triggers)


def has_sensitive_secrets(text: str) -> bool:
    """Detecta possíveis chaves de API, senhas ou tokens privados antes de escalar para nuvem externa."""
    patterns = [
        r"sk-[a-zA-Z0-9]{20,}",
        r"ghp_[a-zA-Z0-9]{20,}",
        r"AIza[0-9A-Za-z\-_]{30,}",
        r"nvapi-[a-zA-Z0-9\-_]{20,}",
        r"BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY",
    ]
    return any(re.search(p, text or "") for p in patterns)


def _format_messages_for_openai(messages: list[dict]) -> list[dict]:
    formatted = []
    for idx, m in enumerate(messages):
        role = m.get("role", "user")
        if role == "assistant" and m.get("tool_calls"):
            oai_tcs = []
            for j, tc in enumerate(m["tool_calls"]):
                fn = tc.get("function", {})
                args = fn.get("arguments", {})
                args_str = json.dumps(args, ensure_ascii=False) if isinstance(args, dict) else str(args)
                oai_tcs.append({
                    "id": tc.get("id", f"call_{idx}_{j}"),
                    "type": "function",
                    "function": {"name": fn.get("name", ""), "arguments": args_str},
                })
            formatted.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": oai_tcs})
        elif role == "tool":
            formatted.append({
                "role": "tool",
                "tool_call_id": m.get("tool_call_id", f"call_{idx}"),
                "name": m.get("name", "tool"),
                "content": str(m.get("content", "")),
            })
        else:
            formatted.append({"role": role, "content": str(m.get("content", ""))})
    return formatted


def chat_completion_openai_compat(
    messages: list[dict],
    base_url: str,
    model: str,
    api_key: str = "",
    tools: list[dict] | None = None,
    timeout: int = 120,
    max_tokens: int = 2048,
    backend_label: str = "openai-compat",
) -> dict:
    clean = base_url.rstrip("/")
    url = f"{clean}/chat/completions" if clean.endswith("/v1") else f"{clean}/v1/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model or "auto",
        "messages": _format_messages_for_openai(messages),
        "temperature": 0.25,
        "max_tokens": max_tokens,
        "stream": False,
    }
    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    res = requests.post(url, headers=headers, json=payload, timeout=timeout)
    if res.status_code >= 400 and tools:
        # Alguns provedores gratuitos não suportam parâmetro `tools` — faz fallback limpo
        payload.pop("tools", None)
        payload.pop("tool_choice", None)
        res = requests.post(url, headers=headers, json=payload, timeout=timeout)
    res.raise_for_status()
    data = res.json()
    msg = data.get("choices", [{}])[0].get("message", {})
    return {
        "content": msg.get("content") or "",
        "tool_calls": msg.get("tool_calls") or [],
        "backend": backend_label,
        "model": data.get("model", model),
    }


def _convert_schema_to_gemini(schema: dict) -> dict:
    """Converte um JSON Schema de parâmetros OpenAI/Ollama para o formato esperado pela Gemini API v1beta."""
    if not isinstance(schema, dict):
        return {"type": "OBJECT", "properties": {}}
    type_map = {
        "object": "OBJECT",
        "string": "STRING",
        "integer": "INTEGER",
        "number": "NUMBER",
        "boolean": "BOOLEAN",
        "array": "ARRAY",
    }
    raw_t = str(schema.get("type", "object")).lower()
    out = {"type": type_map.get(raw_t, "STRING")}
    if "description" in schema:
        out["description"] = str(schema["description"])
    if raw_t == "object":
        props = schema.get("properties", {}) or {}
        out["properties"] = {k: _convert_schema_to_gemini(v) for k, v in props.items()}
        if schema.get("required"):
            out["required"] = list(schema["required"])
    elif raw_t == "array":
        out["items"] = _convert_schema_to_gemini(schema.get("items", {"type": "string"}))
    return out


def chat_completion_gemini_native(
    messages: list[dict],
    api_key: str,
    model: str = "gemini-3.8-flash",
    tools: list[dict] | None = None,
    timeout: int = 120,
    max_tokens: int = 4096,
) -> dict:
    """
    Chama diretamente a Google AI Studio Gemini API v1beta com suporte nativo completo a
    Function Calling (functionDeclarations -> functionCall -> functionResponse).
    """
    key = (api_key or "").strip()
    if not key:
        raise ValueError("Chave Gemini API (Google AI Studio) não configurada. Cole sua chave em Config no HUD.")

    model_id = (model or "gemini-3.8-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={key}"

    sys_parts = []
    contents = []

    for m in messages:
        role = m.get("role", "user")
        content_txt = str(m.get("content") or "")
        if role == "system":
            if content_txt.strip():
                sys_parts.append(content_txt.strip())
        elif role == "user":
            contents.append({"role": "user", "parts": [{"text": content_txt}]})
        elif role == "assistant":
            parts = []
            if content_txt.strip():
                parts.append({"text": content_txt})
            for tc in (m.get("tool_calls") or []):
                fn = tc.get("function", {})
                args_val = fn.get("arguments", {})
                if isinstance(args_val, str):
                    try:
                        args_val = json.loads(args_val) if args_val.strip() else {}
                    except Exception:
                        args_val = {}
                parts.append({"functionCall": {"name": fn.get("name", ""), "args": args_val}})
            if parts:
                contents.append({"role": "model", "parts": parts})
        elif role == "tool":
            t_name = m.get("name") or "tool"
            contents.append({
                "role": "user",
                "parts": [{"functionResponse": {"name": t_name, "response": {"output": content_txt}}}],
            })

    payload = {
        "contents": contents or [{"role": "user", "parts": [{"text": "Olá"}]}],
        "generationConfig": {
            "temperature": 0.25,
            "maxOutputTokens": max_tokens,
        },
    }
    if sys_parts:
        payload["systemInstruction"] = {"parts": [{"text": "\n\n".join(sys_parts)}]}

    if tools:
        decls = []
        for t in tools:
            fn = t.get("function", {})
            if not fn.get("name"):
                continue
            decl = {
                "name": fn["name"],
                "description": fn.get("description", ""),
            }
            params = fn.get("parameters") or {}
            if params.get("properties"):
                decl["parameters"] = _convert_schema_to_gemini(params)
            decls.append(decl)
        if decls:
            payload["tools"] = [{"functionDeclarations": decls}]

    res = requests.post(url, headers={"Content-Type": "application/json"}, json=payload, timeout=(10, timeout))
    if res.status_code != 200:
        raise RuntimeError(f"Gemini HTTP {res.status_code}: {res.text[:400]}")

    data = res.json()
    cand = (data.get("candidates") or [{}])[0]
    parts = cand.get("content", {}).get("parts", []) or []

    text_chunks = []
    tool_calls = []
    for idx, p in enumerate(parts):
        if "text" in p and p["text"] and not p.get("thought"):
            text_chunks.append(p["text"])
        if "functionCall" in p:
            fc = p["functionCall"]
            tool_calls.append({
                "id": f"gemini_call_{idx}",
                "type": "function",
                "function": {
                    "name": fc.get("name", ""),
                    "arguments": fc.get("args", {}) or {},
                },
            })

    return {
        "content": "\n".join(text_chunks).strip(),
        "tool_calls": tool_calls,
        "backend": "gemini-frontier",
        "model": model_id,
    }


def chat_completion_auto_cascade(
    messages: list[dict],
    local_model: str,
    tools: list[dict] | None = None,
    ollama_url: str = DEFAULT_OLLAMA_URL,
    llama_server_url: str = DEFAULT_LLAMA_SERVER_URL,
    gemini_api_key: str = "",
    gemini_model: str = "gemini-3.8-flash",
    nvidia_api_key: str = "",
    nvidia_model: str = "meta/llama-3.3-70b-instruct",
    openrouter_api_key: str = "",
    openrouter_model: str = "meta-llama/llama-3.3-70b-instruct:free",
    cloud_url: str = DEFAULT_CLOUD_URL,
    cloud_api_key: str = "",
    cloud_model: str = "auto",
    think: bool | None = None,
    max_tokens: int = 3072,
    timeout: int = 90,
) -> dict:
    """
    Cascata Multi-Provedor com Auto-Fallback Infinito (inspirado em EasyCLI First-Fill):
      1. Google Gemini Frontier (AI Studio Free)
      2. NVIDIA NIM Free API
      3. OpenRouter Free Tier
      4. EasyCLI / FreeLLMAPI Proxy Local (se ativo)
      5. RX 6600 Local (Ollama / llama-server) — rede de segurança 100% soberana offline!
    Se detectar segredos privados no prompt, pula todos os provedores externos e vai direto pro Local.
    """
    compacted = compact_history(messages)
    last_user = next((str(m.get("content", "")) for m in reversed(compacted) if m.get("role") == "user"), "")
    has_secret = has_sensitive_secrets(last_user)
    fallback_trace: list[str] = []

    if not has_secret:
        # 1. Google Gemini Frontier
        if (gemini_api_key or "").strip():
            try:
                res = chat_completion_gemini_native(
                    messages=compacted,
                    api_key=gemini_api_key,
                    model=gemini_model or "gemini-2.5-flash",
                    tools=tools,
                    timeout=timeout,
                    max_tokens=max(max_tokens, 3072),
                )
                res["backend"] = "cascade:gemini"
                res["fallback_trace"] = fallback_trace
                return res
            except Exception as e:
                fallback_trace.append(f"gemini falhou ({str(e)[:80]})")

        # 2. NVIDIA NIM Free
        if (nvidia_api_key or "").strip():
            try:
                res = chat_completion_openai_compat(
                    messages=compacted,
                    base_url="https://integrate.api.nvidia.com/v1",
                    model=nvidia_model or "meta/llama-3.3-70b-instruct",
                    api_key=nvidia_api_key.strip(),
                    tools=tools,
                    timeout=timeout,
                    max_tokens=max_tokens,
                    backend_label="cascade:nvidia-nim",
                )
                res["fallback_trace"] = fallback_trace
                return res
            except Exception as e:
                fallback_trace.append(f"nvidia falhou ({str(e)[:80]})")

        # 3. OpenRouter Free
        if (openrouter_api_key or "").strip():
            try:
                res = chat_completion_openai_compat(
                    messages=compacted,
                    base_url="https://openrouter.ai/api/v1",
                    model=openrouter_model or "meta-llama/llama-3.3-70b-instruct:free",
                    api_key=openrouter_api_key.strip(),
                    tools=tools,
                    timeout=timeout,
                    max_tokens=max_tokens,
                    backend_label="cascade:openrouter-free",
                )
                res["fallback_trace"] = fallback_trace
                return res
            except Exception as e:
                fallback_trace.append(f"openrouter falhou ({str(e)[:80]})")

        # 4. Proxy local EasyCLI / FreeLLMAPI (tenta rápido se estiver online)
        if cloud_url and any(h in cloud_url for h in ("127.0.0.1", "localhost")):
            proxy_ok, _ = check_llama_server_online(cloud_url)
            if proxy_ok:
                try:
                    res = chat_completion_openai_compat(
                        messages=compacted,
                        base_url=cloud_url,
                        model=cloud_model or "auto",
                        api_key=cloud_api_key or "",
                        tools=tools,
                        timeout=timeout,
                        max_tokens=max_tokens,
                        backend_label="cascade:local-proxy",
                    )
                    res["fallback_trace"] = fallback_trace
                    return res
                except Exception as e:
                    fallback_trace.append(f"proxy local falhou ({str(e)[:80]})")
    else:
        fallback_trace.append("sentry: segredo detectado -> roteado para RX 6600 Local")

    # 5. Rede de Segurança Soberana: RX 6600 Local (Ollama / llama-server)
    # Garante que nunca tentamos chamar Ollama com um nome de modelo de nuvem (ex: gemini-3.8-flash -> 404)
    safe_local_model = local_model
    ol_ok, ol_models = check_ollama_online(ollama_url)
    if ol_ok and ol_models and safe_local_model not in ol_models:
        safe_local_model = ol_models[0]

    res = chat_completion_unified(
        messages=compacted,
        model=safe_local_model,
        tools=tools,
        backend="auto",
        ollama_url=ollama_url,
        llama_server_url=llama_server_url,
        think=think,
        max_tokens=min(max_tokens, 2048),
        timeout=timeout,
    )
    res["backend"] = f"cascade:local({res.get('backend', 'ollama')})"
    res["fallback_trace"] = fallback_trace
    return res


def chat_completion_unified(
    messages: list[dict],
    model: str,
    tools: list[dict] | None = None,
    backend: str = "auto",
    ollama_url: str = DEFAULT_OLLAMA_URL,
    llama_server_url: str = DEFAULT_LLAMA_SERVER_URL,
    cloud_url: str = DEFAULT_CLOUD_URL,
    cloud_api_key: str = "",
    cloud_model: str = "auto",
    gemini_api_key: str = "",
    gemini_model: str = "gemini-3.8-flash",
    nvidia_api_key: str = "",
    openrouter_api_key: str = "",
    think: bool | None = None,
    max_tokens: int = 1536,
    timeout: int = 120,
) -> dict:
    """
    Chama o motor configurado ('ollama', 'llama_server', 'gemini', 'cloud', 'cascade' ou 'auto').
    Inclui compactação automática de contexto e trava anti-loop (`num_predict` / `max_tokens`).
    """
    if backend == "cascade":
        return chat_completion_auto_cascade(
            messages=messages,
            local_model=model,
            tools=tools,
            ollama_url=ollama_url,
            llama_server_url=llama_server_url,
            gemini_api_key=gemini_api_key,
            gemini_model=gemini_model,
            nvidia_api_key=nvidia_api_key,
            openrouter_api_key=openrouter_api_key,
            cloud_url=cloud_url,
            cloud_api_key=cloud_api_key,
            cloud_model=cloud_model,
            think=think,
            max_tokens=max_tokens,
            timeout=timeout,
        )

    compacted = compact_history(messages)
    chosen_backend = backend
    chosen_model = model

    if chosen_backend == "gemini":
        last_user = next((str(m.get("content", "")) for m in reversed(compacted) if m.get("role") == "user"), "")
        if has_sensitive_secrets(last_user):
            return {
                "content": "[SENTRY PRIVACIDADE]: Possível chave/token privado detectado no texto. Envio para Gemini bloqueado — execute localmente no qwen3:8b.",
                "tool_calls": [],
                "backend": "sentry-blocked",
                "model": "local-guard",
            }
        return chat_completion_gemini_native(
            messages=compacted,
            api_key=gemini_api_key,
            model=gemini_model or "gemini-2.5-flash",
            tools=tools,
            timeout=timeout,
            max_tokens=max(max_tokens, 3072),
        )

    if chosen_backend == "cloud":
        # Proteção de privacidade: bloqueia envio acidental de chaves privadas para endpoints externos
        last_user = next((str(m.get("content", "")) for m in reversed(compacted) if m.get("role") == "user"), "")
        is_external = not any(h in cloud_url for h in ("127.0.0.1", "localhost"))
        if is_external and has_sensitive_secrets(last_user):
            return {
                "content": "[SENTRY PRIVACIDADE]: Possível chave/token privado detectado no texto. Envio para nuvem externa bloqueado — execute localmente no qwen3:8b.",
                "tool_calls": [],
                "backend": "sentry-blocked",
                "model": "local-guard",
            }
        return chat_completion_openai_compat(
            messages=compacted,
            base_url=cloud_url or DEFAULT_CLOUD_URL,
            model=cloud_model or "auto",
            api_key=cloud_api_key or "",
            tools=tools,
            timeout=timeout,
            max_tokens=max_tokens,
            backend_label="camada3-nuvem",
        )

    if chosen_backend == "auto":
        ol_ok, _ = check_ollama_online(ollama_url)
        if ol_ok:
            chosen_backend = "ollama"
        else:
            ls_ok, ls_models = check_llama_server_online(llama_server_url)
            if ls_ok:
                chosen_backend = "llama_server"
                chosen_model = ls_models[0]
            else:
                chosen_backend = "ollama"

    if chosen_backend == "llama_server":
        return chat_completion_openai_compat(
            messages=compacted,
            base_url=llama_server_url,
            model=chosen_model,
            tools=tools,
            timeout=timeout,
            max_tokens=max_tokens,
            backend_label="llama-server",
        )

    # Padrão: Ollama /api/chat (8192 contexto -> 100% GPU na RX 6600 8GB Vulkan + trava anti-loop num_predict)
    url = f"{ollama_url.rstrip('/')}/api/chat"
    payload = {
        "model": chosen_model,
        "messages": compacted,
        "stream": False,
        "options": {
            "num_ctx": 8192,
            "num_predict": max_tokens,
            "temperature": 0.25,
        },
    }
    # Controle inteligente Turbo (think=False) vs Deep (think=True) para modelos Qwen3 / raciocínio
    if think is not None and ("qwen3" in chosen_model.lower() or "deepseek-r1" in chosen_model.lower()):
        payload["think"] = bool(think)
    if tools:
        payload["tools"] = tools

    res = requests.post(url, json=payload, timeout=timeout)
    if res.status_code != 200 and tools:
        payload.pop("tools", None)
        res = requests.post(url, json=payload, timeout=timeout)
    res.raise_for_status()
    msg = res.json().get("message", {})
    mode_tag = "ollama-deep" if payload.get("think") is True else ("ollama-turbo" if payload.get("think") is False else "ollama")
    return {
        "content": msg.get("content") or "",
        "tool_calls": msg.get("tool_calls") or [],
        "backend": mode_tag,
        "model": chosen_model,
    }

# -*- coding: utf-8 -*-
"""
ORÁCULO v30.0 // MOTOR AGÊNTICO STREAMING DE 15 PASSOS (ESTILO ANTIGRAVITY)
Executa o loop ReAct autônomo emitindo eventos ao vivo (para SSE no HUD e Live no CMD):
- `status`: estado atual / especialista selecionado / cérebro ativo
- `tool_start`: ferramenta sendo acionada + argumentos
- `tool_done`: saída real da ferramenta + tempo em segundos
- `final`: resposta consolidada em Markdown + métricas totais
- `error`: erro tratado com orientação acionável
"""

import json
import os
import time
from typing import Generator

from core.cyberdeck_arsenal import (
    OLLAMA_BASE_URL,
    analyze_youtube_video_tool,
    clean_model_output,
    execute_tool_call,
    extract_fallback_tool_calls,
    get_available_ollama_models,
    get_base_manifest,
    get_manifest_for_tools,
    load_config,
    select_best_installed_model,
    sovereign_web_search,
)
from core.llm_backends import chat_completion_unified, should_use_deep_thinking
from core.specialists import route_to_specialist
from core.video_analyst import extract_youtube_urls
from core.workspace_engine import read_workspace_agent_instructions

PLAN_MODE_BLOCKED_TOOLS = {
    "patch_file",
    "write_project_file",
    "write_file",
    "disk_cache_clean",
    "organize_folder",
    "run_shell_command",
    "kali_cyberdeck_exec",
    "trigger_webhook",
    "run_software_factory",
    "opencode_delegate",
    "desktop_automation",
    "create_new_skill",
}


CASUAL_GREETINGS = {
    "oi", "olá", "ola", "eae", "e ai", "e aí", "fala", "salve", "bom dia",
    "boa tarde", "boa noite", "tudo bem", "tudo bem?", "blz", "beleza",
    "valeu", "obrigado", "obrigada", "tmj", "show", "ok", "massa", "test", "teste",
}


def _is_casual_chat(user_input: str, agent_override: str, specialist) -> bool:
    if agent_override and agent_override != "auto":
        return False
    low = (user_input or "").strip().lower().strip("!.?, ")
    if low in CASUAL_GREETINGS:
        return True
    # Conversa curta sem nenhum gatilho de especialista, URL ou caminho de arquivo
    if specialist is None and len(low) <= 60 and not any(tok in low for tok in ("http", ":\\", "/", "@", ".py", ".js", "nmap", "kali", "disco", "tela")):
        action_hints = ("crie", "criar", "faça", "faca", "rode", "execute", "abra", "abre", "leia", "edite", "audite", "busque", "pesquise", "limpe", "mostre", "liste")
        if not any(low.startswith(a) or f" {a} " in f" {low} " for a in action_hints):
            return True
    return False


def stream_magus_agent(
    history: list[dict],
    user_input: str,
    agent_override: str = "auto",
    brain_override: str = "",
    mode_override: str = "",
    max_steps: int = 15,
) -> Generator[dict, None, None]:
    t_global = time.perf_counter()
    cfg = load_config()
    active_ws = cfg.get("active_workspace", r"C:\ORACULO")
    brain_mode = (brain_override or cfg.get("brain_mode", "local") or "local").strip().lower()
    agent_mode = (mode_override or cfg.get("agent_mode", "build") or "build").strip().lower()
    if agent_mode not in {"build", "plan"}:
        agent_mode = "build"

    routed_input = user_input
    if agent_override and agent_override != "auto" and not user_input.lower().startswith(f"@{agent_override}"):
        routed_input = f"@{agent_override} {user_input}"

    specialist = route_to_specialist(routed_input)
    is_casual = _is_casual_chat(user_input, agent_override, specialist)
    if is_casual:
        specialist = None

    # 1. CAMADA 1 FAST-PATH (execução determinística direta)
    if specialist is not None and specialist.fast_path is not None:
        fast_res = specialist.fast_path(routed_input)
        if fast_res:
            yield {
                "type": "status",
                "agent": f"{specialist.badge} [CAMADA 1]",
                "model": "determinístico",
                "message": "Executando ferramenta determinística...",
            }
            yield {
                "type": "tool_done",
                "step": 1,
                "tool": "fast_path",
                "elapsed_s": round(time.perf_counter() - t_global, 2),
                "output": fast_res[:4000],
            }
            yield {
                "type": "final",
                "agent": f"{specialist.badge} [CAMADA 1]",
                "model": "determinístico",
                "elapsed_s": round(time.perf_counter() - t_global, 2),
                "content": fast_res,
                "tool_outputs": [{"tool": "fast_path", "output": fast_res[:4000]}],
            }
            return

    # Define cérebro e conjunto de ferramentas
    avail = get_available_ollama_models()
    if specialist and specialist.model_role == "cloud":
        brain_mode = "cloud"

    agent_name = specialist.badge if specialist else "ORÁCULO // MAGUS CORE"

    if brain_mode == "cascade":
        backend_pref = "cascade"
        role = specialist.model_role if specialist else "executor"
        selected_model = select_best_installed_model(role, avail, cfg)
        local_fallback_model = selected_model
        active_manifest = get_base_manifest()
        agent_name = f"{agent_name} [CASCATA AUTO-FALLBACK]"
    elif brain_mode == "gemini":
        backend_pref = "gemini"
        selected_model = cfg.get("gemini_model", "gemini-3.8-flash")
        local_fallback_model = select_best_installed_model("executor", avail, cfg)
        active_manifest = get_base_manifest()
        agent_name = f"{agent_name} [GEMINI API]"
    elif brain_mode == "cloud":
        backend_pref = "cloud"
        selected_model = cfg.get("cloud_model", "auto")
        local_fallback_model = select_best_installed_model("executor", avail, cfg)
        active_manifest = get_base_manifest()
        agent_name = f"{agent_name} [CAMADA 3]"
    else:
        backend_pref = cfg.get("llm_backend", "auto")
        role = specialist.model_role if specialist else "executor"
        selected_model = select_best_installed_model(role, avail, cfg)
        local_fallback_model = selected_model
        if is_casual:
            active_manifest = None
        else:
            active_manifest = get_manifest_for_tools(specialist.allowed_tools) if specialist else get_base_manifest()

    if is_casual:
        agent_name = "MAGUS TECHNOMANCER"

    if agent_mode == "plan" and active_manifest:
        active_manifest = [
            t for t in active_manifest
            if t.get("function", {}).get("name") not in PLAN_MODE_BLOCKED_TOOLS
        ]
        agent_name = f"{agent_name} [MODO PLAN]"

    yield {
        "type": "status",
        "agent": agent_name,
        "model": selected_model,
        "workspace": active_ws,
        "message": f"Respondendo..." if is_casual else f"Modo: {agent_mode.upper()} • Workspace: {active_ws} • Cérebro: {selected_model}",
    }

    working_hist = list(history)
    if not is_casual:
        if agent_mode == "plan":
            ws_context = (
                f"[WORKSPACE ATIVO]: {active_ws}\n"
                f"[MODO PLAN ATIVO — SOMENTE LEITURA]: Ferramentas de escrita/alteração estão travadas. "
                f"Inspecione arquivos com list_dir, find_files, grep_search, read_lines e repo_knowledge_graph, "
                f"e entregue um plano técnico objetivo passo a passo aguardando aprovação para mudar para BUILD."
            )
        else:
            ws_context = (
                f"[WORKSPACE ATIVO]: {active_ws}\n"
                f"Você opera como um engenheiro/agente autônomo em modo BUILD: planeje, inspecione arquivos reais "
                f"com list_dir/find_files/grep_search/read_lines/repo_knowledge_graph, faça edições cirúrgicas com patch_file "
                f"(que grava snapshot automático para /undo), execute comandos e verifique resultados antes de concluir. "
                f"Quando uma ferramenta retornar números ou fatos reais (CPU, RAM, discos, portas, arquivos), cite os valores exatos na resposta."
            )

        agents_md_txt = read_workspace_agent_instructions(active_ws)
        if agents_md_txt:
            ws_context += f"\n\n{agents_md_txt}"
        if specialist and specialist.instructions:
            ws_context += f"\n\n[ESPECIALISTA ATIVO: @{specialist.id}]\n{specialist.instructions}"
        working_hist.append({"role": "system", "content": ws_context})

    tool_outputs = []

    # Pré-extração automática de links do YouTube (até 12 vídeos em paralelo!)
    yt_urls = extract_youtube_urls(user_input)
    if yt_urls:
        yield {
            "type": "tool_start",
            "step": 1,
            "tool": "analyze_youtube_video",
            "args": {"urls": yt_urls},
        }
        t_yt = time.perf_counter()
        yt_data = analyze_youtube_video_tool({"url": " ".join(yt_urls), "save_note": True})
        yt_dt = round(time.perf_counter() - t_yt, 2)
        tool_outputs.append({"tool": "analyze_youtube_video", "output": yt_data[:4000]})
        yield {
            "type": "tool_done",
            "step": 1,
            "tool": "analyze_youtube_video",
            "elapsed_s": yt_dt,
            "output": yt_data[:4000],
        }
        working_hist.append({
            "role": "system",
            "content": (
                f"[DADOS REAIS EXTRAÍDOS DO YOUTUBE]:\n{yt_data}\n\n"
                f"Faça uma análise técnica completa em português do Brasil (avalie utilidade e compatibilidade com RX 6600 8GB / 16GB RAM)."
            ),
        })
        active_manifest = None

    # Pré-busca Web Soberana quando acionado o @pesquisador para dados em tempo real
    elif specialist and specialist.use_web_presearch and any(
        k in user_input.lower() for k in ("clima", "tempo hoje", "notícia", "noticia", "manchete", "cotação", "cve-", "pesquise", "busque")
    ):
        yield {"type": "tool_start", "step": 1, "tool": "sovereign_web_search", "args": {"query": user_input}}
        t_w = time.perf_counter()
        web_data = sovereign_web_search(user_input)
        tool_outputs.append({"tool": "sovereign_web_search", "output": web_data[:4000]})
        yield {
            "type": "tool_done",
            "step": 1,
            "tool": "sovereign_web_search",
            "elapsed_s": round(time.perf_counter() - t_w, 2),
            "output": web_data[:4000],
        }
        working_hist.append({
            "role": "system",
            "content": f"[DADOS WEB EM TEMPO REAL]:\n{web_data}\nUse esses fatos para responder em português.",
        })

    use_deep = should_use_deep_thinking(user_input, cfg.get("thinking_mode", "auto"))
    llama_url = cfg.get("llama_server_url", "http://localhost:8080")
    cloud_url = cfg.get("cloud_url", "http://127.0.0.1:31415/v1")
    cloud_key = cfg.get("cloud_api_key", "")
    cloud_model = cfg.get("cloud_model", "auto")
    gemini_key = cfg.get("gemini_api_key", "")
    gemini_model = cfg.get("gemini_model", "gemini-3.8-flash")
    nvidia_key = cfg.get("nvidia_api_key", "")
    openrouter_key = cfg.get("openrouter_api_key", "")

    # Modelos locais 8B funcionam melhor com limite de 6 passos; Gemini/Cloud/Cascade suportam até 15 passos!
    effective_max_steps = max_steps if brain_mode in {"gemini", "cloud", "cascade"} else min(max_steps, 6)
    active_backend_label = backend_pref
    seen_calls = set()
    final_text = ""

    for step in range(1, effective_max_steps + 1):
        yield {
            "type": "status",
            "agent": agent_name,
            "model": selected_model,
            "message": f"Passo {step}/{effective_max_steps} — raciocinando...",
        }
        try:
            resp = chat_completion_unified(
                messages=working_hist,
                model=local_fallback_model if backend_pref == "cascade" else selected_model,
                tools=active_manifest,
                backend=backend_pref,
                ollama_url=OLLAMA_BASE_URL,
                llama_server_url=llama_url,
                cloud_url=cloud_url,
                cloud_api_key=cloud_key,
                cloud_model=cloud_model,
                gemini_api_key=gemini_key,
                gemini_model=gemini_model,
                nvidia_api_key=nvidia_key,
                openrouter_api_key=openrouter_key,
                think=use_deep,
                max_tokens=2048 if brain_mode == "local" else 4096,
                timeout=120,
            )
            selected_model = resp.get("model", selected_model)
            active_backend_label = resp.get("backend", backend_pref)
            tcs = resp.get("tool_calls", []) or []
            raw_content = resp.get("content", "") or ""
        except Exception as e:
            err_msg = str(e)
            if brain_mode == "gemini":
                err_msg = (
                    f"[GEMINI FRONTIER]: {e}\n\n"
                    f"Clique em **⚙ Config** no topo do HUD e informe sua chave do Google AI Studio "
                    f"(https://aistudio.google.com/apikey) para ativar o cérebro Gemini Frontier!"
                )
            elif brain_mode == "cloud":
                err_msg = (
                    f"[CAMADA 3 INDISPONÍVEL ({cloud_url})]: {e}\n\n"
                    f"Inicie o FreeLLMAPI (`npx freellmapi launch --url http://127.0.0.1:31415 --model auto`) "
                    f"ou configure NVIDIA NIM / Strata / Kaggle em **⚙️ Chaves & Motor**."
                )
            yield {"type": "error", "agent": agent_name, "model": selected_model, "message": err_msg}
            return

        if not tcs and raw_content:
            tcs = extract_fallback_tool_calls(raw_content)

        if not tcs:
            final_text = clean_model_output(raw_content)
            break

        # Normaliza e filtra chamadas repetidas
        normalized_tcs = []
        for tc in tcs:
            fn = tc.get("function", {})
            fn_name = fn.get("name", "")
            args_val = fn.get("arguments", {})
            if isinstance(args_val, str):
                try:
                    args_val = json.loads(args_val) if args_val.strip() else {}
                except Exception:
                    args_val = {"command": args_val}
            sig_key = f"{fn_name}::{json.dumps(args_val, sort_keys=True, ensure_ascii=False)}"
            if sig_key in seen_calls:
                continue
            seen_calls.add(sig_key)
            normalized_tcs.append({"function": {"name": fn_name, "arguments": args_val}})

        if not normalized_tcs:
            final_text = clean_model_output(raw_content)
            break

        working_hist.append({"role": "assistant", "content": raw_content if brain_mode == "gemini" else "", "tool_calls": normalized_tcs})

        for tc in normalized_tcs:
            fn_name = tc["function"]["name"]
            fn_args = tc["function"]["arguments"]
            yield {"type": "tool_start", "step": step, "tool": fn_name, "args": fn_args}
            t_tool = time.perf_counter()
            if agent_mode == "plan" and fn_name in PLAN_MODE_BLOCKED_TOOLS:
                out_str = f"[MODO PLAN — BLOQUEADO]: A ferramenta '{fn_name}' modifica arquivos ou estado. Proponha a alteração no plano sem executá-la."
            else:
                out_str = execute_tool_call(tc, verbose=False)
            dt_tool = round(time.perf_counter() - t_tool, 2)
            tool_outputs.append({"tool": fn_name, "output": str(out_str)[:4000]})
            yield {
                "type": "tool_done",
                "step": step,
                "tool": fn_name,
                "elapsed_s": dt_tool,
                "output": str(out_str)[:4000],
            }
            working_hist.append({"role": "tool", "content": str(out_str), "name": fn_name})

    if not final_text and tool_outputs:
        try:
            resp_f = chat_completion_unified(
                messages=working_hist,
                model=local_fallback_model if backend_pref == "cascade" else selected_model,
                tools=None,
                backend=backend_pref,
                ollama_url=OLLAMA_BASE_URL,
                llama_server_url=llama_url,
                cloud_url=cloud_url,
                cloud_api_key=cloud_key,
                cloud_model=cloud_model,
                gemini_api_key=gemini_key,
                gemini_model=gemini_model,
                nvidia_api_key=nvidia_key,
                openrouter_api_key=openrouter_key,
                think=False,
                max_tokens=2048,
                timeout=120,
            )
            final_text = clean_model_output(resp_f.get("content", ""))
        except Exception:
            final_text = "\n\n".join([f"**[{t['tool']}]**:\n{t['output']}" for t in tool_outputs])

    yield {
        "type": "final",
        "agent": f"{agent_name} ({active_backend_label})",
        "model": selected_model,
        "elapsed_s": round(time.perf_counter() - t_global, 2),
        "content": final_text or "[Operação concluída.]",
        "tool_outputs": tool_outputs,
    }

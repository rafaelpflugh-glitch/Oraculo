# -*- coding: utf-8 -*-
"""
ORÁCULO // CONECTOR DE WEBHOOKS & AUTOMAÇÃO EXTERNA (v34.0)
Permite ao Oráculo acionar fluxos externos em n8n, Zapier, Make, Discord, Slack ou APIs próprias,
com guarda de privacidade Sentry (bloqueia vazamento acidental de chaves/tokens) e registro no Ledger.
"""

import json
import time
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import requests

from core.llm_backends import has_sensitive_secrets

BLOCKED_HOSTS = {
    "169.254.169.254",
    "metadata.google.internal",
    "metadata.goog",
}


def trigger_webhook(
    url: str,
    event: str = "oraculo_event",
    payload: Optional[Dict[str, Any]] = None,
    method: str = "POST",
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 15,
) -> str:
    """
    Dispara uma requisição HTTP JSON para um webhook (n8n, Zapier, Make, Discord, Slack ou API local).
    """
    raw_url = (url or "").strip()
    if not raw_url.startswith(("http://", "https://")):
        return "[WEBHOOK ERRO]: URL inválida. Informe um endereço começando com `http://` ou `https://`."

    parsed = urlparse(raw_url)
    host = (parsed.hostname or "").lower()
    if not host or host in BLOCKED_HOSTS:
        return f"[SENTRY WEBHOOK BLOQUEADO]: Host `{host}` não permitido por política de segurança."

    body: Dict[str, Any] = {
        "source": "ORACULO // sIC mAGUS tECHNOMANCER",
        "event": (event or "oraculo_event").strip(),
        "timestamp": int(time.time()),
    }

    if isinstance(payload, dict):
        # Compatibilidade direta com Discord/Slack se o usuário passar `content` ou `text`
        if "content" in payload or "text" in payload:
            body = dict(payload)
        else:
            body["data"] = payload
    elif isinstance(payload, str) and payload.strip():
        try:
            parsed_p = json.loads(payload)
            body = parsed_p if isinstance(parsed_p, dict) else {**body, "message": payload}
        except Exception:
            if "discord.com/api/webhooks" in raw_url.lower():
                body = {"content": payload.strip()}
            else:
                body["message"] = payload.strip()

    serialized = json.dumps(body, ensure_ascii=False)
    is_local = host in {"localhost", "127.0.0.1", "::1"}
    if not is_local and has_sensitive_secrets(serialized):
        return (
            "[SENTRY PRIVACIDADE — WEBHOOK BLOQUEADO]: Detectada possível chave de API ou chave privada no payload. "
            "Envio externo cancelado para proteger suas credenciais."
        )

    req_headers = {"Content-Type": "application/json", "User-Agent": "Oraculo-Webhook-Bridge/1.0"}
    if isinstance(headers, dict):
        for k, v in headers.items():
            req_headers[str(k)] = str(v)

    verb = (method or "POST").strip().upper()
    if verb not in {"POST", "PUT", "PATCH", "GET"}:
        verb = "POST"

    t0 = time.perf_counter()
    req_kwargs: Dict[str, Any] = {"headers": req_headers, "timeout": timeout}
    if is_local:
        req_kwargs["proxies"] = {"http": None, "https": None}
    try:
        if verb == "GET":
            resp = requests.get(raw_url, params=body, **req_kwargs)
        else:
            resp = requests.request(verb, raw_url, json=body, **req_kwargs)
        dt = round(time.perf_counter() - t0, 2)
    except Exception as e:
        return f"[WEBHOOK ERRO DE CONEXÃO ({raw_url})]: {e}"

    preview = (resp.text or "").strip()[:800]
    status_icon = "✅" if 200 <= resp.status_code < 300 else "⚠️"
    return (
        f"## {status_icon} Webhook Disparado ({verb} `{resp.status_code}` em {dt}s)\n"
        f"- **Destino:** `{raw_url}`\n"
        f"- **Evento:** `{event}`\n"
        f"- **Resposta:**\n```\n{preview or '(corpo vazio)'}\n```"
    )

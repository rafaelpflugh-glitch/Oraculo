# -*- coding: utf-8 -*-
"""
ORÁCULO // sIC mAGUS tECHNOMANCER — SERVIDOR MCP (Model Context Protocol, JSON-RPC 2.0 via stdio)
Expõe o arsenal do Cyberdeck (Kali WSL2, Recon, SAST, Web Security Audit, Grafo de Código,
Memória SQLite, Skills, Discos e Visão de Tela) diretamente para o OpenCode ou qualquer cliente MCP!

Uso no `opencode.json`:
  "mcp": {
    "oraculo-cyberdeck": {
      "type": "local",
      "command": ["python", "C:\\ORACULO\\oraculo_mcp_server.py"],
      "enabled": true
    }
  }
"""

import json
import os
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

if sys.platform == "win32":
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from core.cyberdeck_arsenal import execute_tool_call, get_base_manifest

MCP_EXPOSED_TOOLS = {
    "kali_cyberdeck_exec",
    "network_recon",
    "web_security_audit",
    "code_security_audit",
    "repo_knowledge_graph",
    "disk_drives_status",
    "get_system_health",
    "search_core_memory",
    "store_core_memory",
    "skills_manager",
    "sovereign_web_search",
    "smart_web_scrape",
    "see_my_screen",
}

SERVER_INFO = {
    "name": "oraculo-cyberdeck",
    "version": "35.0.0",
}


def build_mcp_tools_list() -> list[dict]:
    tools = []
    for item in get_base_manifest():
        fn = item.get("function", {})
        name = fn.get("name", "")
        if name not in MCP_EXPOSED_TOOLS:
            continue
        params = fn.get("parameters") or {"type": "object", "properties": {}}
        tools.append({
            "name": name,
            "description": fn.get("description", ""),
            "inputSchema": params,
        })
    return tools


def handle_jsonrpc_message(msg: dict) -> dict | None:
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    # Notificações sem `id` não exigem resposta
    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": build_mcp_tools_list()},
        }

    if method == "tools/call":
        t_name = str(params.get("name", "")).strip()
        t_args = params.get("arguments") or {}
        if t_name not in MCP_EXPOSED_TOOLS:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"[MCP ERRO]: Ferramenta '{t_name}' não exposta pelo servidor oraculo-cyberdeck."}],
                    "isError": True,
                },
            }
        try:
            output = execute_tool_call({"function": {"name": t_name, "arguments": t_args}}, verbose=False)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": str(output)}],
                    "isError": False,
                },
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"[MCP ERRO EXECUÇÃO]: {e}"}],
                    "isError": True,
                },
            }

    if req_id is None:
        return None

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        resp = handle_jsonrpc_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    serve_stdio()

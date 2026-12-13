# ORÁCULO // sIC mAGUS tECHNOMANCER — AGENTS.md

Instruções compartilhadas para agentes de código (**ORÁCULO** e **OpenCode**) trabalhando em `C:\ORACULO`.

## Identidade & Convenções
- **Nome oficial:** `ORÁCULO // sIC mAGUS tECHNOMANCER` (nunca usar "Jarvis" nem rótulos promocionais como "Grátis" ou "$0" na interface).
- **Idioma:** Português do Brasil nas respostas, logs de usuário e interface.
- **Estilo de UI:** Dark Minimalista Premium (`#0B0B0F` / `#16161D`, fonte sans-serif `15.5px`, acento roxo Technomancer `#A855F7`, zero poluição visual).

## Arquitetura Principal
- `magus_hud.py` + `ui/magus_hud.html`: Painel Web Flask + SSE streaming + histórico persistente SQLite (`core/chat_store.py`).
- `run_oraculo.py`: Terminal CMD com banner clássico `ORACULO` + Rich Markdown.
- `core/agent_stream.py`: Loop ReAct streaming (até 15 passos), modos `PLAN`/`BUILD` e injeção de `AGENTS.md`.
- `core/llm_backends.py`: Motor unificado (Ollama RX 6600, Cascata Auto-Fallback Gemini/NVIDIA/OpenRouter/Local, Gemini Frontier e Camada 3).
- `core/cyberdeck_arsenal.py`: Registro central de ferramentas + Kali WSL2 (`kali-linux` root) + Sentry Ledger SHA-256.
- `core/workspace_engine.py`: Ferramentas de projeto (`list_dir`, `find_files`, `grep_search`, `read_lines`, `patch_file`, `write_project_file`, `workspace_undo`).
- `core/skills_loader.py`: Carregador universal de `skills/<nome>/SKILL.md` com Gatekeeper SAST.
- `oraculo_mcp_server.py`: Servidor MCP (stdio JSON-RPC 2.0) expondo o Cyberdeck para o OpenCode.

## Regras de Segurança & Qualidade
- Nunca commitar chaves de API (`oraculo_config.json`, `.env`, tokens).
- Preferir edições cirúrgicas (`patch_file`) com validação via `python -m py_compile` antes de encerrar.
- Hardware de referência local: AMD Ryzen 5 5500, AMD Radeon RX 6600 (8 GB VRAM Vulkan, contexto 8192 para `qwen3.5:9b` com visão nativa), 16 GB RAM.

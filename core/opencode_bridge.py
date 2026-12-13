# -*- coding: utf-8 -*-
"""
ORÁCULO // PONTE OPENCODE CLI (v35.0)
Permite ao @coder delegar tarefas pesadas de engenharia de código diretamente para o
OpenCode CLI instalado no host (`opencode run ...`) dentro do Workspace ativo.
"""

import os
import shutil
import subprocess
import time


def find_opencode_executable() -> str:
    for cand in ("opencode", "opencode.cmd", "opencode.exe"):
        found = shutil.which(cand)
        if found:
            return found
    npm_global = os.path.join(os.environ.get("APPDATA", ""), "npm", "opencode.cmd")
    if os.path.isfile(npm_global):
        return npm_global
    return ""


def get_opencode_status() -> dict:
    exe = find_opencode_executable()
    if not exe:
        return {"installed": False, "path": "", "version": ""}
    try:
        r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=8)
        ver = (r.stdout or r.stderr or "").strip().splitlines()[0] if (r.stdout or r.stderr) else ""
        return {"installed": True, "path": exe, "version": ver}
    except Exception as e:
        return {"installed": True, "path": exe, "version": f"detectado ({str(e)[:40]})"}


def opencode_delegate(
    task: str,
    workspace_path: str = "",
    default_root: str = r"C:\ORACULO",
    model: str = "",
    agent: str = "",
    timeout_s: int = 180,
) -> str:
    """
    Executa o OpenCode CLI em modo headless (`opencode run`) sobre o workspace especificado.
    """
    exe = find_opencode_executable()
    if not exe:
        return (
            "[OPENCODE NÃO ENCONTRADO]: Instale via `npm i -g opencode-ai` e certifique-se de que `opencode` está no PATH."
        )

    prompt = (task or "").strip()
    if not prompt:
        return "[OPENCODE ERRO]: Informe a tarefa (`task`) para delegar ao OpenCode."

    cwd = os.path.abspath((workspace_path or "").strip() or default_root)
    if not os.path.isdir(cwd):
        return f"[OPENCODE ERRO]: Diretório de trabalho não encontrado: `{cwd}`"

    cmd = [exe, "run"]
    if model and model.strip():
        cmd.extend(["--model", model.strip()])
    if agent and agent.strip():
        cmd.extend(["--agent", agent.strip()])
    cmd.append(prompt)

    t0 = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
        )
        dt = round(time.perf_counter() - t0, 2)
    except subprocess.TimeoutExpired:
        return f"[OPENCODE TIMEOUT]: A execução excedeu {timeout_s}s em `{cwd}`."
    except Exception as e:
        return f"[OPENCODE ERRO]: {e}"

    stdout_txt = (proc.stdout or "").strip()
    stderr_txt = (proc.stderr or "").strip()
    combined = stdout_txt if stdout_txt else stderr_txt
    if len(combined) > 5500:
        combined = combined[:5500] + "\n...[saída truncada em 5500 caracteres]"

    status_lbl = "✅ Concluído" if proc.returncode == 0 else f"⚠️ Código {proc.returncode}"
    return (
        f"## ⚡ OpenCode Delegate — {status_lbl} ({dt}s)\n"
        f"- **Workspace:** `{cwd}`\n"
        f"- **Tarefa:** {prompt[:200]}\n\n"
        f"```\n{combined or '(sem saída textual)'}\n```"
    )

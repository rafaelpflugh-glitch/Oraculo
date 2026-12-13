# -*- coding: utf-8 -*-
"""
ORÁCULO // MOTOR DE WORKSPACE & ENGENHARIA DE CÓDIGO (ESTILO ANTIGRAVITY)
Permite ao Magus trabalhar em QUALQUER pasta/projeto do PC com ferramentas cirúrgicas:
- list_dir: árvore limpa de diretórios
- find_files: busca por nome/glob em projetos
- grep_search: busca textual/regex linha por linha no código
- read_lines: leitura numerada por intervalo de linhas
- patch_file: edição cirúrgica com substituição exata + preview de unified diff
- write_project_file: criação segura de arquivos (bloqueando diretórios críticos do Windows)
"""

import difflib
import fnmatch
import json
import os
import re
import time
from pathlib import Path

IGNORED_DIRS = {
    ".git", ".oraculo_undo", "__pycache__", "node_modules", "venv", ".venv", "env",
    ".idea", ".vscode", "dist", "build", ".next", "backups",
    "backup_arquitetura", "backup_cleanup", "backup_plugin_system", "backup_v2",
}

FORBIDDEN_WRITE_PREFIXES = (
    r"c:\windows",
    r"c:\program files",
    r"c:\program files (x86)",
    r"c:\programdata",
    r"c:\system volume information",
)


def _resolve_path(path_str: str, workspace_root: str) -> str:
    raw = str(path_str or "").strip().strip('"').strip("'")
    if not raw or raw in {".", "./"}:
        return os.path.abspath(workspace_root)
    if os.path.isabs(raw):
        return os.path.abspath(raw)
    return os.path.abspath(os.path.join(workspace_root, raw))


def _is_safe_write_path(abs_path: str) -> tuple[bool, str]:
    low = os.path.abspath(abs_path).lower()
    for bad in FORBIDDEN_WRITE_PREFIXES:
        if low == bad or low.startswith(bad + "\\"):
            return False, f"[SENTRY]: Escrita bloqueada em diretório crítico do sistema ({abs_path})."
    return True, ""


def list_dir_tool(path: str = ".", workspace_root: str = r"C:\ORACULO", max_depth: int = 2, max_entries: int = 120) -> str:
    target = _resolve_path(path, workspace_root)
    if not os.path.isdir(target):
        return f"[LIST_DIR ERRO]: Diretório não encontrado: {target}"

    lines = [f"[WORKSPACE TREE // {target}]:"]
    count = 0

    def _walk(curr: str, depth: int, prefix: str):
        nonlocal count
        if depth > max_depth or count >= max_entries:
            return
        try:
            entries = sorted(os.listdir(curr), key=lambda x: (not os.path.isdir(os.path.join(curr, x)), x.lower()))
        except Exception:
            return
        for name in entries:
            if name in IGNORED_DIRS:
                continue
            full = os.path.join(curr, name)
            is_d = os.path.isdir(full)
            count += 1
            if count > max_entries:
                lines.append(f"{prefix}... (truncado em {max_entries} itens)")
                return
            if is_d:
                lines.append(f"{prefix}📁 {name}/")
                if depth < max_depth:
                    _walk(full, depth + 1, prefix + "  ")
            else:
                try:
                    sz = os.path.getsize(full)
                    sz_str = f"{round(sz/1024, 1)} KB" if sz >= 1024 else f"{sz} B"
                except Exception:
                    sz_str = "?"
                lines.append(f"{prefix}📄 {name} ({sz_str})")

    _walk(target, 1, "  ")
    return "\n".join(lines)


def find_files_tool(pattern: str = "*", path: str = ".", workspace_root: str = r"C:\ORACULO", limit: int = 60) -> str:
    target = _resolve_path(path, workspace_root)
    if not os.path.isdir(target):
        return f"[FIND_FILES ERRO]: Diretório não encontrado: {target}"

    pat = (pattern or "*").strip()
    if "*" not in pat and "?" not in pat:
        pat = f"*{pat}*"

    matches = []
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        for fname in files:
            if fnmatch.fnmatch(fname.lower(), pat.lower()):
                rel = os.path.relpath(os.path.join(root, fname), target)
                matches.append(rel)
                if len(matches) >= limit:
                    break
        if len(matches) >= limit:
            break

    if not matches:
        return f"[FIND_FILES]: Nenhum arquivo encontrado para '{pattern}' em {target}."
    return f"[FIND_FILES ('{pattern}' em {target} — {len(matches)} encontrado(s))]:\n" + "\n".join([f"  - {m}" for m in matches])


def grep_search_tool(
    query: str,
    path: str = ".",
    workspace_root: str = r"C:\ORACULO",
    file_glob: str = "*",
    is_regex: bool = False,
    max_matches: int = 45,
) -> str:
    target = _resolve_path(path, workspace_root)
    q = str(query or "").strip()
    if not q:
        return "[GREP ERRO]: Informe o termo 'query' para buscar."
    if not os.path.exists(target):
        return f"[GREP ERRO]: Caminho não encontrado: {target}"

    rx = re.compile(q if is_regex else re.escape(q), re.IGNORECASE)
    matches = []
    text_exts = {
        ".py", ".js", ".ts", ".tsx", ".jsx", ".html", ".css", ".json", ".md", ".txt",
        ".yml", ".yaml", ".toml", ".ini", ".cfg", ".sh", ".ps1", ".bat", ".c", ".cpp",
        ".h", ".hpp", ".ino", ".rs", ".go", ".sql", ".xml", ".env",
    }

    def _scan_file(fpath: str, rel_label: str):
        try:
            if os.path.getsize(fpath) > 2 * 1024 * 1024:
                return
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                for lineno, line in enumerate(f, start=1):
                    if rx.search(line):
                        matches.append(f"  {rel_label}:{lineno}: {line.rstrip()[:160]}")
                        if len(matches) >= max_matches:
                            return
        except Exception:
            pass

    if os.path.isfile(target):
        _scan_file(target, os.path.basename(target))
    else:
        for root, dirs, files in os.walk(target):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            for fname in files:
                ext = Path(fname).suffix.lower()
                if file_glob != "*" and not fnmatch.fnmatch(fname.lower(), file_glob.lower()):
                    continue
                if file_glob == "*" and ext and ext not in text_exts:
                    continue
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, target)
                _scan_file(full, rel)
                if len(matches) >= max_matches:
                    break
            if len(matches) >= max_matches:
                break

    if not matches:
        return f"[GREP]: Nenhuma ocorrência de '{q}' em {target}."
    return f"[GREP ('{q}' em {target} — {len(matches)} resultado(s))]:\n" + "\n".join(matches)


def read_lines_tool(file_path: str, start_line: int = 1, end_line: int = 200, workspace_root: str = r"C:\ORACULO") -> str:
    abs_p = _resolve_path(file_path, workspace_root)
    if not os.path.isfile(abs_p):
        return f"[READ_LINES ERRO]: Arquivo não encontrado: {abs_p}"

    try:
        with open(abs_p, "r", encoding="utf-8", errors="replace") as f:
            all_lines = f.readlines()
    except Exception as e:
        return f"[READ_LINES ERRO]: {e}"

    total = len(all_lines)
    s = max(1, int(start_line or 1))
    e = min(total, int(end_line or (s + 199)))
    if e - s > 300:
        e = s + 300

    chunk = [f"{idx:>4}: {all_lines[idx - 1].rstrip()}" for idx in range(s, e + 1)]
    return f"[ARQUIVO: {abs_p} (linhas {s}-{e} de {total})]:\n" + "\n".join(chunk)


def _undo_store_path(workspace_root: str) -> str:
    undo_dir = os.path.join(os.path.abspath(workspace_root), ".oraculo_undo")
    os.makedirs(undo_dir, exist_ok=True)
    return os.path.join(undo_dir, "history.json")


def _save_undo_snapshot(abs_path: str, workspace_root: str, op: str = "edit") -> None:
    """Salva snapshot automático antes de qualquer patch/escrita para suportar `/undo`."""
    try:
        store_path = _undo_store_path(workspace_root)
        history = []
        if os.path.isfile(store_path):
            with open(store_path, "r", encoding="utf-8", errors="ignore") as f:
                data = json.load(f)
                if isinstance(data, list):
                    history = data

        existed = os.path.isfile(abs_path)
        prev_content = ""
        if existed:
            with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
                prev_content = f.read()

        history.append({
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "op": op,
            "path": os.path.abspath(abs_path),
            "existed": existed,
            "content": prev_content,
        })
        history = history[-40:]
        with open(store_path, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False)
    except Exception:
        pass


def workspace_undo_tool(steps: int = 1, workspace_root: str = r"C:\ORACULO") -> str:
    """Desfaz as últimas N edições feitas via `patch_file` ou `write_project_file` no workspace."""
    store_path = _undo_store_path(workspace_root)
    if not os.path.isfile(store_path):
        return "[UNDO]: Nenhum histórico de edição disponível para desfazer neste workspace."

    try:
        with open(store_path, "r", encoding="utf-8", errors="ignore") as f:
            history = json.load(f)
        if not isinstance(history, list) or not history:
            return "[UNDO]: Pilha de edições vazia."
    except Exception as e:
        return f"[UNDO ERRO]: {e}"

    count = max(1, min(int(steps or 1), len(history)))
    reverted = []
    for _ in range(count):
        entry = history.pop()
        fpath = entry.get("path", "")
        if not fpath:
            continue
        safe, err_msg = _is_safe_write_path(fpath)
        if not safe:
            reverted.append(f"- Ignorado ({err_msg})")
            continue
        if entry.get("existed"):
            os.makedirs(os.path.dirname(fpath), exist_ok=True)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(entry.get("content", ""))
            reverted.append(f"- Restaurado `{fpath}` (snapshot de {entry.get('timestamp', '?')})")
        else:
            if os.path.isfile(fpath):
                os.remove(fpath)
            reverted.append(f"- Removido arquivo novo `{fpath}` (criado em {entry.get('timestamp', '?')})")

    with open(store_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False)

    return f"## ↩ Undo Concluído ({len(reverted)} passo(s) revertido(s))\n" + "\n".join(reverted) + f"\n\n*(Restam {len(history)} snapshots na pilha.)*"


def read_workspace_agent_instructions(workspace_root: str = r"C:\ORACULO", max_chars: int = 3200) -> str:
    """Lê automaticamente `AGENTS.md` ou `CLAUDE.md` na raiz do workspace (compatível com OpenCode/Claude Code)."""
    base = os.path.abspath(workspace_root)
    for fname in ("AGENTS.md", "CLAUDE.md"):
        fpath = os.path.join(base, fname)
        if os.path.isfile(fpath):
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    txt = f.read().strip()
                if txt:
                    return f"[INSTRUÇÕES DO PROJETO ({fname})]:\n{txt[:max_chars]}"
            except Exception:
                continue
    return ""


def patch_file_tool(file_path: str, target: str, replacement: str, workspace_root: str = r"C:\ORACULO") -> str:
    """
    Edição cirúrgica estilo Antigravity: substitui o bloco exato `target` por `replacement`,
    salva snapshot automático para `/undo` e devolve o unified diff real do que mudou!
    """
    abs_p = _resolve_path(file_path, workspace_root)
    safe, err_msg = _is_safe_write_path(abs_p)
    if not safe:
        return err_msg
    if not os.path.isfile(abs_p):
        return f"[PATCH_FILE ERRO]: Arquivo não encontrado: {abs_p}"
    if not target:
        return "[PATCH_FILE ERRO]: Parâmetro 'target' vazio."

    try:
        with open(abs_p, "r", encoding="utf-8", errors="replace") as f:
            original = f.read()
    except Exception as e:
        return f"[PATCH_FILE ERRO]: {e}"

    if target not in original:
        return (
            f"[PATCH_FILE ERRO]: Trecho 'target' não encontrado exatamente em {os.path.basename(abs_p)}. "
            f"Use 'read_lines' primeiro para conferir a indentação e o texto exato."
        )

    _save_undo_snapshot(abs_p, workspace_root, op="patch_file")
    occurrences = original.count(target)
    updated = original.replace(target, replacement, 1)

    with open(abs_p, "w", encoding="utf-8") as f:
        f.write(updated)

    diff_lines = list(
        difflib.unified_diff(
            original.splitlines(),
            updated.splitlines(),
            fromfile=f"a/{os.path.basename(abs_p)}",
            tofile=f"b/{os.path.basename(abs_p)}",
            lineterm="",
            n=2,
        )
    )
    diff_preview = "\n".join(diff_lines[:45])
    note = f" (nota: havia {occurrences} ocorrências; aplicada na primeira)" if occurrences > 1 else ""
    return f"[PATCH_FILE OK]: Edição cirúrgica aplicada em {abs_p}{note}.\n```diff\n{diff_preview}\n```"


def write_project_file_tool(file_path: str, content: str, workspace_root: str = r"C:\ORACULO") -> str:
    abs_p = _resolve_path(file_path, workspace_root)
    safe, err_msg = _is_safe_write_path(abs_p)
    if not safe:
        return err_msg
    try:
        _save_undo_snapshot(abs_p, workspace_root, op="write_project_file")
        os.makedirs(os.path.dirname(abs_p), exist_ok=True)
        with open(abs_p, "w", encoding="utf-8") as f:
            f.write(str(content))
        return f"[WRITE_FILE OK]: Gravado em {abs_p} ({len(str(content))} caracteres)."
    except Exception as e:
        return f"[WRITE_FILE ERRO]: {e}"

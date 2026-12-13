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
import os
import re
from pathlib import Path

IGNORED_DIRS = {
    ".git", "__pycache__", "node_modules", "venv", ".venv", "env",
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


def patch_file_tool(file_path: str, target: str, replacement: str, workspace_root: str = r"C:\ORACULO") -> str:
    """
    Edição cirúrgica estilo Antigravity: substitui o bloco exato `target` por `replacement`
    e devolve o unified diff real do que mudou!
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
        os.makedirs(os.path.dirname(abs_p), exist_ok=True)
        with open(abs_p, "w", encoding="utf-8") as f:
            f.write(str(content))
        return f"[WRITE_FILE OK]: Gravado em {abs_p} ({len(str(content))} caracteres)."
    except Exception as e:
        return f"[WRITE_FILE ERRO]: {e}"

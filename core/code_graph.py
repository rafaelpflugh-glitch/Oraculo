# -*- coding: utf-8 -*-
"""
ORÁCULO // MAPEADOR DE GRAFO DE CÓDIGO (REPO KNOWLEDGE GRAPH — estilo Graphify) (v34.0)
Analisa qualquer projeto no Workspace ativo usando AST (Python) e regex estrutural (JS/TS),
gerando o mapa compacto de módulos, classes, funções, dependências internas e diagrama Mermaid.
Permite ao agente compreender repositórios inteiros sem estourar a janela de contexto.
"""

import ast
import os
import re
import warnings
from collections import defaultdict
from typing import Any, Dict, List, Set

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", "venv", ".venv", "env",
    "dist", "build", ".next", "browser_shots", "logs", "jobs_logs", "docs",
    "backups", "backup_cleanup", "archive",
}

JS_IMPORT_RE = re.compile(r"(?:import\s+.*?\s+from\s+|require\s*\()\s*['\"]([^'\"]+)['\"]")
JS_FUNC_RE = re.compile(r"(?:export\s+)?(?:async\s+)?(?:function\s+([A-Za-z0-9_]+)|class\s+([A-Za-z0-9_]+))")


def _module_key(rel_path: str) -> str:
    no_ext = os.path.splitext(rel_path)[0]
    return no_ext.replace("\\", "/").replace("/", ".")


def _analyze_python_file(fpath: str) -> Dict[str, Any]:
    classes: List[str] = []
    funcs: List[str] = []
    imports: Set[str] = set()
    lines_count = 0

    try:
        with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
            src = f.read()
        lines_count = src.count("\n") + 1
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(src, filename=fpath)
    except Exception:
        return {"classes": [], "funcs": [], "imports": set(), "lines": lines_count}

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not node.name.startswith("_"):
                funcs.append(node.name)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)

    return {"classes": classes, "funcs": funcs, "imports": imports, "lines": lines_count}


def _analyze_js_file(fpath: str) -> Dict[str, Any]:
    classes: List[str] = []
    funcs: List[str] = []
    imports: Set[str] = set()
    lines_count = 0

    try:
        with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
            src = f.read()
        lines_count = src.count("\n") + 1
    except Exception:
        return {"classes": [], "funcs": [], "imports": set(), "lines": 0}

    for m in JS_IMPORT_RE.finditer(src):
        imports.add(m.group(1))
    for m in JS_FUNC_RE.finditer(src):
        if m.group(1):
            funcs.append(m.group(1))
        if m.group(2):
            classes.append(m.group(2))

    return {"classes": classes[:12], "funcs": funcs[:15], "imports": imports, "lines": lines_count}


def build_repo_knowledge_graph(
    target_path: str = "",
    focus: str = "",
    default_root: str = r"C:\ORACULO",
    max_files: int = 250,
) -> str:
    """
    Constrói o Grafo de Conhecimento arquitetural de um repositório (módulos, hubs, arestas e Mermaid).
    """
    base = os.path.abspath((target_path or "").strip() or default_root)
    if not os.path.isdir(base):
        return f"[REPO GRAPH ERRO]: Diretório não encontrado: `{base}`"

    nodes: Dict[str, Dict[str, Any]] = {}
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS and not d.lower().startswith("backup")]
        for fn in sorted(files):
            ext = os.path.splitext(fn)[1].lower()
            if ext not in {".py", ".js", ".ts", ".jsx", ".tsx"}:
                continue
            fpath = os.path.join(root, fn)
            rel = os.path.relpath(fpath, base).replace("\\", "/")
            mod = _module_key(rel)
            info = _analyze_python_file(fpath) if ext == ".py" else _analyze_js_file(fpath)
            info["rel"] = rel
            info["ext"] = ext
            nodes[mod] = info
            if len(nodes) >= max_files:
                break
        if len(nodes) >= max_files:
            break

    if not nodes:
        return f"[REPO GRAPH]: Nenhum arquivo `.py`/`.js`/`.ts` encontrado em `{base}`."

    # Resolve arestas internas entre módulos do mesmo projeto
    all_keys = set(nodes.keys())
    edges: Dict[str, Set[str]] = defaultdict(set)
    in_degree: Dict[str, int] = defaultdict(int)

    for src_mod, info in nodes.items():
        for imp in info["imports"]:
            clean_imp = imp.strip("./").replace("/", ".")
            matched = None
            if imp in all_keys:
                matched = imp
            elif clean_imp in all_keys:
                matched = clean_imp
            else:
                # Match por sufixo (ex: core.llm_backends ou ./utils)
                for candidate in all_keys:
                    if candidate == src_mod:
                        continue
                    if candidate.endswith("." + clean_imp) or candidate == clean_imp or (
                        imp.startswith(".") and candidate.endswith(clean_imp)
                    ):
                        matched = candidate
                        break
            if matched and matched != src_mod:
                edges[src_mod].add(matched)

    for src_mod, targets in edges.items():
        for tgt in targets:
            in_degree[tgt] += 1

    focus_low = (focus or "").strip().lower()
    if focus_low:
        selected = {
            m for m in nodes
            if focus_low in m.lower() or focus_low in nodes[m]["rel"].lower()
        }
        # Inclui vizinhos (quem chama e quem é chamado)
        neighbors = set(selected)
        for s, tgts in edges.items():
            if s in selected:
                neighbors.update(tgts)
            if tgts & selected:
                neighbors.add(s)
        view_mods = sorted(neighbors)
    else:
        view_mods = sorted(nodes.keys(), key=lambda m: (-in_degree.get(m, 0), -len(edges.get(m, set())), m))

    total_lines = sum(n["lines"] for n in nodes.values())
    total_edges = sum(len(v) for v in edges.values())

    out = [
        f"## 🕸 Grafo de Conhecimento do Repositório — `{base}`",
        f"- **Módulos mapeados:** `{len(nodes)}` | **Linhas totais:** `{total_lines}` | **Conexões internas:** `{total_edges}`",
    ]
    if focus_low:
        out.append(f"- **Foco filtrado:** `{focus}` (`{len(view_mods)}` módulos na vizinhança)")

    # Top Hubs
    hubs = sorted(nodes.keys(), key=lambda m: (-in_degree.get(m, 0), -len(edges.get(m, set()))))[:6]
    hub_str = ", ".join(f"`{h}` ({in_degree.get(h, 0)} refs)" for h in hubs if in_degree.get(h, 0) > 0)
    if hub_str:
        out.append(f"- **Núcleos centrais (Hubs):** {hub_str}")

    out.append("\n### Mapa de Módulos & Símbolos")
    for mod in view_mods[:28]:
        info = nodes[mod]
        deps = sorted(edges.get(mod, set()))
        sym_parts = []
        if info["classes"]:
            sym_parts.append("classes: " + ", ".join(info["classes"][:4]))
        if info["funcs"]:
            sym_parts.append("defs: " + ", ".join(info["funcs"][:6]))
        sym_txt = f" — {' | '.join(sym_parts)}" if sym_parts else ""
        dep_txt = f" -> `{', '.join(deps[:5])}`" if deps else ""
        out.append(f"- **`{info['rel']}`** ({info['lines']}L){sym_txt}{dep_txt}")

    # Gera bloco Mermaid enxuto com as principais conexões
    mermaid_edges = []
    for src_mod in view_mods[:18]:
        s_id = re.sub(r"[^a-zA-Z0-9_]", "_", src_mod)
        for tgt in sorted(edges.get(src_mod, set()))[:5]:
            if tgt in view_mods[:22]:
                t_id = re.sub(r"[^a-zA-Z0-9_]", "_", tgt)
                mermaid_edges.append(f"  {s_id}[\"{nodes[src_mod]['rel']}\"] --> {t_id}[\"{nodes[tgt]['rel']}\"]")
            if len(mermaid_edges) >= 24:
                break
        if len(mermaid_edges) >= 24:
            break

    if mermaid_edges:
        out.append("\n### Diagrama de Dependências (Mermaid)")
        out.append("```mermaid")
        out.append("flowchart LR")
        out.extend(mermaid_edges)
        out.append("```")

    return "\n".join(out)

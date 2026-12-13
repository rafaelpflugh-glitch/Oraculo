# -*- coding: utf-8 -*-
"""
ORÁCULO // INTELIGÊNCIA DE ARMAZENAMENTO, JOGOS & MODS NO PC (v35.2)
Ferramentas determinísticas ultra-rápidas em Python puro (`os.scandir`) — zero PowerShell frágil:
- `find_folders_on_pc`: localiza jogos, instaladores e pastas nos discos C:/D:/F: com tamanho exato em GB.
- `inspect_game_mods`: mapeia todos os mods instalados (Cyberpunk 2077, CET, RED4ext, archive/pc/mod, r6/scripts, r6/tweaks, Vortex, etc.)
  e salva inventário permanente em `C:\\ORACULO\\docs\\mods_<jogo>.md` SEM apagar nada.
- `top_folders_by_size`: lista as maiores pastas de um disco em GB para planejar limpeza segura.
"""

import os
import re
import time
from typing import Dict, List, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(ROOT_DIR, "docs")

SKIP_SYSTEM_DIRS = {
    "windows", "$recycle.bin", "system volume information", "recovery",
    "perflogs", "msocache", "config.msi", "windowsapps",
}

COMMON_GAME_SUBPATHS = [
    r"Program Files (x86)\Steam\steamapps\common",
    r"Program Files\Steam\steamapps\common",
    r"Steam\steamapps\common",
    r"SteamLibrary\steamapps\common",
    r"Games",
    r"Jogos",
    r"Program Files\Epic Games",
    r"Epic Games",
    r"GOG Games",
    r"XboxGames",
    r"Program Files (x86)\GOG Galaxy\Games",
    r"Program Files\Rockstar Games",
    r"Rockstar Games",
    r"FitGirl",
    r"DODI",
    r"Hydra",
    r"Downloads",
]


def _folder_size_bytes(path: str, max_files: int = 250000) -> Tuple[int, int]:
    """Soma rápida de tamanho de pasta via pilha `os.scandir` (nunca falha com .Length de pasta)."""
    total_b = 0
    file_count = 0
    stack = [path]
    while stack:
        curr = stack.pop()
        try:
            with os.scandir(curr) as it:
                for entry in it:
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_file(follow_symlinks=False):
                            total_b += entry.stat(follow_symlinks=False).st_size
                            file_count += 1
                            if file_count >= max_files:
                                return total_b, file_count
                        elif entry.is_dir(follow_symlinks=False):
                            stack.append(entry.path)
                    except OSError:
                        continue
        except OSError:
            continue
    return total_b, file_count


def _fmt_size(num_bytes: int) -> str:
    gb = num_bytes / (1024 ** 3)
    if gb >= 0.1:
        return f"{gb:.2f} GB"
    mb = num_bytes / (1024 ** 2)
    return f"{mb:.1f} MB"


def _candidate_search_roots(drives_str: str = "C,D,F") -> List[str]:
    drives = [d.strip().upper().rstrip(":\\") for d in (drives_str or "C,D,F").split(",") if d.strip()]
    roots: List[str] = []
    seen = set()

    def _add(p: str):
        ap = os.path.abspath(p)
        low = ap.lower()
        if low not in seen and os.path.isdir(ap):
            seen.add(low)
            roots.append(ap)

    user_home = os.path.expanduser("~")
    for sub in ("Downloads", "Desktop", "Documents", r"OneDrive\Área de Trabalho", r"AppData\Roaming\Vortex", r"AppData\Local\ModOrganizer"):
        _add(os.path.join(user_home, sub))

    for d in drives:
        root_drive = f"{d}:\\"
        if not os.path.isdir(root_drive):
            continue
        _add(root_drive)
        for sub in COMMON_GAME_SUBPATHS:
            _add(os.path.join(root_drive, sub))
        # Também inclui diretórios de nível 1 no disco (exceto Windows/$Recycle.Bin) para profundidade 2
        try:
            with os.scandir(root_drive) as it:
                for entry in it:
                    if entry.is_dir(follow_symlinks=False) and entry.name.lower() not in SKIP_SYSTEM_DIRS:
                        _add(entry.path)
        except OSError:
            pass

    return roots


def find_folders_on_pc(query: str, drives: str = "C,D,F") -> str:
    """
    Localiza jogos, instaladores ou pastas nos discos do PC (aceita múltiplos termos separados por vírgula)
    e mede o tamanho exato em GB de cada pasta encontrada. Somente leitura (nunca apaga nada).
    """
    terms = [t.strip().lower() for t in re.split(r"[,;]+", query or "") if t.strip()]
    if not terms:
        return "[BUSCA PC ERRO]: Informe um ou mais nomes para procurar (ex: 'cyberpunk, gta')."

    # Expansões inteligentes comuns
    expanded: List[str] = []
    for t in terms:
        expanded.append(t)
        if t in {"gta", "gta iv", "gta 4", "gta4"}:
            expanded.extend(["grand theft auto", "gta iv", "gta_iv", "gta4", "gtaiv"])
        elif t in {"cyberpunk", "cyberpunk 2077", "cp2077"}:
            expanded.extend(["cyberpunk", "cp2077"])
    terms = list(dict.fromkeys(expanded))

    roots = _candidate_search_roots(drives)
    found_paths: Dict[str, str] = {}

    def _matches(name_low: str) -> bool:
        return any(t in name_low for t in terms)

    for root in roots:
        # Verifica o próprio diretório raiz se não for letra de unidade
        base_name = os.path.basename(root).lower()
        if base_name and _matches(base_name):
            found_paths[root.lower()] = root

        try:
            with os.scandir(root) as it:
                for entry in it:
                    try:
                        if entry.is_symlink():
                            continue
                        nlow = entry.name.lower()
                        if nlow in SKIP_SYSTEM_DIRS:
                            continue
                        if _matches(nlow):
                            found_paths[entry.path.lower()] = entry.path
                        elif entry.is_dir(follow_symlinks=False) and len(entry.path.split("\\")) <= 4:
                            # 1 nível extra dentro de pastas de jogos/downloads
                            try:
                                with os.scandir(entry.path) as sub_it:
                                    for sub_e in sub_it:
                                        if not sub_e.is_symlink() and _matches(sub_e.name.lower()):
                                            found_paths[sub_e.path.lower()] = sub_e.path
                            except OSError:
                                pass
                    except OSError:
                        continue
        except OSError:
            continue

    if not found_paths:
        return f"## 🔍 Busca no PC (`{query}`)\nNenhuma pasta ou instalador encontrado nos discos `{drives}`."

    # Remove subpastas redundantes quando a pasta pai já foi encontrada
    ordered = sorted(found_paths.values(), key=lambda p: len(p))
    deduped: List[str] = []
    for p in ordered:
        p_low = p.lower()
        if any(p_low.startswith(parent.lower() + "\\") for parent in deduped):
            continue
        deduped.append(p)

    results = []
    for p in deduped[:25]:
        if os.path.isdir(p):
            sz_b, fcnt = _folder_size_bytes(p)
            kind = "Pasta"
        else:
            try:
                sz_b = os.path.getsize(p)
            except OSError:
                sz_b = 0
            fcnt = 1
            kind = "Arquivo"
        results.append((sz_b, kind, fcnt, p))

    results.sort(key=lambda x: x[0], reverse=True)
    total_found_b = sum(r[0] for r in results)

    lines = [
        f"## 🔍 Itens Encontrados no PC (`{query}`)",
        f"- **Discos analisados:** `{drives}` | **Total encontrado:** `{len(results)}` itens somando **{_fmt_size(total_found_b)}** *(somente leitura — nada foi apagado)*",
        "",
        "| Tamanho | Tipo | Arquivos | Caminho Completo |",
        "|---:|---|---:|---|",
    ]
    for sz_b, kind, fcnt, p in results:
        lines.append(f"| **{_fmt_size(sz_b)}** | {kind} | {fcnt} | `{p}` |")

    return "\n".join(lines)


def inspect_game_mods(game_path: str = "", game_name: str = "Cyberpunk 2077", save_report: bool = True) -> str:
    """
    Inspeciona todos os diretórios padrão de mods de um jogo (ex.: Cyberpunk 2077: archive/pc/mod,
    r6/scripts, r6/tweaks, red4ext/plugins, CET mods, REDmod mods) e salva a lista completa em Markdown.
    """
    target_dir = (game_path or "").strip().strip('"').strip("'")
    if not target_dir or not os.path.isdir(target_dir):
        # Tenta localizar automaticamente a pasta do jogo (até profundidade 3, incluindo Program Files\*\<Jogo>)
        search_tok = (game_name or "cyberpunk").lower().split()[0]
        game_markers = ("archive", "bin", "r6", "red4ext", "mods", "data", "pc")

        def _looks_like_game(p: str) -> bool:
            try:
                names = {e.name.lower() for e in os.scandir(p) if e.is_dir(follow_symlinks=False)}
                return bool(names & set(game_markers))
            except OSError:
                return False

        for root in _candidate_search_roots("C,D,F"):
            if search_tok in os.path.basename(root).lower() and _looks_like_game(root):
                target_dir = root
                break
            try:
                with os.scandir(root) as it:
                    for e in it:
                        if not e.is_dir(follow_symlinks=False) or e.is_symlink():
                            continue
                        if search_tok in e.name.lower() and _looks_like_game(e.path):
                            target_dir = e.path
                            break
                        if len(e.path.split("\\")) <= 4:
                            try:
                                with os.scandir(e.path) as sub_it:
                                    for se in sub_it:
                                        if se.is_dir(follow_symlinks=False) and not se.is_symlink() and search_tok in se.name.lower() and _looks_like_game(se.path):
                                            target_dir = se.path
                                            break
                            except OSError:
                                pass
                        if target_dir:
                            break
            except OSError:
                continue
            if target_dir and os.path.isdir(target_dir):
                break

    if not target_dir or not os.path.isdir(target_dir):
        return f"[MODS ERRO]: Pasta do jogo não encontrada para `{game_name or game_path}`. Informe o caminho completo."

    mod_locations = [
        ("Archive Mods (`archive\\pc\\mod`)", os.path.join(target_dir, "archive", "pc", "mod")),
        ("REDmod (`mods`)", os.path.join(target_dir, "mods")),
        ("Redscript (`r6\\scripts`)", os.path.join(target_dir, "r6", "scripts")),
        ("TweakXL (`r6\\tweaks`)", os.path.join(target_dir, "r6", "tweaks")),
        ("InputLoader (`r6\\input`)", os.path.join(target_dir, "r6", "input")),
        ("RED4ext Plugins (`red4ext\\plugins`)", os.path.join(target_dir, "red4ext", "plugins")),
        ("Cyber Engine Tweaks (`bin\\x64\\plugins\\cyber_engine_tweaks\\mods`)", os.path.join(target_dir, "bin", "x64", "plugins", "cyber_engine_tweaks", "mods")),
        ("Scripts / Plugins genéricos (`scripts`)", os.path.join(target_dir, "scripts")),
        ("Plugins genéricos (`plugins`)", os.path.join(target_dir, "plugins")),
    ]

    sections = []
    total_mods = 0
    total_mod_bytes = 0
    backup_paths = []

    for label, mdir in mod_locations:
        if not os.path.isdir(mdir):
            continue
        entries = []
        try:
            with os.scandir(mdir) as it:
                for e in sorted(it, key=lambda x: x.name.lower()):
                    if e.name.lower() in {".git", "__pycache__"}:
                        continue
                    if e.is_dir(follow_symlinks=False):
                        sz, _ = _folder_size_bytes(e.path, max_files=20000)
                        entries.append((e.name + "/", sz))
                    elif e.is_file(follow_symlinks=False):
                        sz = e.stat(follow_symlinks=False).st_size
                        entries.append((e.name, sz))
        except OSError:
            continue

        if not entries:
            continue

        backup_paths.append(mdir)
        dir_bytes = sum(sz for _, sz in entries)
        total_mods += len(entries)
        total_mod_bytes += dir_bytes

        sec = [f"### {label} — {len(entries)} itens ({_fmt_size(dir_bytes)})"]
        for name, sz in entries[:120]:
            sec.append(f"- `{name}` ({_fmt_size(sz)})")
        if len(entries) > 120:
            sec.append(f"- *(... e mais {len(entries) - 120} itens)*")
        sections.append("\n".join(sec))

    game_sz_b, _ = _folder_size_bytes(target_dir)
    header = [
        f"## 🧩 Inventário de Mods — `{os.path.basename(target_dir)}`",
        f"- **Pasta do jogo:** `{target_dir}` (**{_fmt_size(game_sz_b)}** no total)",
        f"- **Mods detectados:** **{total_mods} itens** ocupando **{_fmt_size(total_mod_bytes)}**",
        f"- **Pastas para fazer backup se quiser guardar os mods (sem o jogo):**",
    ]
    if backup_paths:
        for bp in backup_paths:
            header.append(f"  - `{bp}`")
    else:
        header.append("  - *(Nenhuma pasta de mods preenchida encontrada dentro da pasta do jogo.)*")

    full_md = "\n".join(header) + ("\n\n" + "\n\n".join(sections) if sections else "\n\nNenhum mod encontrado nas pastas padrão.")

    if save_report:
        os.makedirs(DOCS_DIR, exist_ok=True)
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", os.path.basename(target_dir).lower()).strip("_") or "jogo"
        out_file = os.path.join(DOCS_DIR, f"mods_{slug}_{time.strftime('%Y%m%d_%H%M')}.md")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(full_md + "\n")
        full_md += f"\n\n✅ **Lista completa salva permanentemente em:** `{out_file}`"

    return full_md


def top_folders_by_size(drive: str = "C", limit: int = 12) -> str:
    """Lista as maiores pastas de um disco (C, D ou F) em GB para planejar liberação de espaço."""
    d = (drive or "C").strip().upper().rstrip(":\\")
    root = f"{d}:\\"
    if not os.path.isdir(root):
        return f"[TOP FOLDERS ERRO]: Disco `{root}` não encontrado."

    candidates: List[str] = []
    # Inclui bibliotecas de jogos conhecidas separadamente para mostrar cada jogo
    game_libs = [
        os.path.join(root, r"Program Files (x86)\Steam\steamapps\common"),
        os.path.join(root, r"Program Files\Steam\steamapps\common"),
        os.path.join(root, r"SteamLibrary\steamapps\common"),
        os.path.join(root, "Games"),
        os.path.join(root, "Jogos"),
        os.path.join(root, "XboxGames"),
        os.path.join(root, "Epic Games"),
        os.path.join(root, "GOG Games"),
    ]
    lib_set = {p.lower() for p in game_libs if os.path.isdir(p)}

    for lib in game_libs:
        if os.path.isdir(lib):
            try:
                with os.scandir(lib) as it:
                    for e in it:
                        if e.is_dir(follow_symlinks=False):
                            candidates.append(e.path)
            except OSError:
                pass

    try:
        with os.scandir(root) as it:
            for e in it:
                if e.is_dir(follow_symlinks=False) and e.name.lower() not in SKIP_SYSTEM_DIRS:
                    if e.path.lower() not in lib_set:
                        candidates.append(e.path)
    except OSError:
        pass

    measured = []
    for p in dict.fromkeys(candidates):
        sz_b, _ = _folder_size_bytes(p, max_files=180000)
        if sz_b >= 200 * 1024 * 1024:  # >= 200 MB
            measured.append((sz_b, p))

    measured.sort(key=lambda x: x[0], reverse=True)
    top = measured[:max(5, min(int(limit or 12), 25))]

    lines = [
        f"## 📦 Maiores Pastas no Disco `{root}`",
        "",
        "| Tamanho | Pasta |",
        "|---:|---|",
    ]
    for sz_b, p in top:
        lines.append(f"| **{_fmt_size(sz_b)}** | `{p}` |")
    return "\n".join(lines)

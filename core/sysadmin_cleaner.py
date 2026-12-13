# -*- coding: utf-8 -*-
"""
ORÁCULO // CAMADA 1 DETERMINÍSTICA (CUSTO $0, SEM LLM)
Agente SysAdmin Local:
- Monitor de espaço em todos os discos (C:, D:, F:, etc.)
- Faxineiro de Disco Seguro (calcula caches exatos e só apaga o que o operador aprovar)
- Detector de pastas grandes e nomes duplicados entre discos
- Organizador determinístico de pastas (com modo preview)
- Utilitário Git rápido (status / diff / log)
"""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import psutil

# Garante UTF-8 no console Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _fmt_size(num_bytes: int) -> str:
    size = float(max(0, num_bytes))
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"


def _dir_size_bytes(path: str, max_files: int = 25000) -> tuple[int, int]:
    """Calcula tamanho total em bytes e quantidade de arquivos de uma pasta sem travar em erros de permissão."""
    total_size = 0
    file_count = 0
    if not path or not os.path.exists(path):
        return 0, 0
    if os.path.isfile(path):
        try:
            return os.path.getsize(path), 1
        except Exception:
            return 0, 0
    try:
        for root, _, files in os.walk(path, onerror=lambda _: None):
            for fname in files:
                file_count += 1
                try:
                    total_size += os.path.getsize(os.path.join(root, fname))
                except Exception:
                    pass
                if file_count >= max_files:
                    return total_size, file_count
    except Exception:
        pass
    return total_size, file_count


def get_all_drives_info() -> list[dict]:
    drives = []
    seen = set()
    for part in psutil.disk_partitions(all=False):
        mp = part.mountpoint
        if mp in seen or "cdrom" in (part.opts or "").lower():
            continue
        seen.add(mp)
        try:
            u = psutil.disk_usage(mp)
            drives.append({
                "drive": mp,
                "fstype": part.fstype or "N/A",
                "total_gb": round(u.total / (1024 ** 3), 2),
                "used_gb": round(u.used / (1024 ** 3), 2),
                "free_gb": round(u.free / (1024 ** 3), 2),
                "percent": u.percent,
            })
        except Exception:
            continue
    return drives


def format_drives_report() -> str:
    drives = get_all_drives_info()
    if not drives:
        return "[DISCOS]: Nenhuma unidade detectada."
    lines = ["[SYSADMIN // ESPAÇO EM DISCO (TODAS AS UNIDADES)]:"]
    lines.append(f"{'DRIVE':<8} {'LIVRE':>10} {'USADO':>10} {'TOTAL':>10} {'USO':>7}  BARRA")
    lines.append("-" * 68)
    for d in drives:
        filled = int(round(d["percent"] / 5.0))
        bar = "█" * min(20, filled) + "░" * max(0, 20 - filled)
        warn = "  [!] BAIXO" if d["free_gb"] < 30 and d["total_gb"] > 50 else ""
        lines.append(
            f"{d['drive']:<8} {d['free_gb']:>7.2f} GB {d['used_gb']:>7.2f} GB {d['total_gb']:>7.2f} GB {d['percent']:>5.1f}%  [{bar}]{warn}"
        )
    return "\n".join(lines)


def get_safe_cache_targets() -> list[dict]:
    """Define a lista de caches seguros para inspeção e limpeza sob aprovação."""
    local_app = os.environ.get("LOCALAPPDATA", "")
    roaming_app = os.environ.get("APPDATA", "")
    user_temp = os.environ.get("TEMP", "")

    candidates = [
        {
            "id": 1,
            "key": "user_temp",
            "name": "TEMP do Usuário (%TEMP%)",
            "paths": [user_temp] if user_temp else [],
            "risk": "SEGURO",
            "note": "Arquivos temporários de aplicativos Windows.",
        },
        {
            "id": 2,
            "key": "windows_temp",
            "name": "Windows Temp (C:\\Windows\\Temp)",
            "paths": [r"C:\Windows\Temp"],
            "risk": "SEGURO",
            "note": "Temporários do sistema operacional.",
        },
        {
            "id": 3,
            "key": "amd_shaders",
            "name": "Cache de Shaders AMD & DirectX",
            "paths": [
                os.path.join(local_app, "AMD", "DxCache"),
                os.path.join(local_app, "AMD", "DxcCache"),
                os.path.join(local_app, "AMD", "GLCache"),
                os.path.join(local_app, "AMD", "VkCache"),
                os.path.join(local_app, "D3DSCache"),
            ],
            "risk": "SEGURO",
            "note": "Recriado automaticamente pelos jogos/driver AMD Radeon.",
        },
        {
            "id": 4,
            "key": "stremio_cache",
            "name": "Cache do Stremio",
            "paths": [
                os.path.join(roaming_app, "stremio", "stremio-server", "stremio-cache"),
                os.path.join(local_app, "stremio-server", "stremio-cache"),
                os.path.join(roaming_app, "stremio", "Cache"),
            ],
            "risk": "SEGURO",
            "note": "Buffers de streaming temporários do Stremio.",
        },
        {
            "id": 5,
            "key": "dev_caches",
            "name": "Caches Dev (pip / npm / uv)",
            "paths": [
                os.path.join(local_app, "pip", "cache"),
                os.path.join(local_app, "npm-cache"),
                os.path.join(roaming_app, "npm-cache"),
                os.path.join(local_app, "uv", "cache"),
            ],
            "risk": "SEGURO",
            "note": "Pacotes baixados pelo Python pip, npm e uv.",
        },
        {
            "id": 6,
            "key": "windows_update",
            "name": "Cache Windows Update (SoftwareDistribution\\Download)",
            "paths": [r"C:\Windows\SoftwareDistribution\Download"],
            "risk": "SEGURO (Admin)",
            "note": "Instaladores antigos de atualizações já aplicadas.",
        },
        {
            "id": 7,
            "key": "crash_dumps",
            "name": "Crash Dumps & Relatórios de Erro",
            "paths": [
                os.path.join(local_app, "CrashDumps"),
                r"C:\ProgramData\Microsoft\Windows\WER\ReportQueue",
            ],
            "risk": "SEGURO",
            "note": "Arquivos de despejo de memória de apps que travaram.",
        },
        {
            "id": 8,
            "key": "recycle_bin",
            "name": "Lixeira do Windows (Todas as Unidades)",
            "paths": [],
            "special": "recycle_bin",
            "risk": "CONFIRMAR",
            "note": "Esvazia a Lixeira via PowerShell Clear-RecycleBin.",
        },
    ]

    results = []
    for item in candidates:
        total_b = 0
        total_f = 0
        existing_paths = []
        if item.get("special") == "recycle_bin":
            # Mede Lixeira via PowerShell rápido se disponível
            try:
                ps = "(New-Object -ComObject Shell.Application).NameSpace(0xA).Items() | Measure-Object -Property Size -Sum | Select-Object Count, Sum | ConvertTo-Json"
                res = subprocess.run(
                    ["powershell.exe", "-NoProfile", "-Command", ps],
                    capture_output=True, text=True, timeout=8
                )
                import json
                data = json.loads(res.stdout.strip() or "{}")
                total_b = int(data.get("Sum") or 0)
                total_f = int(data.get("Count") or 0)
            except Exception:
                total_b, total_f = 0, 0
        else:
            for p in item["paths"]:
                if p and os.path.exists(p):
                    existing_paths.append(p)
                    b, fc = _dir_size_bytes(p)
                    total_b += b
                    total_f += fc

        results.append({
            **item,
            "existing_paths": existing_paths,
            "size_bytes": total_b,
            "size_human": _fmt_size(total_b),
            "file_count": total_f,
        })
    return results


def scan_safe_caches_report() -> str:
    items = get_safe_cache_targets()
    total_reclaimable = sum(i["size_bytes"] for i in items)
    lines = ["[FAXINEIRO DE DISCO // CACHES SEGUROS DETECTADOS]:"]
    lines.append(f"{'ID':<4} {'TAMANHO':>11} {'ARQS':>7}  {'RISCO':<14} NOME")
    lines.append("-" * 76)
    for it in items:
        lines.append(
            f"[{it['id']}]  {it['size_human']:>10} {it['file_count']:>7}  {it['risk']:<14} {it['name']}"
        )
    lines.append("-" * 76)
    lines.append(f"TOTAL POTENCIAL LIBERÁVEL: {_fmt_size(total_reclaimable)}")
    return "\n".join(lines)


def clean_selected_caches(selected_ids: list[int]) -> str:
    """Apaga SOMENTE os IDs explicitamente escolhidos pelo operador."""
    if not selected_ids:
        return "[FAXINEIRO]: Nenhum item selecionado. Nada foi apagado."

    items_map = {it["id"]: it for it in get_safe_cache_targets()}
    freed_total = 0
    report = ["[FAXINEIRO DE DISCO // EXECUÇÃO DE LIMPEZA]:"]

    for sid in selected_ids:
        it = items_map.get(int(sid))
        if not it:
            report.append(f"  - ID [{sid}]: inválido, ignorado.")
            continue

        if it.get("special") == "recycle_bin":
            before_b = it["size_bytes"]
            try:
                subprocess.run(
                    ["powershell.exe", "-NoProfile", "-Command", "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"],
                    capture_output=True, text=True, timeout=30
                )
                freed_total += before_b
                report.append(f"  [OK] [{sid}] {it['name']} -> Esvaziada (~{_fmt_size(before_b)}).")
            except Exception as e:
                report.append(f"  [AVISO] [{sid}] {it['name']} -> {e}")
            continue

        item_freed = 0
        errors = 0
        for p in it["existing_paths"]:
            if not os.path.exists(p):
                continue
            for entry in os.listdir(p):
                full_p = os.path.join(p, entry)
                try:
                    sz, _ = _dir_size_bytes(full_p, max_files=5000)
                    if os.path.isdir(full_p) and not os.path.islink(full_p):
                        shutil.rmtree(full_p, ignore_errors=False)
                    else:
                        os.remove(full_p)
                    item_freed += sz
                except Exception:
                    errors += 1

        freed_total += item_freed
        err_note = f" ({errors} itens em uso preservados)" if errors else ""
        report.append(f"  [OK] [{sid}] {it['name']} -> Liberado {_fmt_size(item_freed)}{err_note}.")

    report.append(f"\nTOTAL REAL LIBERADO: {_fmt_size(freed_total)}")
    return "\n".join(report)


def detect_duplicate_large_folders() -> str:
    r"""
    Procura pastas de jogos/aplicativos/bibliotecas duplicadas entre C:\, D:\ e F:\.
    """
    candidate_roots = [
        r"C:\Program Files (x86)\Steam\steamapps\common",
        r"C:\Program Files\Epic Games",
        r"C:\Games",
        r"C:\Jogos",
        r"D:\SteamLibrary\steamapps\common",
        r"D:\Games",
        r"D:\Jogos",
        r"F:\SteamLibrary\steamapps\common",
        r"F:\Steam\steamapps\common",
        r"F:\Epic Games",
        r"F:\Games",
        r"F:\Jogos",
    ]

    found_by_name: dict[str, list[str]] = {}
    for root in candidate_roots:
        if os.path.isdir(root):
            try:
                for entry in os.listdir(root):
                    full = os.path.join(root, entry)
                    if os.path.isdir(full):
                        key = entry.strip().lower()
                        found_by_name.setdefault(key, []).append(full)
            except Exception:
                pass

    dups = {k: v for k, v in found_by_name.items() if len(v) > 1}
    lines = ["[DETECTOR DE PASTAS DUPLICADAS ENTRE DISCOS (C:, D:, F:)]:"]
    if not dups:
        lines.append("  [OK] Nenhuma pasta de jogo/biblioteca duplicada encontrada nas rotas padrão.")
    else:
        for name, paths in sorted(dups.items()):
            lines.append(f"  [!] Duplicata detectada: '{name}'")
            for p in paths:
                sz, _ = _dir_size_bytes(p, max_files=8000)
                lines.append(f"      -> {p} (~{_fmt_size(sz)})")

    # Checa também onde estão os modelos do Ollama
    ollama_env = os.environ.get("OLLAMA_MODELS") or os.path.join(os.path.expanduser("~"), ".ollama", "models")
    ol_sz, _ = _dir_size_bytes(ollama_env, max_files=5000)
    lines.append(f"\n[OLLAMA MODELS]: Diretório atual -> {ollama_env} ({_fmt_size(ol_sz)})")
    if ollama_env.upper().startswith("C:") and os.path.exists("F:\\"):
        lines.append("  Dica: Você pode definir OLLAMA_MODELS=F:\\OllamaModels para não ocupar o SSD C:\\.")
    return "\n".join(lines)


def organize_folder(folder_path: str, apply: bool = False) -> str:
    """
    Organiza arquivos soltos em uma pasta por categoria (Imagens, Videos, Documentos, Instaladores, Arquivos, Codigo, Audio).
    Por padrão roda em modo PREVIEW (apply=False) para segurança.
    """
    folder = Path(folder_path).expanduser().resolve()
    if not folder.is_dir():
        return f"[ORGANIZADOR ERRO]: Pasta não encontrada: {folder}"

    categories = {
        "Imagens": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".ico"},
        "Videos": {".mp4", ".mkv", ".avi", ".mov", ".webm", ".wmv"},
        "Audio": {".mp3", ".wav", ".flac", ".ogg", ".m4a"},
        "Documentos": {".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".txt", ".md", ".csv"},
        "Compactados": {".zip", ".rar", ".7z", ".tar", ".gz", ".iso"},
        "Instaladores": {".exe", ".msi", ".msix", ".bat", ".apk"},
        "Codigo": {".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".cpp", ".c", ".h", ".ino", ".sh", ".ps1"},
    }

    plan = []
    for entry in folder.iterdir():
        if entry.is_file():
            ext = entry.suffix.lower()
            target_cat = "Outros"
            for cat, exts in categories.items():
                if ext in exts:
                    target_cat = cat
                    break
            plan.append((entry, folder / target_cat / entry.name, target_cat))

    if not plan:
        return f"[ORGANIZADOR]: Nenhum arquivo solto para organizar em {folder}."

    if not apply:
        counts = {}
        for _, _, cat in plan:
            counts[cat] = counts.get(cat, 0) + 1
        summary = "\n".join([f"  - {cat}: {cnt} arquivo(s)" for cat, cnt in sorted(counts.items())])
        return (
            f"[ORGANIZADOR // PREVIEW (NADA MOVIDO AINDA)] Pasta: {folder}\n"
            f"Total de arquivos soltos: {len(plan)}\n{summary}\n"
            f"Para aplicar de verdade, execute novamente com apply=True."
        )

    moved = 0
    for src, dst, _ in plan:
        dst.parent.mkdir(parents=True, exist_ok=True)
        final_dst = dst
        if final_dst.exists():
            final_dst = dst.with_name(f"{dst.stem}_{int(time.time())}{dst.suffix}")
        try:
            shutil.move(str(src), str(final_dst))
            moved += 1
        except Exception:
            pass
    return f"[ORGANIZADOR // CONCLUÍDO]: {moved}/{len(plan)} arquivos organizados em subpastas de {folder}."


def git_quick_tool(action: str = "status", repo_path: str = r"C:\ORACULO", message: str = "") -> str:
    """Ferramenta determinística de Git (status, log, diff, commit) sem gastar LLM."""
    act = (action or "status").strip().lower()
    if act == "status":
        cmd = ["git", "-C", repo_path, "status", "--short", "-b"]
    elif act == "log":
        cmd = ["git", "-C", repo_path, "log", "-n", "10", "--oneline"]
    elif act == "diff":
        cmd = ["git", "-C", repo_path, "diff", "--stat"]
    elif act == "commit":
        msg = message.strip() or f"chore: auto checkpoint {time.strftime('%Y-%m-%d %H:%M')}"
        subprocess.run(["git", "-C", repo_path, "add", "-A"], capture_output=True, text=True)
        cmd = ["git", "-C", repo_path, "commit", "-m", msg]
    else:
        return f"[GIT ERRO]: Ação '{act}' não suportada (use: status, log, diff, commit)."

    try:
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        out = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
        return f"[GIT {act.upper()} ({repo_path})]:\n{out or '(limpo / sem alterações)'}"
    except Exception as e:
        return f"[ERRO GIT]: {e}"


def run_interactive_cleaner():
    """Interface 1-clique independente para Faxineiro_Disco.bat (Custo $0, zero IA)."""
    os.system("cls" if os.name == "nt" else "clear")
    print("\033[35m╔═════════════════════════════════════════════════════════════════════════════╗")
    print("║        ORÁCULO SYSADMIN // FAXINEIRO DE DISCO 1-CLIQUE (CUSTO $0)           ║")
    print("╚═════════════════════════════════════════════════════════════════════════════╝\033[0m\n")

    print("\033[36m" + format_drives_report() + "\033[0m\n")
    print("\033[32m" + scan_safe_caches_report() + "\033[0m\n")
    print("\033[33m" + detect_duplicate_large_folders() + "\033[0m\n")

    print("\033[37mDigite os números que deseja limpar separados por vírgula (ex: 1,2,3,4,5)")
    print("Ou digite 'TODOS' (exceto Lixeira), ou '0' / Enter para sair sem apagar nada:\033[0m")
    choice = input("\n\033[94m[FAXINEIRO]\033[32m ══> \033[0m").strip()

    if not choice or choice == "0":
        print("\n\033[33m[CANCELADO]: Nenhum arquivo foi apagado.\033[0m")
        return

    if choice.upper() == "TODOS":
        selected = [1, 2, 3, 4, 5, 6, 7]
    else:
        selected = [int(tok.strip()) for tok in choice.replace(" ", ",").split(",") if tok.strip().isdigit()]

    if not selected:
        print("\n\033[31m[AVISO]: Nenhum número válido informado.\033[0m")
        return

    confirm = input(f"\033[33mConfirmar limpeza dos itens {selected}? (s/N): \033[0m").strip().lower()
    if confirm not in {"s", "sim", "y", "yes"}:
        print("\n\033[33m[VETADO]: Operação cancelada pelo operador.\033[0m")
        return

    print("\n\033[32m" + clean_selected_caches(selected) + "\033[0m\n")
    print("\033[36m" + format_drives_report() + "\033[0m\n")


if __name__ == "__main__":
    if "--report" in sys.argv:
        print(format_drives_report())
        print()
        print(scan_safe_caches_report())
        print()
        print(detect_duplicate_large_folders())
    else:
        run_interactive_cleaner()

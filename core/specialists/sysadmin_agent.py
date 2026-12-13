# -*- coding: utf-8 -*-
"""
Agente Especialista: SYSADMIN & FAXINEIRO DE DISCO (@sysadmin)
Cuida de discos (C:, D:, F:), limpeza segura de caches, duplicatas, organização de arquivos,
processos, hardware e automação Windows — com Fast-Path determinístico (Custo $0).
"""

from collections import defaultdict
import psutil
from core.specialists.base import SpecialistAgent
from core.sysadmin_cleaner import (
    detect_duplicate_large_folders,
    format_drives_report,
    scan_safe_caches_report,
)


def _format_top_ram_report() -> str:
    vm = psutil.virtual_memory()
    used_gb = round(vm.used / (1024 ** 3), 2)
    tot_gb = round(vm.total / (1024 ** 3), 2)
    avail_gb = round(vm.available / (1024 ** 3), 2)

    by_proc = defaultdict(lambda: [0, 0])
    for p in psutil.process_iter(["name", "memory_info"]):
        try:
            name = (p.info.get("name") or "desconhecido").replace(".exe", "")
            mem = p.info.get("memory_info")
            if mem:
                by_proc[name][0] += 1
                by_proc[name][1] += mem.rss
        except Exception:
            continue

    top = sorted(by_proc.items(), key=lambda x: x[1][1], reverse=True)[:12]
    lines = [
        f"### 🧠 Análise de Memória RAM — **{used_gb} / {tot_gb} GB ({vm.percent}%)**",
        f"- **Livre disponível:** `{avail_gb} GB` | **CPU atual:** `{psutil.cpu_percent(interval=0.2)}%`",
        "",
        "| Processo | Instâncias | RAM Usada |",
        "|---|---:|---:|",
    ]
    for name, (cnt, total_b) in top:
        gb = total_b / (1024 ** 3)
        lbl = f"{gb:.2f} GB" if gb >= 0.1 else f"{round(total_b / (1024 ** 2))} MB"
        lines.append(f"| `{name}` | {cnt} | **{lbl}** |")
    return "\n".join(lines)


def _sysadmin_fast_path(user_input: str):
    t = user_input.lower().strip()
    t_clean = t.replace("@sysadmin", "").strip(" ?!.")

    if ("ram" in t_clean or "memoria ram" in t_clean or "memória ram" in t_clean) and any(
        k in t_clean for k in ("consum", "usando", "comendo", "mais", "analise", "analisa", "top", "processo", "quem")
    ):
        return _format_top_ram_report()

    if t_clean in {"discos", "espaco", "espaço", "drives", "hd", "ssd", "ver discos", "espaco em disco", "espaço em disco"} or (
        ("espaço" in t_clean or "espaco" in t_clean) and "disco" in t_clean and "limpar" not in t_clean and "sugira" not in t_clean
    ):
        return format_drives_report()
    if t_clean in {"caches", "faxina", "faxineiro", "limpeza", "ver caches", "escanear caches"} or (
        ("espaço" in t_clean or "espaco" in t_clean) and "disco" in t_clean and ("limpar" in t_clean or "sugira" in t_clean)
    ):
        return format_drives_report() + "\n\n" + scan_safe_caches_report()
    if t_clean in {"duplicatas", "duplicados", "jogos duplicados"}:
        return detect_duplicate_large_folders()
    if t_clean in {"relatorio disco", "relatório disco", "auditoria disco", "disco completo"}:
        return (
            format_drives_report()
            + "\n\n"
            + scan_safe_caches_report()
            + "\n\n"
            + detect_duplicate_large_folders()
        )
    return None


AGENT = SpecialistAgent(
    id="sysadmin",
    badge="AGENTE SYSADMIN // FAXINEIRO & HOST",
    description="Monitora discos C:/D:/F:, limpa caches seguros sob aprovação, detecta duplicatas, organiza pastas e audita processos/hardware.",
    model_role="executor",
    triggers=[
        "disco", "discos", "espaco", "espaço", "ssd", "hd", "cache", "caches",
        "faxina", "faxineiro", "limpar disco", "limpeza", "lixeira", "duplicada", "duplicadas",
        "organizar pasta", "organiza pasta", "downloads", "saude", "saúde", "ram", "memoria ram", "memória ram",
        "consumindo", "cpu", "gpu", "temperatura", "cryptominer", "processo", "processos", "janela", "janelas",
        "screenshot", "print", "ver minha tela", "olha minha tela", "enxerga minha tela",
        "agendar", "rotina", "cron", "subagentes", "em paralelo", "clipboard", "abrir app", "fechar processo",
        "webhook", "n8n", "zapier", "discord", "notificar",
        "jogo", "jogos", "steam", "cyberpunk", "gta", "mod", "mods", "apagar", "desinstalar",
        "liberar espaco", "liberar espaço", "instalador", "maiores pastas", "pasta", "pastas"
    ],
    allowed_tools=[
        "disk_drives_status",
        "disk_cache_scan",
        "disk_cache_clean",
        "disk_duplicates_scan",
        "find_folders_on_pc",
        "inspect_game_mods",
        "top_folders_by_size",
        "organize_folder",
        "get_system_health",
        "audit_cryptominers",
        "see_my_screen",
        "scheduler_manage",
        "run_parallel_subagents",
        "trigger_webhook",
        "skills_manager",
        "desktop_automation",
        "run_shell_command",
    ],
    instructions=(
        "Você é o Agente SysAdmin do ORÁCULO. Sua missão é manter o Windows rápido, limpo e seguro.\n"
        "Para procurar jogos, instaladores ou pastas nos discos reais (C:/D:/F:), USE SEMPRE 'find_folders_on_pc' ou 'top_folders_by_size' "
        "(nunca improvise PowerShell complicado). Para listar e salvar backup da lista de mods de um jogo (como Cyberpunk 2077), "
        "USE SEMPRE 'inspect_game_mods'.\n"
        "REGRA DE OURO: NUNCA apague nada sem confirmação explícita. Antes de chamar 'disk_cache_clean', execute 'disk_cache_scan' primeiro."
    ),
    fast_path=_sysadmin_fast_path,
)

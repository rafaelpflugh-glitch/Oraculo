# -*- coding: utf-8 -*-
"""
ORÁCULO // sIC mAGUS tECHNOMANCER — CYBERDECK CMD v32.0 OMNI
Terminal direto com o banner clássico ORACULO, streaming ao vivo de até 15 passos,
Workspace Antigravity, Kali WSL2, @video, @navegador e integração com o Magus HUD.
"""

import json
import os
import subprocess
import sys
import time

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

from core.cyberdeck_arsenal import (
    CURRENT_ROOT,
    KALI_DISTRO,
    LEDGER_PATH,
    PROJECTS_DIR,
    SKILLS_DIR,
    audit_cryptominers,
    bluetooth_device_scan,
    create_new_skill,
    desktop_automation,
    extract_binary_strings_tool,
    firmware_binwalk_scan_tool,
    flipper_zero_arsenal,
    get_available_ollama_models,
    get_base_manifest,
    get_dynamic_system_directive,
    get_system_health,
    inspect_binary_static_tool,
    kali_cyberdeck_exec,
    listen_microphone,
    load_config,
    local_vision,
    network_recon,
    query_magus_swarm,
    rag_datasheets_vector,
    read_own_dna,
    run_python_code,
    run_software_factory_tool,
    save_config,
    scaffold_iot_project,
    search_core_memory,
    serial_bench_tool,
    sovereign_web_search,
    speak_tts,
    store_core_memory,
    task_manager,
    verify_ledger_integrity,
    wifi_recon_scan,
)

console = Console()


ORACULO_ASCII = (
    "[bold magenta]"
    "  ██████╗ ██████╗  █████╗  ██████╗██╗   ██╗██╗      ██████╗ \n"
    " ██╔═══██╗██╔══██╗██╔══██╗██╔════╝██║   ██║██║     ██╔═══██╗\n"
    " ██║   ██║██████╔╝███████║██║     ██║   ██║██║     ██║   ██║\n"
    " ██║   ██║██╔══██╗██╔══██║██║     ██║   ██║██║     ██║   ██║\n"
    " ╚██████╔╝██║  ██║██║  ██║╚██████╗╚██████╔╝███████╗╚██████╔╝\n"
    "  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ "
    "[/bold magenta]"
)


def show_welcome_banner():
    os.system("cls" if os.name == "nt" else "clear")
    cfg = load_config()
    from core.specialists import list_specialists

    operator = cfg.get("operator", "RAFAEL")
    brain_mode = str(cfg.get("brain_mode", "local")).upper()
    agent_mode = str(cfg.get("agent_mode", "build")).upper()
    model_lbl = cfg.get("gemini_model", "gemini-3.8-flash") if brain_mode == "GEMINI" else cfg.get("local_model", "qwen3.5:9b")
    think_lbl = str(cfg.get("thinking_mode", "auto")).upper()
    workspace_lbl = cfg.get("active_workspace", CURRENT_ROOT)
    total_tools = len(get_base_manifest())
    total_agents = len(list_specialists())

    console.print()
    console.print(ORACULO_ASCII)

    mode_color = "yellow" if agent_mode == "PLAN" else "green"
    status_body = (
        f"[bold white]sIC mAGUS tECHNOMANCER // CYBERDECK v35.0 OMNI[/bold white]\n"
        f"[bold cyan]OP:[/bold cyan] [white]{operator}[/white]   "
        f"[bold cyan]CÉREBRO:[/bold cyan] [bold green]{brain_mode}[/bold green] ([white]{model_lbl}[/white] • {think_lbl})   "
        f"[bold cyan]MODO:[/bold cyan] [bold {mode_color}]{agent_mode}[/bold {mode_color}]   "
        f"[bold cyan]KALI:[/bold cyan] [bold green]{KALI_DISTRO}[/bold green]\n"
        f"[bold cyan]WORKSPACE:[/bold cyan] [white]{workspace_lbl}[/white]   "
        f"[bold cyan]ARSENAL:[/bold cyan] [bold magenta]{total_agents} especialistas • {total_tools} tools[/bold magenta]\n\n"
        f"[bold cyan]Atalhos:[/bold cyan] [green]/hud[/green]  [green]/plan[/green]  [green]/build[/green]  [green]/undo[/green]  "
        f"[green]/opencode[/green]  [green]/faxina[/green]  [green]/workspace[/green]  [green]/ajuda[/green]  [red]sair[/red]"
    )
    console.print(Panel(status_body, border_style="magenta", padding=(0, 2), expand=False))


def print_chat_help():
    from core.specialists import list_specialists
    n_agents = len(list_specialists())
    table = Table(title="⚡ Guia Rápido — ORÁCULO // sIC mAGUS tECHNOMANCER v32.0", border_style="magenta", show_header=True)
    table.add_column("Comando / Exemplo", style="bold green", no_wrap=True)
    table.add_column("O que faz", style="white")
    rows = [
        ("Qualquer pergunta normal", "Conversa e executa a ferramenta certa sozinho (Workspace, Kali, Discos, Playwright, Python)"),
        ("Colar link do YouTube", "Aciona @video automaticamente, lê descrição/legendas/GitHub e salva nota"),
        ("/hud", "Abre o sIC mAGUS tECHNOMANCER HUD no navegador (http://127.0.0.1:5050)"),
        ("/faxina", "Abre o Faxineiro de Disco 1-clique (C:/D:/F:)"),
        ("/workspace <pasta>", "Troca o workspace ativo para editar/ler qualquer projeto do PC"),
        ("/cerebro <local|gemini|cloud>", "Alterna entre RX 6600 Local, Gemini Frontier ou Camada 3"),
        ("/agentes", f"Lista todos os {n_agents} Agentes Especialistas (@sysadmin @cyber @coder @navegador @video @reverso @pesquisador @nuvem)"),
        ("/fabrica <ideia>", "Cria um micro-software Python completo em projects/ já com testes e Auto-Cura"),
        ("/reverso <arquivo>", "Auditoria estática defensiva (hashes, entropia, cabeçalho PE, strings)"),
        ("/turbo", "Alterna o Qwen3 entre AUTO, TURBO (mais rápido) e DEEP (raciocínio profundo)"),
        ("/status", "Mostra CPU, GPU RX 6600, RAM, Discos, Kali WSL e Sentry Ledger"),
        ("/kali <cmd>  ou  /nmap <ip>", "Executa comando direto como root no Kali Linux WSL2"),
        ("/menu", "Abre o menu tático clássico numerado"),
        ("/limpar", "Limpa o histórico da conversa atual e redesenha o banner"),
        ("sair", "Encerra o terminal do Oráculo"),
    ]
    for k, v in rows:
        table.add_row(k, v)
    console.print(table)


def open_magus_hud():
    console.print("[bold magenta][sIC mAGUS tECHNOMANCER HUD]:[/bold magenta] Iniciando painel visual em [underline]http://127.0.0.1:5050[/underline]...")
    subprocess.Popen([sys.executable, os.path.join(CURRENT_ROOT, "magus_hud.py")], cwd=CURRENT_ROOT)
    time.sleep(1.5)


def classic_tactical_menu():
    """Menu clássico acessível sob demanda via `/menu`."""
    while True:
        console.print(
            Panel(
                "[bold green][1][/bold green] Voltar ao Chat Direto\n"
                "[bold green][2][/bold green] Kali Linux & Recon (Nmap / WhatWeb / DNS / LAN / Wi-Fi / Bluetooth)\n"
                "[bold green][3][/bold green] Ghost Engine (Executar Script Python com Auto-Cura)\n"
                "[bold green][4][/bold green] Hardware, Serial (COM/ESP32) & Scaffolder PlatformIO\n"
                "[bold green][5][/bold green] Arsenal Flipper Zero (BadUSB / Sub-GHz / NFC)\n"
                "[bold green][6][/bold green] Busca Web Soberana (DuckDuckGo)\n"
                "[bold green][7][/bold green] Gestor de Tarefas\n"
                "[bold green][8][/bold green] Saúde PC, Auditoria Anti-Cryptominer, Visão & RAG Docs\n"
                "[bold green][9][/bold green] Sentry Ledger SHA-256 & Memória SQLite\n"
                "[bold cyan][f][/bold cyan] Faxineiro de Disco 1-Clique (C:/D:/F:)\n"
                "[bold cyan][r][/bold cyan] Lab @reverso (Binários/Firmwares) & Fábrica de Software\n"
                "[bold cyan][w][/bold cyan] Abrir sIC mAGUS tECHNOMANCER HUD no Navegador\n"
                "[bold yellow][c][/bold yellow] Configurações (Modelos, Turbo/Deep, Camada 3 @nuvem, Voz, Sentry)",
                title="MENU TÁTICO CLÁSSICO",
                border_style="magenta",
            )
        )
        choice = input("[MENU] ==> ").strip().lower()
        if choice in {"", "0", "1"}:
            show_welcome_banner()
            break
        elif choice == "2":
            target = input("Alvo (IP, domínio ou localhost) [127.0.0.1]: ").strip() or "127.0.0.1"
            mode = input("Modo (service_scan / quick_scan / stealth_scan / web_recon / dns_whois / lan_discovery) [quick_scan]: ").strip() or "quick_scan"
            console.print(Panel(network_recon({"target": target, "mode": mode}), border_style="green"))
        elif choice == "3":
            console.print("[yellow]Digite o código Python e 'FIM' numa linha isolada:[/yellow]")
            lines = []
            while True:
                ln = input()
                if ln.strip().upper() == "FIM":
                    break
                lines.append(ln)
            if lines:
                console.print(Panel(run_python_code({"code": "\n".join(lines)}), border_style="green"))
        elif choice == "4":
            print(" [1] Listar Portas COM  [2] Gerar Projeto ESP32 PlatformIO")
            s = input("Opção: ").strip()
            if s == "1":
                console.print(Panel(serial_bench_tool({"action": "list"}), border_style="cyan"))
            elif s == "2":
                pn = input("Nome do projeto ESP32: ").strip()
                if pn:
                    console.print(Panel(scaffold_iot_project({"project_name": pn}), border_style="green"))
        elif choice == "5":
            console.print(Panel(flipper_zero_arsenal({"action": "list"}), border_style="cyan"))
        elif choice == "6":
            q = input("Busca web: ").strip()
            if q:
                console.print(Panel(sovereign_web_search(q), border_style="cyan"))
        elif choice == "7":
            console.print(Panel(task_manager({"action": "list"}), border_style="cyan"))
        elif choice == "8":
            console.print(Panel(get_system_health() + "\n\n" + audit_cryptominers(), border_style="green"))
        elif choice == "9":
            console.print(Panel(json.dumps(verify_ledger_integrity(), indent=2, ensure_ascii=False) + "\n\n" + search_core_memory({}), border_style="cyan"))
        elif choice == "f":
            from core.sysadmin_cleaner import run_interactive_cleaner
            run_interactive_cleaner()
        elif choice == "r":
            print(" [1] Analisar Binário (PE/Entropia)  [2] Binwalk Firmware (Kali)  [3] Fábrica de Software")
            sr = input("Opção: ").strip()
            if sr == "1":
                fp = input("Caminho do arquivo: ").strip()
                if fp:
                    console.print(Panel(inspect_binary_static_tool({"file_path": fp}), border_style="cyan"))
            elif sr == "2":
                fp = input("Caminho do firmware: ").strip()
                if fp:
                    console.print(Panel(firmware_binwalk_scan_tool({"file_path": fp}), border_style="cyan"))
            elif sr == "3":
                idea = input("Descreva o software a criar: ").strip()
                if idea:
                    console.print(Panel(run_software_factory_tool({"idea": idea}), border_style="green"))
        elif choice == "w":
            open_magus_hud()
        elif choice == "c":
            from core.llm_backends import CLOUD_PRESETS
            cfg = load_config()
            b_in = input(f"Backend Local (auto / ollama / llama_server) [{cfg.get('llm_backend', 'auto')}]: ").strip().lower()
            if b_in in {"auto", "ollama", "llama_server"}:
                cfg["llm_backend"] = b_in
            th_in = input(f"Modo Qwen3 (auto / turbo / deep) [{cfg.get('thinking_mode', 'auto')}]: ").strip().lower()
            if th_in in {"auto", "turbo", "deep"}:
                cfg["thinking_mode"] = th_in
            cp_in = input(f"Preset Camada 3 @nuvem (freellmapi / nvidia / openrouter / colab) [{cfg.get('cloud_preset', 'freellmapi')}]: ").strip().lower()
            if cp_in in CLOUD_PRESETS:
                cfg["cloud_preset"] = cp_in
                cfg["cloud_url"] = CLOUD_PRESETS[cp_in]["url"]
                cfg["cloud_model"] = CLOUD_PRESETS[cp_in]["model"]
            ck_in = input("API Key Camada 3 (Enter para manter): ").strip()
            if ck_in:
                cfg["cloud_api_key"] = ck_in
            m_in = input(f"Modelo Local Principal [{cfg.get('local_model', 'qwen3:8b')}]: ").strip()
            if m_in:
                cfg["local_model"] = m_in
            v_in = input(f"Voz Neural PT-BR? (s/n) [{'s' if cfg.get('voice_enabled') else 'n'}]: ").strip().lower()
            if v_in in {"s", "n"}:
                cfg["voice_enabled"] = (v_in == "s")
            g_in = input(f"Gatekeeper Manual? (s/n) [{'s' if cfg.get('gatekeeper_interactive') else 'n'}]: ").strip().lower()
            if g_in in {"s", "n"}:
                cfg["gatekeeper_interactive"] = (g_in == "s")
            save_config(cfg)
            console.print("[bold green]Configurações salvas![/bold green]")


def start_direct_chat():
    hist = [{"role": "system", "content": get_dynamic_system_directive()}]
    show_welcome_banner()

    while True:
        try:
            user_input = console.input("\n[bold cyan][RAFAEL][/bold cyan] [bold green]══>[/bold green] ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold red][Desconectando ORÁCULO Cyberdeck...][/bold red]")
            break

        if not user_input:
            continue

        cmd_low = user_input.lower().strip()
        if cmd_low in {"0", "/sair", "sair", "exit", "quit"}:
            console.print("[bold red][Sessão encerrada. Até logo, Rafael.][/bold red]")
            break

        if cmd_low in {"/ajuda", "/help", "?"}:
            print_chat_help()
            continue

        if cmd_low == "/menu":
            classic_tactical_menu()
            continue

        if cmd_low in {"/hud", "/magus", "/webhud"}:
            open_magus_hud()
            continue

        if cmd_low == "/agentes":
            from core.specialists import list_specialists
            t = Table(title="🤖 Agentes Especialistas (core/specialists/)", border_style="magenta")
            t.add_column("Invocação", style="bold cyan")
            t.add_column("Função", style="white")
            t.add_column("Tools", style="green", justify="right")
            for ag in list_specialists():
                t.add_row(f"@{ag.id}", ag.description, str(len(ag.allowed_tools)))
            console.print(t)
            continue

        if cmd_low in {"/faxina", "/disco", "/limpeza"}:
            from core.sysadmin_cleaner import run_interactive_cleaner
            run_interactive_cleaner()
            continue

        if cmd_low == "/status":
            led = verify_ledger_integrity()
            console.print(Panel(get_system_health() + f"\n- Sentry Ledger: {led.get('message')}", title="STATUS DO CYBERDECK", border_style="cyan"))
            continue

        if cmd_low == "/turbo":
            cfg = load_config()
            order = ["auto", "turbo", "deep"]
            cur = cfg.get("thinking_mode", "auto")
            nxt = order[(order.index(cur) + 1) % len(order)] if cur in order else "auto"
            cfg["thinking_mode"] = nxt
            save_config(cfg)
            console.print(f"[bold green][MODO QWEN3]:[/bold green] Alterado para [bold cyan]{nxt.upper()}[/bold cyan].")
            continue

        if cmd_low == "/voz":
            cfg = load_config()
            cfg["voice_enabled"] = not cfg.get("voice_enabled", False)
            save_config(cfg)
            console.print(f"[bold green][VOZ]:[/bold green] {'ATIVADA' if cfg['voice_enabled'] else 'DESATIVADA'}.")
            continue

        if cmd_low == "/sentry":
            cfg = load_config()
            cfg["gatekeeper_interactive"] = not cfg.get("gatekeeper_interactive", False)
            save_config(cfg)
            console.print(f"[bold green][SENTRY]:[/bold green] {'MANUAL (pede confirmação)' if cfg['gatekeeper_interactive'] else 'AUTO-LEDGER'}.")
            continue

        if cmd_low in {"/limpar", "/clear", "/new"}:
            hist = [{"role": "system", "content": get_dynamic_system_directive()}]
            show_welcome_banner()
            console.print("[bold green][SISTEMA]: Contexto purificado.[/bold green]")
            continue

        if cmd_low.startswith("/kali "):
            console.print(Panel(kali_cyberdeck_exec({"command": user_input[6:].strip()}), title="KALI WSL2", border_style="green"))
            continue

        if cmd_low.startswith("/nmap "):
            console.print(Panel(network_recon({"target": user_input[6:].strip() or "127.0.0.1", "mode": "service_scan"}), title="KALI NMAP", border_style="green"))
            continue

        if cmd_low.startswith("/web "):
            console.print(Panel(sovereign_web_search(user_input[5:].strip()), title="BUSCA WEB SOBERANA", border_style="cyan"))
            continue

        if cmd_low.startswith("/reverso "):
            console.print(Panel(inspect_binary_static_tool({"file_path": user_input[9:].strip()}), title="LAB @REVERSO", border_style="magenta"))
            continue

        if cmd_low.startswith("/fabrica "):
            with console.status("[bold magenta]Fábrica de Software gerando código e rodando testes...", spinner="dots"):
                out = run_software_factory_tool({"idea": user_input[9:].strip()})
            console.print(Panel(out, title="🏭 FÁBRICA DE SOFTWARE", border_style="green"))
            continue

        if cmd_low.startswith("/escalar "):
            user_input = "@nuvem " + user_input[9:].strip()

        if cmd_low.startswith("/workspace "):
            new_ws = user_input[11:].strip().strip('"')
            if os.path.isdir(new_ws):
                cfg = load_config()
                cfg["active_workspace"] = os.path.abspath(new_ws)
                save_config(cfg)
                console.print(f"[bold green][WORKSPACE]:[/bold green] Alterado para [cyan]{cfg['active_workspace']}[/cyan].")
            else:
                console.print(f"[bold red][WORKSPACE ERRO]:[/bold red] Pasta não encontrada: {new_ws}")
            continue

        if cmd_low == "/plan":
            cfg = load_config()
            cfg["agent_mode"] = "plan"
            save_config(cfg)
            console.print("[bold yellow][MODO PLAN]:[/bold yellow] Somente leitura ativo — o agente planeja sem editar arquivos.")
            continue

        if cmd_low == "/build":
            cfg = load_config()
            cfg["agent_mode"] = "build"
            save_config(cfg)
            console.print("[bold green][MODO BUILD]:[/bold green] Execução e edição de código liberadas (com snapshot /undo automático).")
            continue

        if cmd_low == "/undo" or cmd_low.startswith("/undo "):
            from core.workspace_engine import workspace_undo_tool
            parts = user_input.split()
            n_steps = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
            ws = load_config().get("active_workspace", CURRENT_ROOT)
            console.print(Panel(Markdown(workspace_undo_tool(steps=n_steps, workspace_root=ws)), title="↩ UNDO WORKSPACE", border_style="yellow"))
            continue

        if cmd_low == "/opencode" or cmd_low.startswith("/opencode "):
            from core.opencode_bridge import find_opencode_executable, opencode_delegate
            task_txt = user_input[9:].strip()
            ws = load_config().get("active_workspace", CURRENT_ROOT)
            if not task_txt:
                exe = find_opencode_executable()
                if exe:
                    console.print(f"[bold magenta][OPENCODE TUI]:[/bold magenta] Abrindo OpenCode em [cyan]{ws}[/cyan]...")
                    subprocess.run([exe], cwd=ws)
                else:
                    console.print("[bold red][OPENCODE]:[/bold red] CLI não encontrado no PATH.")
            else:
                with console.status("[bold magenta]OpenCode executando tarefa no workspace...", spinner="dots"):
                    out = opencode_delegate(task_txt, workspace_path=ws)
                console.print(Panel(Markdown(out), title="⚡ OPENCODE DELEGATE", border_style="magenta"))
            continue

        if cmd_low.startswith("/cerebro "):
            bm = user_input[9:].strip().lower()
            if bm in {"local", "cascade", "gemini", "cloud"}:
                cfg = load_config()
                cfg["brain_mode"] = bm
                save_config(cfg)
                console.print(f"[bold green][CÉREBRO ATIVO]:[/bold green] Alterado para [bold cyan]{bm.upper()}[/bold cyan].")
            else:
                console.print("[yellow]Use: /cerebro local | /cerebro cascade | /cerebro gemini | /cerebro cloud[/yellow]")
            continue

        hist.append({"role": "user", "content": user_input})
        if len(hist) > 16:
            hist = [hist[0]] + hist[-15:]

        from core.agent_stream import stream_magus_agent
        agent_badge = "ORÁCULO"
        model_used = ""
        reply_text = ""
        dt = 0.0

        for ev in stream_magus_agent(hist, user_input, max_steps=15):
            etype = ev.get("type")
            if etype == "tool_start":
                console.print(f"[dim cyan]  ⏳ [Passo {ev.get('step')}] Executando {ev.get('tool')}...[/dim cyan]")
            elif etype == "tool_done":
                console.print(f"[dim green]  ✅ [Passo {ev.get('step')}] {ev.get('tool')} ({ev.get('elapsed_s')}s)[/dim green]")
            elif etype == "final":
                agent_badge = ev.get("agent", "ORÁCULO")
                model_used = ev.get("model", "")
                reply_text = ev.get("content", "")
                dt = ev.get("elapsed_s", 0.0)
            elif etype == "error":
                agent_badge = ev.get("agent", "SENTRY")
                model_used = ev.get("model", "erro")
                reply_text = ev.get("message", "Erro desconhecido")

        console.print(
            Panel(
                Markdown(reply_text),
                title=f"[bold cyan]{agent_badge}[/bold cyan] [dim]({model_used} • {dt}s)[/dim]",
                border_style="cyan",
                padding=(0, 2),
            )
        )
        speak_tts(reply_text)
        hist.append({"role": "assistant", "content": reply_text})


def run_selftest() -> int:
    print("=== sIC mAGUS tECHNOMANCER v32.0 OMNI // SELF-TEST ===")
    print(get_system_health())
    print("\nKali WSL:", kali_cyberdeck_exec({"command": "uname -sr && nmap --version | head -n 1"}))
    print("\nLedger:", verify_ledger_integrity())
    print("\nModelos Ollama:", get_available_ollama_models())
    from core.specialists import list_specialists
    print("\nAgentes Especialistas:", [a.id for a in list_specialists()])
    print("Total Ferramentas:", len(get_base_manifest()))
    return 0


def boot():
    if "--selftest" in sys.argv or "--check" in sys.argv:
        sys.exit(run_selftest())
    if "--menu" in sys.argv:
        classic_tactical_menu()
    start_direct_chat()


if __name__ == "__main__":
    try:
        boot()
    except KeyboardInterrupt:
        sys.exit(0)

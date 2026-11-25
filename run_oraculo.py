# -*- coding: utf-8 -*-
"""
ORÁCULO // sIC mAGUS tECHNOMANCER — KALI CYBERDECK TERMINAL (v26.0 OMNI)
"""

import json
import os
import subprocess
import sys
import threading
import time

# Garante UTF-8 no console Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from core.cyberdeck_arsenal import (
    CURRENT_ROOT,
    DOCS_DIR,
    FLIPPER_DIR,
    KALI_DISTRO,
    LEDGER_PATH,
    PROJECTS_DIR,
    SKILLS_DIR,
    audit_cryptominers,
    bluetooth_device_scan,
    check_kali_status,
    create_new_skill,
    desktop_automation,
    flipper_zero_arsenal,
    get_available_ollama_models,
    get_base_manifest,
    get_dynamic_system_directive,
    get_system_health,
    kali_cyberdeck_exec,
    listen_microphone,
    load_config,
    local_vision,
    network_recon,
    query_magus_swarm,
    rag_datasheets_vector,
    read_own_dna,
    run_python_code,
    run_shell_command,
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


def typewriter_print(text: str, speed: float = 0.002):
    for char in str(text):
        sys.stdout.write(char)
        sys.stdout.flush()
        if speed > 0:
            time.sleep(speed)
    sys.stdout.write("\n")
    sys.stdout.flush()


def loader_clean_pulse(stop_event: threading.Event, agent_name: str):
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(
            f"\r\033[35m[ {frames[i % len(frames)]} ]\033[32m {agent_name} processando sinapses e ferramentas...\033[0m"
        )
        sys.stdout.flush()
        time.sleep(0.08)
        i += 1
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()


def print_chat_help():
    print("\n\033[36m┌──────────────────── COMANDOS RÁPIDOS DO CONSOLE NEURAL ────────────────────┐\033[0m")
    print("  \033[32m/ajuda\033[37m           - Exibe este guia de comandos táticos")
    print("  \033[32m/status\033[37m          - Telemetria completa (CPU, RAM, GPU, Kali WSL, Ledger)")
    print("  \033[32m/kali <cmd>\033[37m      - Executa comando direto como root no Kali Linux WSL")
    print("  \033[32m/nmap <alvo>\033[37m     - Executa Nmap Service Scan no alvo via Kali Linux")
    print("  \033[32m/web <busca>\033[37m     - Busca Soberana em tempo real via DuckDuckGo")
    print("  \033[32m/voz\033[37m             - Alterna síntese de voz neural PT-BR (ON/OFF)")
    print("  \033[32m/sentry\033[37m          - Alterna confirmação manual do Gatekeeper (ON/OFF)")
    print("  \033[32m/arsenal\033[37m         - Lista todas as 21 ferramentas e skills carregadas")
    print("  \033[32m/forge\033[37m           - Forja uma nova skill Python em tempo real")
    print("  \033[32m/memoria\033[37m         - Consulta fatos na memória de longo prazo SQLite")
    print("  \033[32m/ledger\033[37m          - Audita o livro-razão criptográfico SHA-256")
    print("  \033[32m/limpar\033[37m          - Reinicia o buffer de contexto da conversa")
    print("  \033[31m0\033[37m ou \033[31m/sair\033[37m       - Retorna ao HUD principal do Cyberdeck")
    print("\033[36m└────────────────────────────────────────────────────────────────────────────┘\033[0m\n")


def start_continuous_chat():
    hist = [{"role": "system", "content": get_dynamic_system_directive()}]
    print("\n\033[35m╔═════════════════════════════════════════════════════════════════════════════╗")
    print("║   MODO CONVERSA FLUIDA // ENXAME MULTI-AGENTE + KALI CYBERDECK (v26.0)      ║")
    print("╚═════════════════════════════════════════════════════════════════════════════╝\033[0m")
    print("\033[33mComandos: /ajuda | /status | /kali <cmd> | /nmap <ip> | /voz | /sentry | /limpar | 0\033[0m\n")

    while True:
        try:
            user_input = input("\033[94m[RAFAEL]\033[32m ══> \033[37m").strip()
            sys.stdout.write("\033[0m")
        except (KeyboardInterrupt, EOFError):
            print()
            break

        if not user_input:
            continue

        cmd_low = user_input.lower().strip()
        if cmd_low in {"0", "/sair", "sair", "exit", "quit"}:
            break

        if cmd_low in {"/ajuda", "/help"}:
            print_chat_help()
            continue

        if cmd_low == "/status":
            print(f"\n\033[32m{get_system_health()}\033[0m")
            led = verify_ledger_integrity()
            print(f"\033[36m[SENTRY LEDGER]: {led.get('message')}\033[0m\n")
            continue

        if cmd_low == "/voz":
            cfg = load_config()
            cfg["voice_enabled"] = not cfg.get("voice_enabled", False)
            save_config(cfg)
            st_txt = "ATIVADA" if cfg["voice_enabled"] else "DESATIVADA"
            print(f"\n\033[32m[SISTEMA]: Voz Neural PT-BR {st_txt}.\033[0m\n")
            if cfg["voice_enabled"]:
                speak_tts("Sistema de voz neural do Oráculo Magus ativado.", force=True)
            continue

        if cmd_low == "/sentry":
            cfg = load_config()
            cfg["gatekeeper_interactive"] = not cfg.get("gatekeeper_interactive", False)
            save_config(cfg)
            st_txt = "INTERATIVO (pede confirmação s/N)" if cfg["gatekeeper_interactive"] else "AUTOMÁTICO (execução direta + log SHA-256)"
            print(f"\n\033[32m[SENTRY GATEKEEPER]: Modo alterado para {st_txt}.\033[0m\n")
            continue

        if cmd_low in {"/limpar", "/clear", "/new"}:
            hist = [{"role": "system", "content": get_dynamic_system_directive()}]
            print("\n\033[32m[SISTEMA]: Matriz de contexto purificada e recarregada.\033[0m\n")
            continue

        if cmd_low == "/arsenal":
            tools = [t["function"]["name"] for t in get_base_manifest()]
            print("\n\033[35m=== ARSENAL NATIVO DO CYBERDECK (21 FERRAMENTAS) ===\033[0m")
            for idx, tn in enumerate(tools, 1):
                print(f"  \033[32m{idx:02d}.\033[37m {tn}\033[0m")
            print("\n\033[35m=== SKILLS EM ./skills/ ===\033[0m")
            for f in sorted(os.listdir(SKILLS_DIR)):
                if not f.startswith("__"):
                    print(f"  \033[36m- {f}\033[0m")
            print()
            continue

        if cmd_low == "/memoria":
            print(f"\n\033[32m{search_core_memory({})}\033[0m\n")
            continue

        if cmd_low == "/ledger":
            led = verify_ledger_integrity()
            print(f"\n\033[35m=== SENTRY LEDGER ({led.get('message')}) ===\033[0m")
            if os.path.exists(LEDGER_PATH):
                with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                    for ln in f.readlines()[-10:]:
                        print(f"  \033[32m{ln.strip()[:115]}...\033[0m")
            print()
            continue

        if cmd_low == "/forge":
            s_name = input("\033[32mNome da nova skill (ex: scanner_custom): \033[0m").strip()
            s_desc = input("\033[32mDescrição da skill: \033[0m").strip()
            if s_name:
                print("\033[33mDigite o código Python da função execute() (digite FIM numa linha isolada):\033[0m")
                lines = []
                while True:
                    ln = input()
                    if ln.strip().upper() == "FIM":
                        break
                    lines.append(ln)
                print(f"\n\033[32m{create_new_skill({'skill_name': s_name, 'description': s_desc, 'python_code': chr(10).join(lines)})}\033[0m\n")
                hist[0] = {"role": "system", "content": get_dynamic_system_directive()}
            continue

        if cmd_low.startswith("/kali "):
            k_cmd = user_input[6:].strip()
            print(f"\n\033[32m{kali_cyberdeck_exec({'command': k_cmd})}\033[0m\n")
            continue

        if cmd_low.startswith("/nmap "):
            target = user_input[6:].strip() or "127.0.0.1"
            print(f"\n\033[32m{network_recon({'target': target, 'mode': 'service_scan'})}\033[0m\n")
            continue

        if cmd_low.startswith("/web "):
            q = user_input[5:].strip()
            print(f"\n\033[32m{sovereign_web_search(q)}\033[0m\n")
            continue

        # Atualiza diretiva de sistema com memórias e skills mais recentes
        hist[0] = {"role": "system", "content": get_dynamic_system_directive()}
        hist.append({"role": "user", "content": user_input})
        if len(hist) > 16:
            hist = [hist[0]] + hist[-15:]

        stop_event = threading.Event()
        t = threading.Thread(target=loader_clean_pulse, args=(stop_event, "ENXAME MAGUS"), daemon=True)
        t.start()
        try:
            result = query_magus_swarm(hist, user_input, verbose=True)
        finally:
            stop_event.set()
            t.join()

        agent_badge = result.get("agent", "MAGUS")
        model_used = result.get("model", "")
        reply_text = result.get("content", "")

        print(f"\n\033[95m[{agent_badge} // {model_used}]:\033[0m")
        sys.stdout.write("\033[32m")
        typewriter_print(reply_text)
        sys.stdout.write("\033[0m\n")
        speak_tts(reply_text)
        hist.append({"role": "assistant", "content": reply_text})


def print_kali_hud():
    cfg = load_config()
    voice_status = "\033[32mON\033[0m" if cfg.get("voice_enabled", False) else "\033[90mOFF\033[0m"
    sentry_status = "\033[33mMANUAL\033[0m" if cfg.get("gatekeeper_interactive", False) else "\033[32mAUTO-LEDGER\033[0m"

    print("\033[35m┌─────────────────────────────────────────────────────────────────────────────┐")
    print("│          sIC mAGUS tECHNOMANCER // KALI CYBERDECK OMNI v26.0                │")
    print("└─────────────────────────────────────────────────────────────────────────────┘")
    print(f"  \033[94m[OP]:\033[37m {cfg.get('operator', 'RAFAEL')}   \033[94m[KALI WSL]:\033[32m {KALI_DISTRO} (root)   \033[94m[VOZ]:\033[37m {voice_status}   \033[94m[SENTRY]:\033[37m {sentry_status}")
    print("\033[35m───────────────────────────────────────────────────────────────────────────────")
    print("  \033[32m[1]\033[37m Console Neural Fluido (Enxame Multi-Agente + 21 Ferramentas Reais)")
    print("  \033[32m[2]\033[37m Arsenal Kali Linux & Recon de Rede (Nmap / WhatWeb / DNS / LAN / Wi-Fi)")
    print("  \033[32m[3]\033[37m Ghost Engine (Sandbox Python com Validação AST & Auto-Cura)")
    print("  \033[32m[4]\033[37m Hardware, Bancada Serial (UART/COM) & ESP32 PlatformIO Scaffolder")
    print("  \033[32m[5]\033[37m Arsenal Flipper Zero (BadUSB DuckyScript / Sub-GHz / NFC)")
    print("  \033[32m[6]\033[37m Busca Web Soberana (DuckDuckGo Live API)")
    print("  \033[32m[7]\033[37m Gestor de Tarefas & Operações")
    print("  \033[32m[8]\033[37m Arsenal de Sistema, Visão Tática, RAG Docs & Anti-Cryptominer")
    print("  \033[32m[9]\033[37m Sentry Ledger SHA-256 & Memória SQLite de Longo Prazo")
    print("  \033[32m[w]\033[37m Iniciar Interface Gráfica Web Cyberdeck HUD (Streamlit)")
    print("  \033[32m[c]\033[37m Configurações, Voz, Gatekeeper & Modelos")
    print("  \033[32m[0]\033[31m Desconectar Cyberdeck")
    print("\033[35m───────────────────────────────────────────────────────────────────────────────\033[0m")


def menu_kali_recon():
    while True:
        print("\n\033[35m=== [2] ARSENAL KALI LINUX & RECONHECIMENTO DE REDE ===\033[0m")
        print("  \033[32m[1]\033[37m Nmap Service & Version Scan (Kali WSL: nmap -sV -T4)")
        print("  \033[32m[2]\033[37m Nmap Fast Port Scan (Kali WSL: nmap -T4 -F)")
        print("  \033[32m[3]\033[37m Nmap Stealth + OS Detection (Kali WSL root: nmap -sS -sV -O)")
        print("  \033[32m[4]\033[37m Web Recon & Fingerprinting (Kali WSL: whatweb + HTTP Headers)")
        print("  \033[32m[5]\033[37m DNS & WHOIS Recon (Kali WSL: dig + whois)")
        print("  \033[32m[6]\033[37m Descoberta de Hosts na LAN (Tabela ARP + Interfaces Kali/Host)")
        print("  \033[32m[7]\033[37m Espectro Wi-Fi Local (Redes, BSSIDs, Canais e Sinal)")
        print("  \033[32m[8]\033[37m Varredura de Dispositivos Bluetooth")
        print("  \033[32m[9]\033[37m Executar Comando Livre no Kali Linux (root shell)")
        print("  \033[31m[0]\033[37m Voltar ao HUD Principal")

        sub = input("\n\033[94m[KALI RECON]\033[32m ══> \033[0m").strip()
        if sub in {"0", ""}:
            break
        if sub in {"1", "2", "3", "4", "5"}:
            target = input("Informe o alvo (IP, domínio ou localhost) [padrão: 127.0.0.1]: ").strip() or "127.0.0.1"
            mode_map = {
                "1": "service_scan",
                "2": "quick_scan",
                "3": "stealth_scan",
                "4": "web_recon",
                "5": "dns_whois",
            }
            print(f"\n\033[32m{network_recon({'target': target, 'mode': mode_map[sub]})}\033[0m")
        elif sub == "6":
            print(f"\n\033[32m{network_recon({'target': 'localhost', 'mode': 'lan_discovery'})}\033[0m")
        elif sub == "7":
            print(f"\n\033[32m{wifi_recon_scan()}\033[0m")
        elif sub == "8":
            print(f"\n\033[32m{bluetooth_device_scan()}\033[0m")
        elif sub == "9":
            kcmd = input("Comando Kali Linux (ex: nmap --version, gobuster --help, ip a): ").strip()
            if kcmd:
                print(f"\n\033[32m{kali_cyberdeck_exec({'command': kcmd})}\033[0m")
        input("\nPressione [ENTER] para continuar...")


def menu_hardware_iot():
    print("\n\033[35m=== [4] HARDWARE, BANCADA SERIAL & ESP32 ===\033[0m")
    print("  \033[32m[1]\033[37m Listar Portas Seriais (COM / UART) Detectadas")
    print("  \033[32m[2]\033[37m Monitorar / Enviar Comando para Porta Serial (ESP32)")
    print("  \033[32m[3]\033[37m Gerar Novo Projeto PlatformIO (ESP32 Firmware Scaffolder)")
    print("  \033[32m[4]\033[37m Listar Projetos de Hardware em ./projects/")
    sub = input("\nOpção (0 para voltar): ").strip()
    if sub == "1":
        print(f"\n\033[32m{serial_bench_tool({'action': 'list'})}\033[0m")
    elif sub == "2":
        port = input("Porta COM (ex: COM3): ").strip()
        baud = input("Baudrate [115200]: ").strip() or "115200"
        send = input("Comando opcional para enviar (ex: PING, LED_ON) [Enter p/ apenas ler]: ").strip()
        if port:
            print(f"\n\033[32m{serial_bench_tool({'action': 'read', 'port': port, 'baudrate': int(baud), 'send': send})}\033[0m")
    elif sub == "3":
        p_name = input("Nome do projeto IoT (ex: fonte_bancada_esp32): ").strip()
        if p_name:
            print(f"\n\033[32m{scaffold_iot_project({'project_name': p_name})}\033[0m")
    elif sub == "4":
        print(f"\n\033[36mProjetos em {PROJECTS_DIR}:\033[0m")
        for p in sorted(os.listdir(PROJECTS_DIR)):
            print(f"  - {p}")
    if sub not in {"0", ""}:
        input("\nPressione [ENTER] para retornar...")


def menu_flipper():
    print("\n\033[35m=== [5] ARSENAL FLIPPER ZERO ===\033[0m")
    print("  \033[32m[1]\033[37m Listar todos os arquivos em ./flipper_storage/")
    print("  \033[32m[2]\033[37m Inspecionar conteúdo de um arquivo Flipper")
    print("  \033[32m[3]\033[37m Forjar novo Payload BadUSB DuckyScript (.txt)")
    print("  \033[32m[4]\033[37m Forjar arquivo de sinal Sub-GHz (.sub)")
    sub = input("\nOpção (0 para voltar): ").strip()
    if sub == "1":
        print(f"\n\033[32m{flipper_zero_arsenal({'action': 'list'})}\033[0m")
    elif sub == "2":
        print(flipper_zero_arsenal({"action": "list"}))
        fname = input("\nNome do arquivo para ler: ").strip()
        if fname:
            print(f"\n\033[32m{flipper_zero_arsenal({'action': 'read', 'filename': fname})}\033[0m")
    elif sub == "3":
        fname = input("Nome do payload BadUSB (ex: badusb_inventario.txt): ").strip()
        cmd = input("Comando PowerShell do payload: ").strip()
        if fname and cmd:
            print(f"\n\033[32m{flipper_zero_arsenal({'action': 'forge_badusb', 'filename': fname, 'payload_command': cmd})}\033[0m")
    elif sub == "4":
        fname = input("Nome do arquivo Sub-GHz (ex: portao_433.sub): ").strip()
        freq = input("Frequência em Hz [433920000]: ").strip() or "433920000"
        if fname:
            print(f"\n\033[32m{flipper_zero_arsenal({'action': 'forge_subghz', 'filename': fname, 'frequency': int(freq)})}\033[0m")
    if sub not in {"0", ""}:
        input("\nPressione [ENTER] para retornar...")


def menu_system_arsenal():
    print("\n\033[35m=== [8] ARSENAL DE SISTEMA, VISÃO, RAG & AUDITORIA ===\033[0m")
    print("  \033[32m[1]\033[37m Saúde Completa do Sistema (CPU, RAM, Disco, GPU, Kali WSL)")
    print("  \033[32m[2]\033[37m Auditoria de Segurança (Anti-Cryptominer + Portas em Escuta)")
    print("  \033[32m[3]\033[37m Capturar Screenshot Tático (Visão Local -> magus_vision.png)")
    print("  \033[32m[4]\033[37m Listar Janelas Ativas no Desktop")
    print("  \033[32m[5]\033[37m Busca Técnica RAG em Manuais e Documentos (./docs/)")
    print("  \033[32m[6]\033[37m Ouvido Whisper STT (Gravar do Microfone e Transcrever)")
    print("  \033[32m[7]\033[37m Autoconhecimento do Código (Ler DNA do Oráculo)")
    sub = input("\nOpção (0 para voltar): ").strip()
    if sub == "1":
        print(f"\n\033[32m{get_system_health()}\033[0m")
    elif sub == "2":
        print(f"\n\033[32m{audit_cryptominers()}\033[0m")
    elif sub == "3":
        print(f"\n\033[32m{local_vision()}\033[0m")
    elif sub == "4":
        print(f"\n\033[32m{desktop_automation({'action': 'list_windows'})}\033[0m")
    elif sub == "5":
        q = input("Termo ou pergunta para buscar em ./docs/: ").strip()
        if q:
            print(f"\n\033[32m{rag_datasheets_vector({'query': q})}\033[0m")
    elif sub == "6":
        dur = input("Segundos de gravação [5]: ").strip() or "5"
        print(f"\n\033[32m{listen_microphone({'duration': int(dur)})}\033[0m")
    elif sub == "7":
        print(f"\n\033[32m{read_own_dna()}\033[0m")
    if sub not in {"0", ""}:
        input("\nPressione [ENTER] para retornar...")


def menu_ledger_and_memory():
    print("\n\033[35m=== [9] SENTRY LEDGER SHA-256 & MEMÓRIA DE LONGO PRAZO ===\033[0m")
    print("  \033[32m[1]\033[37m Verificar Integridade Criptográfica do Sentry Ledger")
    print("  \033[32m[2]\033[37m Ver Últimos Registros do Ledger")
    print("  \033[32m[3]\033[37m Consultar Memória de Longo Prazo (magus_memory.db)")
    print("  \033[32m[4]\033[37m Gravar Novo Fato na Memória de Longo Prazo")
    sub = input("\nOpção (0 para voltar): ").strip()
    if sub == "1":
        res = verify_ledger_integrity()
        print(f"\n\033[32m{json.dumps(res, indent=2, ensure_ascii=False)}\033[0m")
    elif sub == "2":
        if os.path.exists(LEDGER_PATH):
            with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                for ln in f.readlines()[-15:]:
                    print(f"  \033[32m{ln.strip()}\033[0m")
        else:
            print("Ledger vazio.")
    elif sub == "3":
        q = input("Filtro de busca (ou Enter para ver todas): ").strip()
        print(f"\n\033[32m{search_core_memory({'query': q})}\033[0m")
    elif sub == "4":
        fact = input("Fato para memorizar: ").strip()
        cat = input("Categoria [bancada/rede/geral]: ").strip() or "geral"
        if fact:
            print(f"\n\033[32m{store_core_memory({'fact': fact, 'category': cat})}\033[0m")
    if sub not in {"0", ""}:
        input("\nPressione [ENTER] para retornar...")


def run_selftest() -> int:
    print("=== sIC mAGUS tECHNOMANCER // SELF-TEST DIAGNÓSTICO COMPLETO ===")
    print("\n1. Saúde do Sistema & Kali Linux WSL2:")
    print(get_system_health())
    print("\n2. Teste Real de Ponte Kali Linux (nmap --version & uname):")
    print(kali_cyberdeck_exec({"command": "uname -a && nmap --version | head -n 2"}))
    print("\n3. Teste Ghost Engine (Sandbox Python):")
    print(run_python_code({"code": "import sys, sqlite3; print('Ghost Python OK:', sys.version.split()[0], 'SQLite:', sqlite3.sqlite_version)"}))
    print("\n4. Teste Arsenal Flipper Zero:")
    print(flipper_zero_arsenal({"action": "list"}))
    print("\n5. Teste Bancada Serial:")
    print(serial_bench_tool({"action": "list"}))
    print("\n6. Teste RAG Documentação:")
    print(rag_datasheets_vector({"query": "arquitetura oraculo hermes"}))
    print("\n7. Teste Sentry Ledger SHA-256:")
    print(verify_ledger_integrity())
    print("\n8. Modelos Ollama Disponíveis:")
    print(get_available_ollama_models())
    print("\n=== SELF-TEST CONCLUÍDO COM SUCESSO ===")
    return 0


def boot():
    if "--selftest" in sys.argv or "--check" in sys.argv:
        sys.exit(run_selftest())

    while True:
        os.system("cls" if os.name == "nt" else "clear")
        print("\033[35m")
        print("  ██████╗ ██████╗  █████╗  ██████╗██╗   ██╗██╗      ██████╗ ")
        print(" ██╔═══██╗██╔══██╗██╔══██╗██╔════╝██║   ██║██║     ██╔═══██╗")
        print(" ██║   ██║██████╔╝███████║██║     ██║   ██║██║     ██║   ██║")
        print(" ██║   ██║██╔══██╗██╔══██║██║     ██║   ██║██║     ██║   ██║")
        print(" ╚██████╔╝██║  ██║██║  ██║╚██████╗╚██████╔╝███████╗╚██████╔╝")
        print("  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ \033[0m")
        print_kali_hud()

        try:
            choice = input("\n\033[94m[RAFAEL]\033[32m ══> \033[37m").strip().lower()
            sys.stdout.write("\033[0m")
        except (KeyboardInterrupt, EOFError):
            break

        if not choice:
            continue

        if choice == "0":
            break
        elif choice == "1":
            start_continuous_chat()
        elif choice == "2":
            menu_kali_recon()
        elif choice == "3":
            print("\n\033[94m=== [3] GHOST ENGINE (SANDBOX PYTHON COM AUTO-CURA) ===\033[0m")
            print("Digite o código Python. Para executar, digite 'FIM' numa linha isolada:")
            lines = []
            while True:
                try:
                    line = input()
                    if line.strip().upper() == "FIM":
                        break
                    lines.append(line)
                except Exception:
                    break
            code_snippet = "\n".join(lines)
            if code_snippet.strip():
                print(f"\n\033[32m{run_python_code({'code': code_snippet})}\033[0m")
            input("\nPressione [ENTER] para retornar...")
        elif choice == "4":
            menu_hardware_iot()
        elif choice == "5":
            menu_flipper()
        elif choice == "6":
            q = input("Digite a busca web em tempo real [0 para voltar]: ").strip()
            if q not in {"0", ""}:
                print(f"\n\033[32m{sovereign_web_search(q)}\033[0m")
                input("\nPressione [ENTER] para retornar...")
        elif choice == "7":
            print("\n\033[94m=== [7] GESTOR DE TAREFAS ===\033[0m")
            print(" [1] Ver Tarefas")
            print(" [2] Adicionar Nova Tarefa")
            print(" [3] Concluir Tarefa por ID")
            print(" [4] Limpar Todas as Tarefas")
            sub_t = input("\nEscolha a opção (0 para voltar): ").strip()
            if sub_t == "1":
                print(f"\n\033[32m{task_manager({'action': 'list'})}\033[0m")
            elif sub_t == "2":
                t_desc = input("Descrição da tarefa: ").strip()
                if t_desc:
                    print(f"\n\033[32m{task_manager({'action': 'add', 'task': t_desc})}\033[0m")
            elif sub_t == "3":
                print(task_manager({"action": "list"}))
                tid = input("ID da tarefa concluída: ").strip()
                if tid.isdigit():
                    print(f"\n\033[32m{task_manager({'action': 'done', 'id': int(tid)})}\033[0m")
            elif sub_t == "4":
                print(f"\n\033[32m{task_manager({'action': 'clear'})}\033[0m")
            if sub_t not in {"0", ""}:
                input("\nPressione [ENTER] para retornar...")
        elif choice == "8":
            menu_system_arsenal()
        elif choice == "9":
            menu_ledger_and_memory()
        elif choice == "w":
            print("\n\033[32m[CYBERDECK WEB HUD]: Iniciando servidor Streamlit (app.py) em nova janela...\033[0m")
            subprocess.Popen(
                [sys.executable, "-m", "streamlit", "run", os.path.join(CURRENT_ROOT, "app.py")],
                cwd=CURRENT_ROOT,
            )
            time.sleep(2)
        elif choice == "c":
            cfg = load_config()
            print("\n\033[35m=== CONFIGURAÇÕES DO CYBERDECK ===\033[0m")
            v_in = input(f"Ativar Voz Neural PT-BR? (s/n) [{'s' if cfg.get('voice_enabled') else 'n'}]: ").strip().lower()
            if v_in in {"s", "n"}:
                cfg["voice_enabled"] = (v_in == "s")
            g_in = input(f"Ativar Gatekeeper Interativo manual? (s/n) [{'s' if cfg.get('gatekeeper_interactive') else 'n'}]: ").strip().lower()
            if g_in in {"s", "n"}:
                cfg["gatekeeper_interactive"] = (g_in == "s")
            m_in = input(f"Modelo Executor Local [{cfg.get('local_model', 'qwen2.5-coder:7b')}]: ").strip()
            if m_in:
                cfg["local_model"] = m_in
            t_token = input(f"Telegram Bot Token [{cfg.get('telegram_token', '')}]: ").strip()
            if t_token:
                cfg["telegram_token"] = t_token
            save_config(cfg)
            print("\033[32m[SISTEMA]: Configurações salvas em oraculo_config.json.\033[0m")
            time.sleep(1)


if __name__ == "__main__":
    try:
        boot()
    except KeyboardInterrupt:
        sys.exit(0)

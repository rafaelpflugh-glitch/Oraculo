# -*- coding: utf-8 -*-
import datetime
import json
import os
import platform
import sqlite3
import pandas as pd
import streamlit as st

from core.cyberdeck_arsenal import (
    CURRENT_ROOT,
    KALI_DISTRO,
    LEDGER_PATH,
    MEMORY_DB_PATH,
    TELEMETRY_DB_PATH,
    audit_cryptominers,
    bluetooth_device_scan,
    check_kali_status,
    desktop_automation,
    disk_cache_clean,
    disk_cache_scan,
    disk_drives_status,
    disk_duplicates_scan,
    extract_binary_strings_tool,
    firmware_binwalk_scan_tool,
    flipper_zero_arsenal,
    get_dynamic_system_directive,
    get_system_health,
    git_quick_tool_wrapper,
    inspect_binary_static_tool,
    kali_cyberdeck_exec,
    local_vision,
    network_recon,
    organize_folder_tool,
    query_magus_swarm,
    rag_datasheets_vector,
    run_python_code,
    run_software_factory_tool,
    scaffold_iot_project,
    search_core_memory,
    serial_bench_tool,
    sovereign_web_search,
    store_core_memory,
    task_manager,
    verify_ledger_integrity,
    wifi_recon_scan,
)

st.set_page_config(
    page_title="sIC mAGUS // Cyberdeck HUD v26.0",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    [data-testid="stHeader"] { background-color: transparent !important; }
    [data-testid="stDecoration"] { display: none !important; }
    .stApp {
        background-color: #050508;
        color: #00ffcc;
        font-family: 'Fira Code', 'Segoe UI', monospace;
    }
    .hud-title {
        color: #b026ff;
        font-size: 1.55rem;
        font-weight: 700;
        text-shadow: 0 0 10px rgba(176, 38, 255, 0.5);
        letter-spacing: 1px;
        margin-bottom: 0px;
    }
    .hud-subtitle {
        color: #00ffcc;
        font-size: 0.78rem;
        text-shadow: 0 0 4px rgba(0, 255, 204, 0.3);
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 10px;
    }
    .cyber-card {
        background-color: #0a0612;
        border: 1px solid #23143c;
        border-left: 3px solid #b026ff;
        padding: 14px 16px;
        border-radius: 6px;
        margin-bottom: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
    }
    .stButton>button {
        background-color: #0f051d;
        color: #00ffcc;
        border: 1px solid #b026ff66;
        font-family: 'Fira Code', monospace;
        font-weight: 600;
        font-size: 0.8rem;
        padding: 6px 12px;
        border-radius: 4px;
        width: 100%;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #b026ff;
        color: #050508;
        box-shadow: 0 0 10px rgba(176, 38, 255, 0.7);
        border-color: #b026ff;
    }
    [data-testid="stSidebar"] {
        background-color: #07040d;
        border-right: 1px solid #1a0b2e;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

MAGUS_DATABASE = {
    "🧹 0. SysAdmin & Faxineiro ($0)": [
        {
            "id": "drives_all",
            "nome": "Espaço em Todos os Discos (C:/D:/F:)",
            "comando": "disk_drives_status() [Custo $0]",
            "descricao": "Mostra espaço livre, usado e alertas de todas as unidades de disco na hora.",
            "tipo": "simples",
            "fn": lambda: disk_drives_status(),
        },
        {
            "id": "cache_scan",
            "nome": "Escanear Caches Seguros (TEMP, AMD, Stremio...)",
            "comando": "disk_cache_scan() [Custo $0]",
            "descricao": "Mede o tamanho exato dos 8 caches seguros (IDs 1 a 8) sem apagar nada.",
            "tipo": "simples",
            "fn": lambda: disk_cache_scan(),
        },
        {
            "id": "cache_clean",
            "nome": "Limpar Caches Aprovados (por IDs)",
            "comando": "disk_cache_clean(ids=[...])",
            "descricao": "Apaga SOMENTE os IDs numéricos informados (ex: 1,2,3,5) após você conferir o scan.",
            "tipo": "input_alvo",
            "default": "1,2,3",
            "fn": lambda val: disk_cache_clean({"ids": val}),
        },
        {
            "id": "dup_folders",
            "nome": "Detectar Jogos/Pastas Duplicadas & OLLAMA_MODELS",
            "comando": "disk_duplicates_scan() [Custo $0]",
            "descricao": "Procura pastas grandes duplicadas entre C:, D: e F: e audita onde ficam os modelos Ollama.",
            "tipo": "simples",
            "fn": lambda: disk_duplicates_scan(),
        },
        {
            "id": "org_preview",
            "nome": "Organizador de Pasta (Modo Preview Seguro)",
            "comando": "organize_folder(path, apply=False)",
            "descricao": "Simula a organização por categoria (Imagens, Videos, Docs, Instaladores) sem mover nada.",
            "tipo": "input_alvo",
            "default": os.path.join(os.path.expanduser("~"), "Downloads"),
            "fn": lambda val: organize_folder_tool({"folder_path": val, "apply": False}),
        },
        {
            "id": "git_status",
            "nome": "Git Status & Log Rápido (C:\\ORACULO)",
            "comando": "git_quick_tool(action='status')",
            "descricao": "Inspeciona alterações e últimos commits do repositório local sem usar LLM.",
            "tipo": "simples",
            "fn": lambda: git_quick_tool_wrapper({"action": "status"}) + "\n\n" + git_quick_tool_wrapper({"action": "log"}),
        },
    ],
    "🌐 1. Kali Linux & Perímetro": [
        {
            "id": "nmap_service",
            "nome": "Nmap Service Scan (Kali WSL)",
            "comando": "wsl -d kali-linux -u root -- nmap -sV -T4 <alvo>",
            "descricao": "Varredura de portas e detecção de versões/serviços via Kali Linux WSL2.",
            "tipo": "input_alvo",
            "default": "127.0.0.1",
            "fn": lambda val: network_recon({"target": val, "mode": "service_scan"}),
        },
        {
            "id": "nmap_stealth",
            "nome": "Nmap Stealth & OS Scan (Kali Root)",
            "comando": "wsl -d kali-linux -u root -- nmap -sS -sV -O <alvo>",
            "descricao": "SYN Stealth scan com identificação de sistema operacional via raw sockets no Kali.",
            "tipo": "input_alvo",
            "default": "127.0.0.1",
            "fn": lambda val: network_recon({"target": val, "mode": "stealth_scan"}),
        },
        {
            "id": "web_recon",
            "nome": "WhatWeb & HTTP Headers (Kali WSL)",
            "comando": "wsl -d kali-linux -- whatweb -a 3 <alvo>",
            "descricao": "Fingerprinting de tecnologias web e inspeção de cabeçalhos HTTP.",
            "tipo": "input_alvo",
            "default": "http://example.com",
            "fn": lambda val: network_recon({"target": val, "mode": "web_recon"}),
        },
        {
            "id": "dns_whois",
            "nome": "DNS & WHOIS Recon (Kali WSL)",
            "comando": "wsl -d kali-linux -- dig + whois <alvo>",
            "descricao": "Mapeamento de registros DNS (dig) e consulta de registro WHOIS.",
            "tipo": "input_alvo",
            "default": "google.com",
            "fn": lambda val: network_recon({"target": val, "mode": "dns_whois"}),
        },
        {
            "id": "lan_discovery",
            "nome": "Descoberta de Hosts LAN & ARP",
            "comando": "Get-NetNeighbor + ip -br addr (Kali)",
            "descricao": "Mapeia vizinhos ARP na rede local e interfaces do Cyberdeck.",
            "tipo": "simples",
            "fn": lambda: network_recon({"target": "localhost", "mode": "lan_discovery"}),
        },
        {
            "id": "wifi_recon",
            "nome": "Varredura Espectro Wi-Fi (BSSID)",
            "comando": "netsh wlan show networks mode=bssid",
            "descricao": "Lista redes sem fio próximas, BSSIDs, canais e intensidade de sinal.",
            "tipo": "simples",
            "fn": lambda: wifi_recon_scan(),
        },
        {
            "id": "kali_custom",
            "nome": "Comando Direto Kali Linux (Root Shell)",
            "comando": "wsl -d kali-linux -u root -- <comando>",
            "descricao": "Executa qualquer comando ou ferramenta instalada no Kali Linux.",
            "tipo": "input_alvo",
            "default": "uname -a && nmap --version",
            "fn": lambda val: kali_cyberdeck_exec({"command": val}),
        },
    ],
    "🐍 2. Ghost Engine & Automação": [
        {
            "id": "python_exec",
            "nome": "Executar Script Python (Ghost Sandbox)",
            "comando": "python ghost_sandbox_exec.py",
            "descricao": "Executa código Python com validação AST e Auto-Cura integrada.",
            "tipo": "input_alvo",
            "default": "import platform, psutil; print('Host:', platform.node(), 'CPU%:', psutil.cpu_percent())",
            "fn": lambda val: run_python_code({"code": val}),
        },
        {
            "id": "sys_health",
            "nome": "Saúde Completa do Sistema & GPU",
            "comando": "get_system_health()",
            "descricao": "Coleta CPU, RAM, Disco, GPU e status do Kali WSL e grava no SQLite.",
            "tipo": "simples",
            "fn": lambda: get_system_health(),
        },
        {
            "id": "sec_audit",
            "nome": "Auditoria Anti-Cryptominer & Portas",
            "comando": "audit_cryptominers()",
            "descricao": "Inspeciona processos em Temp/AppData, consumo de RAM e portas LISTEN.",
            "tipo": "simples",
            "fn": lambda: audit_cryptominers(),
        },
        {
            "id": "vision_shot",
            "nome": "Capturar Screenshot Tático (MSS)",
            "comando": "local_vision() -> magus_vision.png",
            "descricao": "Captura imagem em alta velocidade do monitor principal.",
            "tipo": "simples",
            "fn": lambda: local_vision(),
        },
        {
            "id": "list_win",
            "nome": "Listar Janelas Ativas no Desktop",
            "comando": "desktop_automation(action='list_windows')",
            "descricao": "Enumera todas as janelas abertas na sessão atual do Windows.",
            "tipo": "simples",
            "fn": lambda: desktop_automation({"action": "list_windows"}),
        },
    ],
    "⚡ 3. Hardware, ESP32 & Flipper": [
        {
            "id": "serial_list",
            "nome": "Detectar Portas Seriais (COM / UART)",
            "comando": "serial.tools.list_ports",
            "descricao": "Lista interfaces USB-Serial, ESP32 e equipamentos de bancada.",
            "tipo": "simples",
            "fn": lambda: serial_bench_tool({"action": "list"}),
        },
        {
            "id": "iot_scaffold",
            "nome": "Gerar Projeto ESP32 (PlatformIO)",
            "comando": "scaffold_iot_project(<nome>)",
            "descricao": "Cria estrutura completa com platformio.ini e firmware de telemetria C++.",
            "tipo": "input_alvo",
            "default": "esp32_fonte_bancada",
            "fn": lambda val: scaffold_iot_project({"project_name": val}),
        },
        {
            "id": "flipper_list",
            "nome": "Listar Arsenal Flipper Zero",
            "comando": "flipper_zero_arsenal(action='list')",
            "descricao": "Exibe payloads BadUSB (.txt), Sub-GHz (.sub) e NFC (.nfc) armazenados.",
            "tipo": "simples",
            "fn": lambda: flipper_zero_arsenal({"action": "list"}),
        },
        {
            "id": "flipper_badusb",
            "nome": "Forjar Payload BadUSB DuckyScript",
            "comando": "flipper_zero_arsenal(action='forge_badusb')",
            "descricao": "Gera um script BadUSB pronto para o Flipper Zero com o comando desejado.",
            "tipo": "input_alvo",
            "default": "Get-NetIPAddress | Out-File $env:TEMP\\ip_audit.txt; notepad $env:TEMP\\ip_audit.txt",
            "fn": lambda val: flipper_zero_arsenal({"action": "forge_badusb", "filename": "badusb_hud_forged.txt", "payload_command": val}),
        },
    ],
    "🔍 4. Busca Soberana & RAG": [
        {
            "id": "web_search",
            "nome": "Busca Web Soberana (DuckDuckGo Live)",
            "comando": "sovereign_web_search(<query>)",
            "descricao": "Pesquisa em tempo real na web sem dependência de chave paga.",
            "tipo": "input_alvo",
            "default": "ultimas vulnerabilidades ciberseguranca",
            "fn": lambda val: sovereign_web_search(val),
        },
        {
            "id": "rag_docs",
            "nome": "Busca Técnica RAG em ./docs/",
            "comando": "rag_datasheets_vector(<query>)",
            "descricao": "Pesquisa nos documentos de arquitetura e manuais PDF locais.",
            "tipo": "input_alvo",
            "default": "arquitetura oraculo hermes",
            "fn": lambda val: rag_datasheets_vector({"query": val}),
        },
    ],
    "🔒 5. Ledger, Memória & Tarefas": [
        {
            "id": "ledger_check",
            "nome": "Auditar Integridade Sentry Ledger",
            "comando": "verify_ledger_integrity()",
            "descricao": "Valida a cadeia criptográfica de hashes SHA-256 em magus_ledger.jsonl.",
            "tipo": "simples",
            "fn": lambda: json.dumps(verify_ledger_integrity(), indent=2, ensure_ascii=False),
        },
        {
            "id": "mem_read",
            "nome": "Consultar Memória de Longo Prazo",
            "comando": "search_core_memory()",
            "descricao": "Lista os fatos gravados no banco SQLite magus_memory.db.",
            "tipo": "simples",
            "fn": lambda: search_core_memory({}),
        },
        {
            "id": "tasks_view",
            "nome": "Ver Quadro de Tarefas",
            "comando": "task_manager(action='list')",
            "descricao": "Lista missões e tarefas pendentes em task_ledger.json.",
            "tipo": "simples",
            "fn": lambda: task_manager({"action": "list"}),
        },
    ],
    "🔬 6. Reverso & Fábrica": [
        {
            "id": "reverso_static",
            "nome": "Análise Estática de Binário (pefile + Entropia)",
            "comando": "inspect_binary_static(<arquivo>)",
            "descricao": "Hashes MD5/SHA256, entropia Shannon, cabeçalhos PE, APIs sensíveis e URLs/IPs.",
            "tipo": "input_alvo",
            "default": r"C:\Windows\System32\notepad.exe",
            "fn": lambda val: inspect_binary_static_tool({"file_path": val}),
        },
        {
            "id": "reverso_binwalk",
            "nome": "Binwalk + File Firmware Scan (Kali WSL)",
            "comando": "wsl -d kali-linux -- binwalk <arquivo>",
            "descricao": "Identifica assinaturas, sistemas de arquivos e partições em firmwares/binários.",
            "tipo": "input_alvo",
            "default": r"C:\Windows\System32\notepad.exe",
            "fn": lambda val: firmware_binwalk_scan_tool({"file_path": val}),
        },
        {
            "id": "software_factory",
            "nome": "Fábrica de Software Autônoma (/fabrica)",
            "comando": "run_software_factory(<ideia>)",
            "descricao": "Cria um projeto Python completo em projects/ com testes unitários e Auto-Cura.",
            "tipo": "input_alvo",
            "default": "Calculadora de resistores para LEDs com lei de Ohm e CLI",
            "fn": lambda val: run_software_factory_tool({"idea": val}),
        },
    ],
}

if "serial_logs" not in st.session_state:
    st.session_state.serial_logs = "[SYSTEM] sIC mAGUS tECHNOMANCER // Cyberdeck HUD v26.0 inicializado.\n"
if "terminal_view" not in st.session_state:
    st.session_state.terminal_view = st.session_state.serial_logs
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": get_dynamic_system_directive()},
        {
            "role": "assistant",
            "content": "Console Neural sIC mAGUS tECHNOMANCER ativo. Ponte Kali Linux WSL2, Ghost Engine e 21 ferramentas táticas prontas. Qual a diretiva, Mestre?",
        },
    ]


def registrar_log(nome: str, resultado: str):
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    st.session_state.serial_logs += f"\n[{timestamp}] >> EXEC [{nome}]:\n{resultado}\n"
    st.session_state.terminal_view = st.session_state.serial_logs
    st.rerun()


st.sidebar.markdown("<h3 style='color: #b026ff; font-size: 0.9rem; font-family: Fira Code; margin-bottom: 6px;'>⚡ SUBSISTEMAS</h3>", unsafe_allow_html=True)
search_query = st.sidebar.text_input("Buscar ferramenta...", placeholder="Ex: nmap, kali, esp32, flipper...", label_visibility="collapsed")
funcao = st.sidebar.radio("Módulos:", list(MAGUS_DATABASE.keys()), label_visibility="collapsed")

st.sidebar.markdown("---")
st.sidebar.markdown("<h4 style='color: #00ffcc; font-size: 0.75rem; font-family: Fira Code;'>📊 STATUS DO NÚCLEO</h4>", unsafe_allow_html=True)
led_info = verify_ledger_integrity()
st.sidebar.markdown(f"<small style='color: #00ffcc;'>🔒 Ledger: {led_info.get('blocks', 0)} blocos SHA-256</small>", unsafe_allow_html=True)
st.sidebar.markdown(f"<small style='color: #ccafe8;'>🐉 WSL Distro: {KALI_DISTRO} (root)</small>", unsafe_allow_html=True)

st.markdown('<div class="hud-title">sIC mAGUS tECHNOMANCER // KALI CYBERDECK</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="hud-subtitle">HOST: {platform.system()} {platform.release()} // KALI WSL2 BRIDGE // OMNI HUD v26.0</div>',
    unsafe_allow_html=True,
)
st.markdown("<div style='border-bottom: 1px solid #23143c; margin-bottom: 15px;'></div>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs([
    "⚡ Arsenal & Monitor Operacional",
    "💬 Console Neural (Enxame + 21 Tools)",
    "📊 Telemetria SQLite & Sentry Ledger",
])

with tab1:
    col_arsenal, col_terminal = st.columns([1, 1.3], gap="large")
    ALTURA_VIEWPORT = 520

    with col_terminal:
        c1, c2, c3 = st.columns([1, 1, 1.2])
        with c1:
            if st.button("🗑️ Limpar Log", key="b_clear"):
                st.session_state.serial_logs = "[SYSTEM] Buffer reiniciado.\n"
                st.session_state.terminal_view = st.session_state.serial_logs
                st.rerun()
        with c2:
            st.download_button(
                label="💾 Baixar Log",
                data=st.session_state.serial_logs,
                file_name=f"magus_audit_{datetime.datetime.now().strftime('%H%M%S')}.log",
                mime="text/plain",
                use_container_width=True,
            )
        with c3:
            st.markdown("<div style='text-align: right; color: #00ffccaa; font-size: 0.75rem; padding-top: 6px;'>[STREAM AO VIVO]</div>", unsafe_allow_html=True)

        st.text_area("Monitor Log", key="terminal_view", height=ALTURA_VIEWPORT, label_visibility="collapsed")

    with col_arsenal:
        with st.container(height=ALTURA_VIEWPORT):
            tools_to_render = []
            if search_query.strip():
                q = search_query.strip().lower()
                for _, tools in MAGUS_DATABASE.items():
                    for t in tools:
                        if q in t["nome"].lower() or q in t["comando"].lower() or q in t["descricao"].lower():
                            tools_to_render.append(t)
            else:
                tools_to_render = MAGUS_DATABASE.get(funcao, [])

            for tool in tools_to_render:
                st.markdown(
                    f"""
                    <div class="cyber-card">
                        <div style="color: #00ffcc; font-size: 0.95rem; font-weight: 600; margin-bottom: 4px;">{tool['nome']}</div>
                        <div style="color: #a0a0b0; font-size: 0.8rem; margin-bottom: 8px;">{tool['descricao']}</div>
                        <code style="background-color: #050508; color: #00ffcc; padding: 2px 6px; font-size: 0.75rem; border-radius: 3px; border: 1px solid #23143c;">{tool['comando']}</code>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if tool.get("tipo") == "input_alvo":
                    ip_val = st.text_input(
                        f"Parâmetro para {tool['nome']}:",
                        tool.get("default", "127.0.0.1"),
                        key=f"in_{tool['id']}",
                    )
                    if st.button(f"Executar {tool['nome']}", key=f"b_{tool['id']}"):
                        res_out = tool["fn"](ip_val)
                        registrar_log(tool["nome"], res_out)
                else:
                    if st.button(f"Executar {tool['nome']}", key=f"b_{tool['id']}"):
                        res_out = tool["fn"]()
                        registrar_log(tool["nome"], res_out)

                st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)

with tab2:
    st.markdown(
        "<div style='color: #a0a0b0; font-size: 0.85rem; margin-bottom: 10px;'>Ecossistema v28.0 — 6 Agentes Especialistas (<code>@sysadmin</code>, <code>@cyber</code>, <code>@coder</code>, <code>@reverso</code>, <code>@pesquisador</code>, <code>@nuvem</code>) + 31 Ferramentas Reais + Qwen3 8B (Turbo/Deep).</div>",
        unsafe_allow_html=True,
    )

    chat_container = st.container(height=440)
    with chat_container:
        for msg in st.session_state.messages:
            if msg["role"] != "system":
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

    if prompt := st.chat_input("Digite sua diretiva para o Oráculo Magus (ex: 'faça um scan nmap em localhost' ou 'verifique a saúde do sistema')..."):
        st.session_state.messages[0] = {"role": "system", "content": get_dynamic_system_directive()}
        st.session_state.messages.append({"role": "user", "content": prompt})
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                box = st.empty()
                box.markdown("`[Enxame Magus processando sinapses e ferramentas...]`")
                swarm_res = query_magus_swarm(st.session_state.messages, prompt, verbose=False)
                agent_lbl = swarm_res.get("agent", "MAGUS")
                model_lbl = swarm_res.get("model", "")
                t_outs = swarm_res.get("tool_outputs", [])
                answer = swarm_res.get("content", "")

                full_md = f"**[{agent_lbl} // `{model_lbl}`]**\n\n{answer}"
                if t_outs:
                    with st.expander(f"🔧 Ferramentas Acionadas ({len(t_outs)})", expanded=False):
                        for t_name, t_out in t_outs:
                            st.code(f"[{t_name}]\n{t_out}", language="bash")
                box.markdown(full_md)
                st.session_state.messages.append({"role": "assistant", "content": full_md})

with tab3:
    c_m1, c_m2, c_m3 = st.columns(3)
    c_m1.metric("Sentry Ledger", f"{led_info.get('blocks', 0)} blocos", "SHA-256 Íntegro" if led_info.get("valid") else "Verificar")
    c_m2.metric("Kali WSL Bridge", KALI_DISTRO, "Root Access Ready")
    c_m3.metric("Raiz Operacional", "ONLINE", CURRENT_ROOT)

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("📡 Telemetria SQLite (`magus_telemetry.db`)")
        if st.button("🔄 Coletar Amostra de Saúde Agora"):
            get_system_health()
            st.rerun()
        if os.path.exists(TELEMETRY_DB_PATH):
            try:
                conn = sqlite3.connect(TELEMETRY_DB_PATH)
                cur = conn.cursor()
                cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
                tables = [t[0] for t in cur.fetchall()]
                if tables:
                    sel_tab = st.selectbox("Tabela:", tables)
                    df_t = pd.read_sql_query(f"SELECT * FROM {sel_tab} ORDER BY id DESC LIMIT 50", conn)
                    st.dataframe(df_t, use_container_width=True)
                    if "valor" in df_t.columns and len(df_t) > 1:
                        st.line_chart(df_t["valor"])
                conn.close()
            except Exception as e:
                st.error(f"Erro ao ler telemetria: {e}")

    with col_t2:
        st.subheader("🔒 Últimos Blocos do Sentry Ledger")
        if os.path.exists(LEDGER_PATH):
            rows = []
            with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                for ln in f.readlines()[-30:]:
                    try:
                        rows.append(json.loads(ln.strip()))
                    except Exception:
                        pass
            if rows:
                st.dataframe(pd.DataFrame(rows[::-1]), use_container_width=True)
        vp = os.path.join(CURRENT_ROOT, "magus_vision.png")
        if os.path.exists(vp):
            st.subheader("👁️ Última Captura de Visão Tática")
            st.image(vp, use_container_width=True)

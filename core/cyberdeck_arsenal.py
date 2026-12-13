# -*- coding: utf-8 -*-
"""
ORÁCULO // sIC mAGUS tECHNOMANCER — CYBERDECK ARSENAL CORE
Núcleo unificado de Hacking (Kali Linux WSL), Automação, Hardware (ESP32/Serial/Flipper),
Ghost Engine (Python Sandbox com Auto-Cura), Visão, Voz, Memória SQLite, RAG e Enxame Multi-Agente.
"""

import ast
import datetime
import getpass
import hashlib
import importlib.util
import inspect
import json
import os
import platform
import re
import socket
import sqlite3
import subprocess
import sys
import threading
import time
from urllib.parse import quote_plus

import requests

# =====================================================================
# DIRETÓRIOS E CONSTANTES GLOBAIS
# =====================================================================

CURRENT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKILLS_DIR = os.path.join(CURRENT_ROOT, "skills")
DOCS_DIR = os.path.join(CURRENT_ROOT, "docs")
PROJECTS_DIR = os.path.join(CURRENT_ROOT, "projects")
FLIPPER_DIR = os.path.join(CURRENT_ROOT, "flipper_storage")
SESSIONS_DIR = os.path.join(CURRENT_ROOT, "sessions")
CONFIG_PATH = os.path.join(CURRENT_ROOT, "oraculo_config.json")
LEDGER_PATH = os.path.join(CURRENT_ROOT, "magus_ledger.jsonl")
TASKS_PATH = os.path.join(CURRENT_ROOT, "task_ledger.json")
MEMORY_DB_PATH = os.path.join(CURRENT_ROOT, "magus_memory.db")
TELEMETRY_DB_PATH = os.path.join(CURRENT_ROOT, "magus_telemetry.db")

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_CHAT_URL = f"{OLLAMA_BASE_URL}/api/chat"
OLLAMA_TAGS_URL = f"{OLLAMA_BASE_URL}/api/tags"

DEFAULT_EXECUTOR_MODEL = "qwen3.5:9b"
DEFAULT_AUDITOR_MODEL = "qwen3.5:9b"
DEFAULT_ORACLE_MODEL = "qwen3.5:9b"
DEFAULT_FAST_MODEL = "qwen2.5-coder:7b"

KALI_DISTRO = "kali-linux"

LINUX_ARSENAL_TOOLS = {
    "nmap", "masscan", "whatweb", "gobuster", "sqlmap", "nikto", "ffuf",
    "hydra", "john", "aircrack-ng", "arp-scan", "traceroute", "tracepath",
    "whois", "dig", "nslookup", "host", "tcpdump", "nc", "netcat", "ncat",
    "ss", "ip", "ifconfig", "arp", "uname", "lsblk", "lsof", "iptables",
    "msfconsole", "msfvenom", "searchsploit", "enum4linux", "smbclient",
    "wfuzz", "dirb", " Fierce", "dnsrecon", "theharvester"
}

for _d in [SKILLS_DIR, DOCS_DIR, PROJECTS_DIR, FLIPPER_DIR, SESSIONS_DIR]:
    os.makedirs(_d, exist_ok=True)


# =====================================================================
# INICIALIZAÇÃO DE BANCOS SQLITE & FLIPPER STORAGE
# =====================================================================

def init_databases():
    # 1. Banco de Memória de Longo Prazo
    conn_mem = sqlite3.connect(MEMORY_DB_PATH)
    c_mem = conn_mem.cursor()
    c_mem.execute(
        "CREATE TABLE IF NOT EXISTS memory ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "fact TEXT NOT NULL, "
        "category TEXT DEFAULT 'geral', "
        "timestamp TEXT NOT NULL)"
    )
    # Garante coluna category caso tabela antiga já exista
    try:
        c_mem.execute("ALTER TABLE memory ADD COLUMN category TEXT DEFAULT 'geral'")
    except Exception:
        pass
    conn_mem.commit()
    conn_mem.close()

    # 2. Banco de Telemetria de Bancada, Sistema e Recon
    conn_tel = sqlite3.connect(TELEMETRY_DB_PATH)
    c_tel = conn_tel.cursor()
    c_tel.execute(
        "CREATE TABLE IF NOT EXISTS system_metrics ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, "
        "cpu_percent REAL, "
        "ram_used_gb REAL, "
        "ram_free_gb REAL, "
        "ram_percent REAL, "
        "disk_free_gb REAL, "
        "valor REAL)"
    )
    c_tel.execute(
        "CREATE TABLE IF NOT EXISTS recon_logs ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, "
        "target TEXT, "
        "tool TEXT, "
        "summary TEXT, "
        "valor REAL DEFAULT 1.0)"
    )
    c_tel.execute(
        "CREATE TABLE IF NOT EXISTS bench_sensors ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, "
        "device TEXT, "
        "sensor TEXT, "
        "unit TEXT, "
        "valor REAL)"
    )
    conn_tel.commit()
    conn_tel.close()


def seed_default_flipper_files():
    """Garante payloads reais e funcionais na pasta flipper_storage."""
    recon_badusb = os.path.join(FLIPPER_DIR, "badusb_win_cyberdeck_recon.txt")
    if not os.path.exists(recon_badusb):
        with open(recon_badusb, "w", encoding="utf-8") as f:
            f.write(
                "REM sIC mAGUS tECHNOMANCER - Flipper Zero BadUSB Recon Payload\n"
                "REM Coleta inventario de rede, Wi-Fi e sistema no host autorizado\n"
                "ID 1234:5678 Flipper_Magus_HID\n"
                "DELAY 1000\n"
                "GUI r\n"
                "DELAY 500\n"
                "STRING powershell -NoP -W Hidden -C \"ipconfig /all > $env:TEMP\\magus_recon.txt; netsh wlan show profiles >> $env:TEMP\\magus_recon.txt; Get-NetTCPConnection -State Listen >> $env:TEMP\\magus_recon.txt; notepad $env:TEMP\\magus_recon.txt\"\n"
                "ENTER\n"
            )

    wifi_badusb = os.path.join(FLIPPER_DIR, "badusb_wifi_key_audit.txt")
    if not os.path.exists(wifi_badusb):
        with open(wifi_badusb, "w", encoding="utf-8") as f:
            f.write(
                "REM sIC mAGUS tECHNOMANCER - Auditoria de Credenciais Wi-Fi Salvas\n"
                "DELAY 1000\n"
                "GUI r\n"
                "DELAY 500\n"
                "STRING powershell -NoP -C \"(netsh wlan show profiles) | Select-String '\\:(.+)$' | %{$name=$_.Matches.Groups[1].Value.Trim(); $_} | %{(netsh wlan show profile name=$name key=clear)} | Select-String 'Conte|Key Content'\"\n"
                "ENTER\n"
            )

    subghz_sample = os.path.join(FLIPPER_DIR, "gate_433_92mhz_test.sub")
    if not os.path.exists(subghz_sample):
        with open(subghz_sample, "w", encoding="utf-8") as f:
            f.write(
                "Filetype: Flipper SubGhz Key File\n"
                "Version: 1\n"
                "Frequency: 433920000\n"
                "Preset: FuriHalSubGhzPresetOok650Async\n"
                "Protocol: Princeton\n"
                "Bit: 24\n"
                "Key: 00 00 00 00 00 55 53 33\n"
                "TE: 400\n"
            )

    nfc_sample = os.path.join(FLIPPER_DIR, "bench_tag_mifare.nfc")
    if not os.path.exists(nfc_sample):
        with open(nfc_sample, "w", encoding="utf-8") as f:
            f.write(
                "Filetype: Flipper NFC device\n"
                "Version: 4\n"
                "Device type: NTAG215\n"
                "UID: 04 A1 B2 C3 D4 E5 F6\n"
                "ATQA: 00 44\n"
                "SAK: 00\n"
            )


init_databases()
seed_default_flipper_files()


# =====================================================================
# CONFIGURAÇÃO & SENTRY LEDGER (BLOCKCHAIN SHA-256)
# =====================================================================

def load_config():
    default_cfg = {
        "operator": "RAFAEL",
        "active_workspace": CURRENT_ROOT,
        "brain_mode": "local",  # "local" | "gemini" | "cloud"
        "telegram_token": "",
        "telegram_chat_id": "",
        "gemini_api_key": "",
        "gemini_model": "gemini-3.8-flash",
        "voice_enabled": False,
        "cloud_enabled": True,
        "gatekeeper_interactive": False,
        "kali_distro": KALI_DISTRO,
        "llm_backend": "auto",  # "auto" | "ollama" | "llama_server"
        "thinking_mode": "auto",  # "auto" | "turbo" | "deep"
        "llama_server_url": "http://localhost:8080",
        "cloud_preset": "freellmapi",  # "freellmapi" | "nvidia" | "openrouter" | "strata" | "kaggle" | "colab"
        "cloud_url": "http://127.0.0.1:31415/v1",
        "cloud_api_key": "",
        "cloud_model": "auto",
        "local_model": DEFAULT_EXECUTOR_MODEL,
        "coder_model": DEFAULT_FAST_MODEL,
        "auditor_model": DEFAULT_AUDITOR_MODEL,
        "oracle_model": DEFAULT_ORACLE_MODEL,
    }
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            for k, v in default_cfg.items():
                if k not in cfg:
                    cfg[k] = v
            return cfg
        except Exception:
            pass
    return default_cfg


def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def append_ledger(action: str, status: str, details: str = ""):
    prev_hash = "0" * 64
    if os.path.exists(LEDGER_PATH):
        try:
            with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                lines = [ln.strip() for ln in f if ln.strip()]
                if lines:
                    prev_hash = json.loads(lines[-1]).get("hash", prev_hash)
        except Exception:
            pass

    payload = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "action": str(action)[:500],
        "status": str(status),
        "details": str(details)[:500],
        "prev_hash": prev_hash,
    }
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    payload["hash"] = hashlib.sha256(canonical).hexdigest()

    try:
        with open(LEDGER_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception:
        pass
    return payload


def verify_ledger_integrity():
    if not os.path.exists(LEDGER_PATH):
        return {"valid": True, "blocks": 0, "message": "Ledger limpo (0 blocos)."}

    blocks = 0
    prev_hash = "0" * 64
    broken_at = None
    try:
        with open(LEDGER_PATH, "r", encoding="utf-8") as f:
            for idx, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                blocks += 1
                if idx > 1 and rec.get("prev_hash") != prev_hash:
                    broken_at = idx
                prev_hash = rec.get("hash", prev_hash)
    except Exception as e:
        return {"valid": False, "blocks": blocks, "message": f"Erro ao ler ledger: {e}"}

    if broken_at:
        return {
            "valid": False,
            "blocks": blocks,
            "last_hash": prev_hash,
            "message": f"Alerta: divergência de elo no bloco #{broken_at} (Total: {blocks} blocos)."
        }
    return {
        "valid": True,
        "blocks": blocks,
        "last_hash": prev_hash,
        "message": f"Sentry Ledger íntegro ({blocks} blocos SHA-256 verificados)."
    }


def check_command_safety(command: str) -> bool:
    dangerous_patterns = [
        r"rmdir\s+/[sS]\s+/[qQ]\s+[cC]:\\",
        r"format\s+[cC]:",
        r"Remove-Item\s+-[rR]ecurse\s+[cC]:\\(windows|system32|users)",
        r"reg\s+delete\s+hklm",
        r"del\s+/\w*\s+[cC]:\\windows",
        r"rm\s+-rf\s+/\b",
        r"mkfs\.",
        r":\(\)\{\s*:\|:&\s*\};:",
    ]
    for pattern in dangerous_patterns:
        if re.search(pattern, command, re.IGNORECASE):
            append_ledger(command, "CATASTRÓFICO_BLOQUEADO", f"Padrão destrutivo: {pattern}")
            return False
    return True


def security_gate(action_desc: str, interactive: bool = None) -> bool:
    """
    Se gatekeeper_interactive estiver ativo e estivermos em um terminal interativo,
    pede confirmação ao operador. Caso contrário, registra autorização tática automática no Ledger.
    """
    cfg = load_config()
    if interactive is None:
        interactive = bool(cfg.get("gatekeeper_interactive", False)) and sys.stdin.isatty()

    if not interactive:
        append_ledger(action_desc, "AUTORIZADO_AUTO", "Execução tática autorizada pelo protocolo Cyberdeck.")
        return True

    print(f"\n\033[94m[SENTRY // GATEKEEPER]:\033[33m Ação interceptada -> {action_desc}\033[0m")
    try:
        choice = input("\033[94m[CONTROLE DO MESTRE]\033[32m Autorizar execução? (S/n): \033[0m").strip().lower()
        if choice in ["", "s", "sim", "y", "yes"]:
            append_ledger(action_desc, "AUTORIZADO", "Consentimento humano validado.")
            return True
        print("\033[31m[BLOQUEADO]: Operação vetada pelo Operador.\033[0m")
        append_ledger(action_desc, "BLOQUEADO", "Veto humano.")
        return False
    except Exception:
        return False


# =====================================================================
# MEMÓRIA DE LONGO PRAZO & SKILLS DINÂMICAS
# =====================================================================

def store_core_memory(args: dict) -> str:
    fact = str(args.get("fact", "")).strip()
    category = str(args.get("category", "geral")).strip() or "geral"
    if not fact:
        return "[ERRO MEMÓRIA]: Fato vazio."
    conn = sqlite3.connect(MEMORY_DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO memory (fact, category, timestamp) VALUES (?, ?, ?)",
        (fact, category, time.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()
    append_ledger(f"MEMORY_STORE ({category})", "SUCESSO", fact[:200])
    return f"[SQLITE MEMORY]: Fato gravado na memória de longo prazo ({category}): '{fact}'"


def search_core_memory(args: dict = None) -> str:
    args = args or {}
    query = str(args.get("query", "")).strip()
    limit = int(args.get("limit", 15))
    try:
        conn = sqlite3.connect(MEMORY_DB_PATH)
        c = conn.cursor()
        if query:
            c.execute(
                "SELECT id, fact, category, timestamp FROM memory WHERE fact LIKE ? OR category LIKE ? ORDER BY id DESC LIMIT ?",
                (f"%{query}%", f"%{query}%", limit),
            )
        else:
            c.execute("SELECT id, fact, category, timestamp FROM memory ORDER BY id DESC LIMIT ?", (limit,))
        rows = c.fetchall()
        conn.close()
        if not rows:
            return "[MEMÓRIA]: Nenhum registro encontrado."
        lines = [f"- [#{r[0]} | {r[2]} | {r[3]}] {r[1]}" for r in rows]
        return "[MEMÓRIA DE LONGO PRAZO DO MAGUS]:\n" + "\n".join(lines)
    except Exception as e:
        return f"[ERRO MEMÓRIA]: {e}"


def get_memories_context(limit: int = 15) -> str:
    try:
        conn = sqlite3.connect(MEMORY_DB_PATH)
        c = conn.cursor()
        c.execute("SELECT fact FROM memory ORDER BY id DESC LIMIT ?", (limit,))
        rows = c.fetchall()
        conn.close()
        if rows:
            return "\n\n[MEMÓRIA DE LONGO PRAZO DO MAGUS]:\n" + "\n".join([f"- {r[0]}" for r in rows])
    except Exception:
        pass
    return ""


def load_dynamic_skills_text() -> str:
    """Retorna apenas um índice compacto das skills .py forjadas (evita inflar o prompt do modelo local)."""
    if not os.path.exists(SKILLS_DIR):
        return ""
    ignored = {"base_contract.py", "registry.py", "router.py", "loader.py"}
    entries = []
    for filename in sorted(os.listdir(SKILLS_DIR)):
        filepath = os.path.join(SKILLS_DIR, filename)
        if os.path.isfile(filepath) and filename.endswith(".py") and not filename.startswith("_") and filename.lower() not in ignored:
            entries.append(f"- `{filename[:-3]}` (`skills/{filename}`)")
    return "\n".join(entries[:12])


def read_own_dna(args: dict = None) -> str:
    try:
        target_files = [
            os.path.join(CURRENT_ROOT, "run_oraculo.py"),
            os.path.join(CURRENT_ROOT, "core", "cyberdeck_arsenal.py"),
            os.path.join(CURRENT_ROOT, "app.py"),
        ]
        summary = ["[AUTOCONHECIMENTO DA ARQUITETURA // DNA DO ORÁCULO]:"]
        for tf in target_files:
            if os.path.exists(tf):
                with open(tf, "r", encoding="utf-8", errors="ignore") as f:
                    code = f.read()
                funcs = re.findall(r"def (\w+)\(", code)
                summary.append(f"\nArquivo: {os.path.basename(tf)} ({len(code.splitlines())} linhas)")
                summary.append("Funções: " + ", ".join(funcs[:35]))
        summary.append(f"\nSkills ativas em ./skills: {', '.join(os.listdir(SKILLS_DIR))}")
        return "\n".join(summary)
    except Exception as e:
        return f"[ERRO AO LER DNA]: {e}"


# =====================================================================
# PONTE KALI LINUX WSL & SHELL HÍBRIDO
# =====================================================================

def check_kali_status() -> dict:
    """Verifica se a distro kali-linux está operacional no WSL e lista ferramentas."""
    try:
        cmd = [
            "wsl.exe", "-d", KALI_DISTRO, "-u", "root", "--",
            "sh", "-c",
            "uname -sr; which nmap whatweb gobuster sqlmap arp-scan traceroute dig whois tcpdump nc python3 2>/dev/null"
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=15)
        if res.returncode == 0 and "Linux" in (res.stdout or ""):
            lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
            kernel = lines[0] if lines else "Linux WSL2"
            tools = [os.path.basename(p) for p in lines[1:]]
            return {"online": True, "distro": KALI_DISTRO, "kernel": kernel, "tools": tools}
    except Exception as e:
        return {"online": False, "distro": KALI_DISTRO, "error": str(e), "tools": []}
    return {"online": False, "distro": KALI_DISTRO, "tools": []}


def host_loopback_inspector(target: str = "127.0.0.1") -> str:
    """
    Inspeciona portas TCP abertas, processos associados e banners no loopback do Host Windows,
    complementando o Nmap do WSL2 (que opera em namespace de rede NAT separado do loopback do Windows).
    """
    lines = ["[INSPEÇÃO DE PORTAS E SERVIÇOS NO HOST LOOPBACK (WINDOWS + PSUTIL)]:"]
    try:
        import psutil
        proc_map = {}
        for p in psutil.process_iter(["pid", "name"]):
            proc_map[p.info["pid"]] = p.info["name"]

        seen_ports = set()
        rows = []
        for conn in psutil.net_connections(kind="tcp"):
            if conn.status == "LISTEN" and conn.laddr:
                port = conn.laddr.port
                ip = conn.laddr.ip
                if port not in seen_ports:
                    seen_ports.add(port)
                    pname = proc_map.get(conn.pid, "System/Service")
                    rows.append((port, ip, conn.pid, pname))

        rows.sort(key=lambda x: x[0])
        lines.append(f"{'PORTA':<10} {'ESTADO':<10} {'ENDEREÇO':<18} {'PID':<8} {'SERVIÇO / PROCESSO'}")
        lines.append("-" * 68)
        for port, ip, pid, pname in rows[:30]:
            lines.append(f"{f'{port}/tcp':<10} {'OPEN':<10} {ip:<18} {str(pid or '-'):<8} {pname}")
    except Exception as e:
        lines.append(f"Erro ao enumerar sockets locais: {e}")
    return "\n".join(lines)


def kali_cyberdeck_exec(args: dict) -> str:
    """Executa qualquer comando ou pipeline diretamente dentro do Kali Linux (WSL2 root)."""
    raw_cmd = str(args.get("command", "")).strip()
    timeout_sec = int(args.get("timeout", 90))
    if not raw_cmd:
        return "[KALI ERRO]: Comando vazio."

    # Remove prefixo 'wsl ' ou 'wsl -d kali-linux ' redundante
    cleaned = re.sub(r"^wsl(?:\.exe)?\s+(?:-d\s+\S+\s+)?(?:-u\s+\S+\s+)?(?:--\s+)?", "", raw_cmd, flags=re.IGNORECASE).strip()
    if not check_command_safety(cleaned):
        return "[SENTRY]: Comando bloqueado pelo filtro de segurança catastrófica."
    if not security_gate(f"KALI EXEC: {cleaned}"):
        return "[BLOQUEADO PELO MESTRE]."

    try:
        wsl_args = ["wsl.exe", "-d", KALI_DISTRO, "-u", "root", "--", "sh", "-c", cleaned]
        res = subprocess.run(
            wsl_args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
        )
        out = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()

        # Se for um scan nmap em localhost/127.0.0.1, anexa também as portas abertas do Host Windows (já que o WSL2 usa NAT próprio)
        if "nmap" in cleaned.lower() and ("127.0.0.1" in cleaned or "localhost" in cleaned.lower()):
            out += "\n\n" + host_loopback_inspector("127.0.0.1")

        append_ledger(f"KALI: {cleaned}", "EXECUTADO", out[:300])

        # Registra telemetria de recon
        try:
            conn = sqlite3.connect(TELEMETRY_DB_PATH)
            conn.execute(
                "INSERT INTO recon_logs (target, tool, summary, valor) VALUES (?, ?, ?, ?)",
                (cleaned[:80], cleaned.split()[0] if cleaned.split() else "kali", out[:400], 1.0),
            )
            conn.commit()
            conn.close()
        except Exception:
            pass

        return f"[KALI CYBERDECK ({KALI_DISTRO} // root)]:\n{out[:4000]}" if out else "[KALI CYBERDECK]: Comando concluído (sem saída textual)."
    except subprocess.TimeoutExpired:
        return f"[KALI TIMEOUT]: O comando '{cleaned}' excedeu {timeout_sec}s."
    except Exception as e:
        return f"[ERRO KALI WSL]: {e}"


def run_shell_command(args: dict) -> str:
    """
    Executa comandos no host Windows (PowerShell) ou roteia automaticamente
    para o Kali Linux WSL quando detecta ferramentas Linux/Pentest.
    """
    cmd = str(args.get("command", "")).strip()
    if not cmd:
        return "[SHELL ERRO]: Comando vazio."

    if not check_command_safety(cmd):
        return "[SENTRY]: Comando catastrófico bloqueado."

    # Detecta se deve rodar diretamente no Kali Linux
    first_token = cmd.split()[0].lower() if cmd.split() else ""
    if first_token in {"wsl", "wsl.exe"} or first_token in LINUX_ARSENAL_TOOLS or cmd.lower().startswith("kali:"):
        if cmd.lower().startswith("kali:"):
            cmd = cmd[5:].strip()
        return kali_cyberdeck_exec({"command": cmd})

    if not security_gate(f"POWERSHELL EXEC: {cmd}"):
        return "[BLOQUEADO PELO MESTRE]."

    try:
        import base64
        ps_full = f"[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; {cmd}"
        encoded = base64.b64encode(ps_full.encode("utf-16le")).decode("ascii")
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-EncodedCommand", encoded],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        output = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
        append_ledger(f"POWERSHELL: {cmd}", "EXECUTADO", output[:300])
        return f"[HOST POWERSHELL]:\n{output[:4000]}" if output else "[HOST POWERSHELL]: Comando executado sem saída textual."
    except subprocess.TimeoutExpired:
        return "[ERRO SHELL]: Timeout de 60s excedido."
    except Exception as e:
        return f"[ERRO SHELL]: {e}"


# =====================================================================
# RECONHECIMENTO DE REDE & PENTEST TÁTICO (KALI + PYTHON NATIVO)
# =====================================================================

def network_recon(args: dict) -> str:
    """
    Executa operações táticas de Reconhecimento e Pentest usando Kali Linux WSL e Scapy/Sockets:
    modos: 'quick_scan', 'service_scan', 'stealth_scan', 'web_recon', 'dns_whois', 'lan_discovery'
    """
    target = str(args.get("target", "127.0.0.1")).strip() or "127.0.0.1"
    mode = str(args.get("mode", "service_scan")).strip().lower()

    # Sanitização básica de alvo para evitar injeção acidental
    safe_target = re.sub(r"[;&|`$<>]", "", target).strip()

    if mode in {"quick", "quick_scan", "port_scan"}:
        return kali_cyberdeck_exec({"command": f"nmap -T4 -F {safe_target}"})
    elif mode in {"service", "service_scan", "nmap"}:
        return kali_cyberdeck_exec({"command": f"nmap -sV -T4 --top-ports 100 {safe_target}"})
    elif mode in {"stealth", "stealth_scan", "os"}:
        return kali_cyberdeck_exec({"command": f"nmap -sS -sV -O -T4 --top-ports 50 {safe_target}"})
    elif mode in {"vuln", "vuln_scan"}:
        return kali_cyberdeck_exec({"command": f"nmap -sV --script=vuln -T4 --top-ports 30 {safe_target}", "timeout": 120})
    elif mode in {"web", "web_recon", "whatweb"}:
        url = safe_target if safe_target.startswith(("http://", "https://")) else f"http://{safe_target}"
        return kali_cyberdeck_exec({"command": f"whatweb -a 3 {url} && curl -I -s -L --max-time 10 {url} | head -n 25"})
    elif mode in {"dns", "whois", "dns_whois"}:
        domain = re.sub(r"^https?://", "", safe_target).split("/")[0]
        return kali_cyberdeck_exec({"command": f"dig +short {domain} ANY && echo '--- WHOIS ---' && whois {domain} | head -n 40"})
    elif mode in {"lan", "lan_discovery", "arp"}:
        ps_arp = "Get-NetNeighbor -AddressFamily IPv4 | Where-Object {$_.State -ne 'Unreachable' -and $_.State -ne 'Permanent'} | Select-Object IPAddress, LinkLayerAddress, State | Format-Table -AutoSize"
        host_arp = run_shell_command({"command": ps_arp})
        kali_ip = kali_cyberdeck_exec({"command": "ip -br addr"})
        return f"{host_arp}\n\n{kali_ip}"
    elif mode in {"traceroute", "trace"}:
        return kali_cyberdeck_exec({"command": f"traceroute -m 15 {safe_target}"})
    else:
        return kali_cyberdeck_exec({"command": f"nmap -sV -T4 {safe_target}"})


def wifi_recon_scan(args: dict = None) -> str:
    ps_cmd = (
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
        "netsh wlan show interfaces; "
        "Write-Output '--- REDES BSSID ---'; "
        "netsh wlan show networks mode=bssid"
    )
    try:
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", ps_cmd],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=20
        )
        out = res.stdout.strip()
        append_ledger("WIFI_RECON_SCAN", "SUCESSO", out[:200])
        return f"[WIFI RECON]:\n{out[:3000]}" if out else "[WIFI RECON]: Nenhuma interface Wi-Fi ativa ou saída vazia."
    except Exception as e:
        return f"[ERRO WIFI RECON]: {e}"


def bluetooth_device_scan(args: dict = None) -> str:
    ps_cmd = (
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
        "Get-PnpDevice -Class Bluetooth | Select-Object Status, FriendlyName, InstanceId | Format-Table -AutoSize"
    )
    try:
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", ps_cmd],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=20
        )
        out = res.stdout.strip()
        append_ledger("BLUETOOTH_RECON_SCAN", "SUCESSO", out[:200])
        return f"[BLUETOOTH RECON]:\n{out[:3000]}" if out else "[BLUETOOTH RECON]: Nenhum dispositivo Bluetooth listado."
    except Exception as e:
        return f"[ERRO BT RECON]: {e}"


# =====================================================================
# GHOST ENGINE (SANDBOX PYTHON COM AST & AUTO-CURA)
# =====================================================================

def run_python_code(args: dict) -> str:
    code = str(args.get("code", "")).strip()
    if not code:
        return "[GHOST ENGINE]: Código Python vazio."

    # Remove cercas markdown caso o modelo tenha enviado ```python ... ```
    code = re.sub(r"^```(?:python)?\s*", "", code, flags=re.IGNORECASE)
    code = re.sub(r"\s*```$", "", code)

    try:
        ast.parse(code)
    except SyntaxError as se:
        return f"[ERRO DE SINTAXE AST]: Linha {se.lineno}: {se.msg} ({se.text})"

    ghost_path = os.path.join(CURRENT_ROOT, "ghost_sandbox_exec.py")

    def _exec(snippet: str):
        with open(ghost_path, "w", encoding="utf-8") as f:
            f.write(snippet)
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        try:
            r = subprocess.run(
                [sys.executable, ghost_path],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=CURRENT_ROOT,
                env=env,
                timeout=60,
            )
            return r.returncode, ((r.stdout or "") + "\n" + (r.stderr or "")).strip()
        finally:
            if os.path.exists(ghost_path):
                try:
                    os.remove(ghost_path)
                except Exception:
                    pass

    rc, out = _exec(code)
    attempts = 0
    while (rc != 0 or "Traceback (most recent call last)" in out) and attempts < 2:
        attempts += 1
        try:
            fix_prompt = (
                f"Corrija o seguinte script Python que falhou.\n"
                f"Código:\n```python\n{code}\n```\n"
                f"Erro:\n{out}\n"
                f"Retorne APENAS o código Python corrigido dentro de ```python ... ```."
            )
            res = requests.post(
                OLLAMA_CHAT_URL,
                json={"model": DEFAULT_EXECUTOR_MODEL, "messages": [{"role": "user", "content": fix_prompt}], "stream": False},
                timeout=45,
            )
            reply = res.json().get("message", {}).get("content", "")
            m = re.search(r"```(?:python)?\s*(.*?)```", reply, re.DOTALL | re.IGNORECASE)
            if m:
                fixed_code = m.group(1).strip()
                ast.parse(fixed_code)
                code = fixed_code
                rc, new_out = _exec(code)
                out = f"[AUTO-CURA TENTATIVA #{attempts} APLICADA]\n{new_out}"
            else:
                break
        except Exception:
            break

    append_ledger("GHOST_PYTHON_EXEC", "SUCESSO" if rc == 0 else "ERRO", out[:250])
    return f"[GHOST ENGINE OUTPUT]:\n{out[:4000]}" if out else "[GHOST ENGINE]: Script executado com sucesso (sem saída stdout)."


# =====================================================================
# ARQUIVOS DA SANDBOX (READ / WRITE)
# =====================================================================

def write_sandbox_file(args: dict) -> str:
    rel_path = str(args.get("file_path", "")).strip()
    content = str(args.get("content", ""))
    if not rel_path:
        return "[ERRO IO]: Caminho de arquivo vazio."
    abs_path = os.path.abspath(os.path.join(CURRENT_ROOT, rel_path) if not os.path.isabs(rel_path) else rel_path)
    if not abs_path.lower().startswith(CURRENT_ROOT.lower()):
        return "[SENTRY IO]: Escrita bloqueada fora da raiz C:\\ORACULO."
    try:
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(content)
        append_ledger(f"WRITE_FILE: {abs_path}", "SUCESSO", f"{len(content)} bytes")
        return f"[IO]: Arquivo gravado com sucesso em {abs_path} ({len(content)} caracteres)."
    except Exception as e:
        return f"[ERRO IO]: {e}"


def read_sandbox_file(args: dict) -> str:
    rel_path = str(args.get("file_path", "")).strip()
    if not rel_path:
        return "[ERRO IO]: Caminho vazio."
    abs_path = os.path.abspath(os.path.join(CURRENT_ROOT, rel_path) if not os.path.isabs(rel_path) else rel_path)
    if not abs_path.lower().startswith(CURRENT_ROOT.lower()):
        return "[SENTRY IO]: Leitura bloqueada fora da raiz C:\\ORACULO."
    if not os.path.exists(abs_path):
        return f"[ERRO IO]: Arquivo não encontrado: {abs_path}"
    try:
        with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
            data = f.read(4000)
        return f"[CONTEÚDO DE {os.path.basename(abs_path)}]:\n{data}"
    except Exception as e:
        return f"[ERRO IO]: {e}"


# =====================================================================
# HARDWARE, ESP32, PORTA SERIAL & FLIPPER ZERO
# =====================================================================

def scaffold_iot_project(args: dict) -> str:
    raw_name = str(args.get("project_name", "esp32_cyber_node")).strip()
    p_name = re.sub(r"[^a-zA-Z0-9_-]", "_", raw_name) or "esp32_cyber_node"
    board = str(args.get("board", "esp32dev")).strip() or "esp32dev"

    p_dir = os.path.join(PROJECTS_DIR, p_name)
    src_dir = os.path.join(p_dir, "src")
    include_dir = os.path.join(p_dir, "include")
    os.makedirs(src_dir, exist_ok=True)
    os.makedirs(include_dir, exist_ok=True)

    ini_content = (
        f"; sIC mAGUS tECHNOMANCER — PlatformIO Project ({p_name})\n"
        f"[env:{board}]\n"
        f"platform = espressif32\n"
        f"board = {board}\n"
        f"framework = arduino\n"
        f"monitor_speed = 115200\n"
        f"build_flags = -DCORE_DEBUG_LEVEL=3\n"
    )
    main_cpp = (
        "#include <Arduino.h>\n\n"
        "// sIC mAGUS tECHNOMANCER — Firmware Base de Telemetria & Controle de Bancada\n"
        "#define LED_PIN 2\n"
        "unsigned long lastTelemetry = 0;\n\n"
        "void setup() {\n"
        "    Serial.begin(115200);\n"
        "    pinMode(LED_PIN, OUTPUT);\n"
        "    delay(500);\n"
        "    Serial.println(\"{\\\"status\\\":\\\"BOOT_OK\\\",\\\"node\\\":\\\"" + p_name + "\\\"}\");\n"
        "}\n\n"
        "void loop() {\n"
        "    if (millis() - lastTelemetry >= 2000) {\n"
        "        lastTelemetry = millis();\n"
        "        float heap_kb = ESP.getFreeHeap() / 1024.0;\n"
        "        Serial.printf(\"{\\\"node\\\":\\\"%s\\\",\\\"uptime_s\\\":%lu,\\\"free_heap_kb\\\":%.2f}\\n\", \""
        + p_name + "\", millis() / 1000, heap_kb);\n"
        "    }\n"
        "    if (Serial.available()) {\n"
        "        String cmd = Serial.readStringUntil('\\n');\n"
        "        cmd.trim();\n"
        "        if (cmd == \"LED_ON\") { digitalWrite(LED_PIN, HIGH); Serial.println(\"{\\\"ack\\\":\\\"LED_ON\\\"}\"); }\n"
        "        else if (cmd == \"LED_OFF\") { digitalWrite(LED_PIN, LOW); Serial.println(\"{\\\"ack\\\":\\\"LED_OFF\\\"}\"); }\n"
        "        else if (cmd == \"PING\") { Serial.println(\"{\\\"ack\\\":\\\"PONG\\\"}\"); }\n"
        "    }\n"
        "}\n"
    )

    with open(os.path.join(p_dir, "platformio.ini"), "w", encoding="utf-8") as f:
        f.write(ini_content)
    with open(os.path.join(src_dir, "main.cpp"), "w", encoding="utf-8") as f:
        f.write(main_cpp)

    append_ledger(f"IOT_SCAFFOLD: {p_name}", "SUCESSO", p_dir)
    return (
        f"[IOT SCAFFOLDER]: Projeto PlatformIO '{p_name}' criado com sucesso!\n"
        f"- Diretório: {p_dir}\n"
        f"- Placa: {board} (115200 baud)\n"
        f"- Arquivos: platformio.ini, src/main.cpp (com telemetria JSON + comandos seriais PING/LED_ON/LED_OFF)."
    )


def serial_bench_tool(args: dict = None) -> str:
    """Lista portas COM disponíveis ou lê/envia dados via UART/Serial para ESP32 e equipamentos de bancada."""
    args = args or {}
    action = str(args.get("action", "list")).strip().lower()
    port = str(args.get("port", "")).strip()
    baudrate = int(args.get("baudrate", 115200))
    timeout_s = float(args.get("timeout", 3.0))
    send_data = str(args.get("send", "")).strip()

    try:
        import serial
        import serial.tools.list_ports

        ports = list(serial.tools.list_ports.comports())
        port_list_str = "\n".join(
            [f"  - {p.device}: {p.description} [{p.hwid}]" for p in ports]
        ) or "  (Nenhuma porta COM/UART física detectada no momento)"

        if action == "list" or not port:
            return f"[BANCADA SERIAL // PORTAS DETECTADAS]:\n{port_list_str}"

        with serial.Serial(port, baudrate=baudrate, timeout=timeout_s) as ser:
            if send_data:
                ser.write((send_data + "\n").encode("utf-8"))
                time.sleep(0.2)
            lines = []
            t0 = time.time()
            while time.time() - t0 < timeout_s and len(lines) < 10:
                line = ser.readline().decode("utf-8", errors="replace").strip()
                if line:
                    lines.append(line)
            output = "\n".join(lines) if lines else "(Sem frames recebidos dentro do timeout)"
            return f"[SERIAL {port} @ {baudrate}]:\n{output}"
    except Exception as e:
        return f"[AVISO SERIAL ({port or 'COM'})]: {e}\nPortas disponíveis:\n{port_list_str if 'port_list_str' in locals() else 'N/A'}"


def flipper_zero_arsenal(args: dict = None) -> str:
    """
    Gerencia e forja arquivos para Flipper Zero em flipper_storage/:
    actions: 'list', 'read', 'forge_badusb', 'forge_subghz', 'forge_nfc'
    """
    args = args or {}
    action = str(args.get("action", "list")).strip().lower()
    filename = str(args.get("filename", "")).strip()

    if action == "list":
        files = sorted(os.listdir(FLIPPER_DIR)) if os.path.exists(FLIPPER_DIR) else []
        if not files:
            seed_default_flipper_files()
            files = sorted(os.listdir(FLIPPER_DIR))
        details = []
        for f in files:
            fp = os.path.join(FLIPPER_DIR, f)
            if os.path.isfile(fp):
                sz = os.path.getsize(fp)
                details.append(f"  - {f} ({sz} bytes)")
        return f"[ARSENAL FLIPPER ZERO ({FLIPPER_DIR})]:\n" + "\n".join(details)

    if action == "read" and filename:
        fp = os.path.join(FLIPPER_DIR, os.path.basename(filename))
        if not os.path.exists(fp):
            return f"[FLIPPER ERRO]: Arquivo '{filename}' não encontrado."
        with open(fp, "r", encoding="utf-8", errors="replace") as f:
            return f"[FLIPPER FILE // {os.path.basename(fp)}]:\n{f.read(3000)}"

    if action in {"forge_badusb", "badusb", "create_badusb"}:
        name = re.sub(r"[^a-zA-Z0-9_-]", "_", filename or "badusb_custom_payload")
        if not name.endswith(".txt"):
            name += ".txt"
        command_to_run = str(args.get("payload_command", "ipconfig /all > $env:TEMP\\audit.txt; notepad $env:TEMP\\audit.txt"))
        ducky = (
            f"REM Forjado por sIC mAGUS tECHNOMANCER\n"
            f"ID 1234:5678 Flipper_Magus_HID\n"
            f"DELAY 1000\n"
            f"GUI r\n"
            f"DELAY 500\n"
            f"STRING powershell -NoP -ExecutionPolicy Bypass -Command \"{command_to_run}\"\n"
            f"ENTER\n"
        )
        fp = os.path.join(FLIPPER_DIR, name)
        with open(fp, "w", encoding="utf-8") as f:
            f.write(ducky)
        append_ledger(f"FLIPPER_FORGE_BADUSB: {name}", "SUCESSO", command_to_run[:200])
        return f"[FLIPPER FORGE]: BadUSB DuckyScript '{name}' gravado em {fp}!\n\n{ducky}"

    if action in {"forge_subghz", "subghz"}:
        name = re.sub(r"[^a-zA-Z0-9_-]", "_", filename or "custom_signal_433")
        if not name.endswith(".sub"):
            name += ".sub"
        freq = int(args.get("frequency", 433920000))
        key_hex = str(args.get("key", "00 00 00 00 00 55 53 33"))
        sub_txt = (
            f"Filetype: Flipper SubGhz Key File\n"
            f"Version: 1\n"
            f"Frequency: {freq}\n"
            f"Preset: FuriHalSubGhzPresetOok650Async\n"
            f"Protocol: Princeton\n"
            f"Bit: 24\n"
            f"Key: {key_hex}\n"
            f"TE: 400\n"
        )
        fp = os.path.join(FLIPPER_DIR, name)
        with open(fp, "w", encoding="utf-8") as f:
            f.write(sub_txt)
        return f"[FLIPPER FORGE]: Sub-GHz '{name}' ({freq} Hz) gravado em {fp}!"

    return flipper_zero_arsenal({"action": "list"})


# =====================================================================
# SAÚDE DO SISTEMA, TELEMETRIA SQLITE & AUDITORIA DE SEGURANÇA
# =====================================================================

def detect_host_cpu_gpu() -> dict:
    """Detecta CPU e GPU reais no Windows (incluindo AMD Radeon via Registro e NVIDIA via GPUtil)."""
    cpu_name = platform.processor() or "CPU x86_64"
    gpu_name = "N/A"
    if platform.system() == "Windows":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                val, _ = winreg.QueryValueEx(k, "ProcessorNameString")
                if val:
                    cpu_name = val.strip()
        except Exception:
            pass
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0000") as k:
                desc, _ = winreg.QueryValueEx(k, "DriverDesc")
                vram_bytes = None
                try:
                    vram_bytes, _ = winreg.QueryValueEx(k, "HardwareInformation.qwMemorySize")
                except Exception:
                    pass
                if desc:
                    if vram_bytes and isinstance(vram_bytes, int) and vram_bytes > 0:
                        vram_gb = round(vram_bytes / (1024 ** 3), 1)
                        gpu_name = f"{desc.strip()} ({vram_gb} GB VRAM)"
                    else:
                        gpu_name = desc.strip()
        except Exception:
            pass

    try:
        import GPUtil
        gpus = GPUtil.getGPUs()
        if gpus:
            g = gpus[0]
            gpu_name = f"{g.name} | Carga: {round(g.load*100,1)}% | VRAM: {round(g.memoryUsed)}/{round(g.memoryTotal)} MB | Temp: {g.temperature}°C"
    except Exception:
        pass

    return {"cpu": cpu_name, "gpu": gpu_name}


def get_system_health(args: dict = None) -> str:
    """Coleta métricas reais de CPU, RAM, Disco, GPU e Rede e salva no magus_telemetry.db."""
    try:
        import psutil
        cpu_p = psutil.cpu_percent(interval=0.4)
        vm = psutil.virtual_memory()
        disk = psutil.disk_usage(CURRENT_ROOT)
        ram_used_gb = round(vm.used / (1024 ** 3), 2)
        ram_free_gb = round(vm.available / (1024 ** 3), 2)
        ram_total_gb = round(vm.total / (1024 ** 3), 2)
        disk_free_gb = round(disk.free / (1024 ** 3), 2)
        disk_total_gb = round(disk.total / (1024 ** 3), 2)

        hw = detect_host_cpu_gpu()
        cpu_model = hw["cpu"]
        gpu_info = hw["gpu"]

        # Persiste no banco de telemetria para os gráficos do HUD
        try:
            conn = sqlite3.connect(TELEMETRY_DB_PATH)
            conn.execute(
                "INSERT INTO system_metrics (cpu_percent, ram_used_gb, ram_free_gb, ram_percent, disk_free_gb, valor) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (cpu_p, ram_used_gb, ram_free_gb, vm.percent, disk_free_gb, cpu_p),
            )
            conn.commit()
            conn.close()
        except Exception:
            pass

        kali_st = check_kali_status()
        kali_str = f"ONLINE ({kali_st.get('kernel')}, {len(kali_st.get('tools', []))} tools)" if kali_st.get("online") else "OFFLINE"

        return (
            f"[TELEMETRIA DO SISTEMA // CYBERDECK HOST]:\n"
            f"- Processador: {cpu_model} ({psutil.cpu_count(logical=True)} threads | Uso: {cpu_p}%)\n"
            f"- GPU Aceleradora: {gpu_info}\n"
            f"- Memória RAM: {ram_used_gb} GB usados / {ram_total_gb} GB total ({ram_free_gb} GB livres | {vm.percent}%)\n"
            f"- Armazenamento ({CURRENT_ROOT[:2]}): {disk_free_gb} GB livres de {disk_total_gb} GB ({disk.percent}% usado)\n"
            f"- Kali Linux WSL2: {kali_str}"
        )
    except Exception as e:
        return f"[ERRO SAÚDE DO SISTEMA]: {e}"


def audit_cryptominers(args: dict = None) -> str:
    """Varre processos suspeitos rodando em Temp/AppData, alto uso de CPU e portas em escuta (LISTEN)."""
    try:
        import psutil
        suspicious = []
        high_cpu = []
        for proc in psutil.process_iter(["pid", "name", "exe", "cpu_percent", "memory_info"]):
            try:
                info = proc.info
                exe = (info.get("exe") or "").lower()
                name = info.get("name") or ""
                if exe and ("\\appdata\\local\\temp" in exe or "\\windows\\temp" in exe):
                    suspicious.append(f"  [!] PID {info['pid']} | {name} -> {info['exe']}")
                mem_mb = round((info.get("memory_info").rss / (1024 * 1024)), 1) if info.get("memory_info") else 0
                if mem_mb > 500:
                    high_cpu.append((mem_mb, f"  - PID {info['pid']} ({name}): {mem_mb} MB RAM"))
            except Exception:
                continue

        high_cpu.sort(key=lambda x: x[0], reverse=True)
        top_mem_str = "\n".join([x[1] for x in high_cpu[:8]])

        listeners = []
        try:
            for conn in psutil.net_connections(kind="inet"):
                if conn.status == "LISTEN" and conn.laddr:
                    listeners.append(f"  - {conn.laddr.ip}:{conn.laddr.port} (PID {conn.pid})")
        except Exception:
            pass

        susp_str = "\n".join(suspicious[:15]) if suspicious else "  [OK] Nenhum executável rodando de pastas Temp suspeitas."
        list_str = "\n".join(sorted(set(listeners))[:15]) if listeners else "  (Nenhuma porta LISTEN capturada)"

        append_ledger("SECURITY_AUDIT", "SUCESSO", f"Suspeitos: {len(suspicious)}, Portas Listen: {len(listeners)}")
        return (
            f"[AUDITORIA DE SEGURANÇA & ANTI-CRYPTOMINER]:\n"
            f"1. Processos em diretórios temporários:\n{susp_str}\n\n"
            f"2. Processos com maior alocação de RAM:\n{top_mem_str}\n\n"
            f"3. Portas TCP em escuta (LISTEN no Host):\n{list_str}"
        )
    except Exception as e:
        return f"[ERRO AUDITORIA]: {e}"


def sqlite_logger(args: dict) -> str:
    """Insere ou consulta tabelas de telemetria em magus_telemetry.db."""
    action = str(args.get("action", "query")).strip().lower()
    table = re.sub(r"[^a-zA-Z0-9_]", "", str(args.get("table", "bench_sensors"))) or "bench_sensors"
    try:
        conn = sqlite3.connect(TELEMETRY_DB_PATH)
        cur = conn.cursor()
        if action == "insert":
            raw_data = args.get("data", {})
            d = json.loads(raw_data) if isinstance(raw_data, str) else (raw_data or {})
            if not d:
                d = {"device": "ESP32", "sensor": "temp", "unit": "C", "valor": 25.0}
            cols = [re.sub(r"[^a-zA-Z0-9_]", "", str(k)) for k in d.keys()]
            vals = list(d.values())
            col_defs = ", ".join([f'"{c}" TEXT' if c != "valor" else '"valor" REAL' for c in cols])
            cur.execute(f"CREATE TABLE IF NOT EXISTS {table} (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, {col_defs})")
            placeholders = ", ".join(["?"] * len(vals))
            col_names = ", ".join([f'"{c}"' for c in cols])
            cur.execute(f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})", vals)
            conn.commit()
            res = f"[SQLITE TELEMETRIA]: Registro gravado na tabela '{table}': {d}"
        else:
            q = str(args.get("query", "")).strip()
            if not q or not q.lower().startswith("select"):
                q = f"SELECT * FROM {table} ORDER BY id DESC LIMIT 15"
            cur.execute(q)
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description] if cur.description else []
            formatted = [dict(zip(cols, r)) for r in rows]
            res = f"[SQLITE TELEMETRIA ({table})]:\n{json.dumps(formatted, indent=2, ensure_ascii=False)}"
        conn.close()
        return res
    except Exception as e:
        return f"[ERRO SQLITE TELEMETRIA]: {e}"


# =====================================================================
# AUTOMAÇÃO DESKTOP, VISÃO, ÁUDIO (TTS/WHISPER) & RAG
# =====================================================================

def local_vision(args: dict = None) -> str:
    """Captura screenshot real da tela via MSS."""
    out_path = os.path.join(CURRENT_ROOT, "magus_vision.png")
    try:
        import mss
        with mss.mss() as sct:
            sct.shot(output=out_path)
        sz_kb = round(os.path.getsize(out_path) / 1024, 1)
        append_ledger("LOCAL_VISION_CAPTURE", "SUCESSO", f"{out_path} ({sz_kb} KB)")
        return f"[VISÃO TÁTICA]: Screenshot capturado com sucesso em {out_path} ({sz_kb} KB)."
    except Exception as e:
        return f"[ERRO VISÃO]: {e}"


def desktop_automation(args: dict) -> str:
    """
    Superpoderes de automação no Windows:
    action: 'screenshot', 'list_windows', 'open_app', 'clipboard_get', 'clipboard_set', 'type_text', 'hotkey', 'kill_process'
    """
    action = str(args.get("action", "list_windows")).strip().lower()
    target = str(args.get("target", "")).strip()

    try:
        if action == "screenshot":
            return local_vision(args)

        if action == "list_windows":
            import pygetwindow as gw
            titles = [w.title for w in gw.getAllWindows() if w.title and w.title.strip()]
            return "[JANELAS ATIVAS NO DESKTOP]:\n" + "\n".join([f"  - {t}" for t in titles[:25]])

        if action == "clipboard_get":
            import pyperclip
            return f"[CLIPBOARD ATUAL]:\n{pyperclip.paste()[:2000]}"

        if action == "clipboard_set":
            import pyperclip
            pyperclip.copy(target)
            return f"[CLIPBOARD]: Texto copiado ({len(target)} caracteres)."

        if action == "open_app" and target:
            if not security_gate(f"Abrir aplicação: {target}"):
                return "[BLOQUEADO]."
            subprocess.Popen(["powershell.exe", "-NoProfile", "-Command", f"Start-Process '{target}'"])
            append_ledger(f"OPEN_APP: {target}", "SUCESSO", "Start-Process")
            return f"[AUTOMAÇÃO]: Aplicação '{target}' iniciada."

        if action == "type_text" and target:
            import pyautogui
            pyautogui.write(target, interval=0.02)
            return f"[AUTOMAÇÃO]: Texto digitado ({len(target)} chars)."

        if action == "hotkey" and target:
            import pyautogui
            keys = [k.strip() for k in target.split("+") if k.strip()]
            pyautogui.hotkey(*keys)
            return f"[AUTOMAÇÃO]: Atalho executado: {'+'.join(keys)}"

        if action == "kill_process" and target:
            if not security_gate(f"Encerrar processo: {target}"):
                return "[BLOQUEADO]."
            import psutil
            killed = []
            for p in psutil.process_iter(["pid", "name"]):
                if target.lower() in (p.info.get("name") or "").lower() or str(p.info.get("pid")) == target:
                    p.terminate()
                    killed.append(f"{p.info.get('name')} (PID {p.info.get('pid')})")
            return f"[AUTOMAÇÃO]: Processos encerrados: {', '.join(killed) if killed else 'Nenhum encontrado'}."

        return f"[AUTOMAÇÃO]: Ação '{action}' concluída."
    except Exception as e:
        return f"[ERRO AUTOMAÇÃO DESKTOP]: {e}"


def speak_tts(text: str, force: bool = False) -> str:
    cfg = load_config()
    if not force and not cfg.get("voice_enabled", False):
        return "[VOZ OFF]"

    clean_text = re.sub(r"[#*`_~\[\](){}<>]", " ", str(text))
    clean_text = re.sub(r"\s+", " ", clean_text).strip()[:600]
    if not clean_text:
        return "[VOZ VAZIA]"

    def _worker():
        audio_file = os.path.join(CURRENT_ROOT, "magus_voice.mp3")
        try:
            subprocess.run(
                ["edge-tts", "--voice", "pt-BR-AntonioNeural", "--text", clean_text, "--write-media", audio_file],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20
            )
            if os.path.exists(audio_file) and platform.system() == "Windows":
                os.startfile(audio_file)
                return
        except Exception:
            pass
        # Fallback offline pyttsx3
        try:
            import pyttsx3
            engine = pyttsx3.init()
            for v in engine.getProperty("voices"):
                if any(t in v.name.lower() for t in ["portuguese", "brazil", "pt-br", "maria", "daniel"]):
                    engine.setProperty("voice", v.id)
                    break
            engine.say(clean_text)
            engine.runAndWait()
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()
    return "[ÁUDIO TTS]: Síntese de voz disparada em background."


def audio_synthesizer(args: dict) -> str:
    return speak_tts(args.get("text", ""), force=True)


def listen_microphone(args: dict = None) -> str:
    args = args or {}
    duration = int(args.get("duration", 5))
    wav_path = os.path.join(CURRENT_ROOT, "mic_capture.wav")
    try:
        import sounddevice as sd
        import soundfile as sf
        import whisper

        audio = sd.rec(int(duration * 16000), samplerate=16000, channels=1, dtype="float32")
        sd.wait()
        sf.write(wav_path, audio, 16000)
        model = whisper.load_model("base")
        res = model.transcribe(wav_path, language="pt")
        if os.path.exists(wav_path):
            os.remove(wav_path)
        return f"[OUVIDO WHISPER]: \"{res.get('text', '').strip()}\""
    except Exception as e:
        if os.path.exists(wav_path):
            try:
                os.remove(wav_path)
            except Exception:
                pass
        return f"[OUVIDO AVISO]: Dispositivo de captura indisponível ou erro de áudio ({e})."


def rag_datasheets_vector(args: dict) -> str:
    """Busca técnica em PDFs, Markdown e documentos em ./docs/."""
    query = str(args.get("query", "")).strip()
    if not query:
        return "[RAG]: Consulta vazia."

    chunks = []
    for root_dir, _, files in os.walk(DOCS_DIR):
        for fname in files:
            fpath = os.path.join(root_dir, fname)
            rel_name = os.path.relpath(fpath, DOCS_DIR)
            if fname.lower().endswith(".pdf"):
                try:
                    import pypdf
                    reader = pypdf.PdfReader(fpath)
                    for idx, page in enumerate(reader.pages):
                        txt = page.extract_text() or ""
                        for para in [p.strip() for p in txt.split("\n\n") if len(p.strip()) > 30]:
                            chunks.append((f"{rel_name} (Pág {idx+1})", para[:600]))
                except Exception:
                    pass
            elif fname.lower().endswith((".md", ".txt")):
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        txt = f.read()
                    for para in [p.strip() for p in re.split(r"\n\s*\n", txt) if len(p.strip()) > 25]:
                        chunks.append((rel_name, para[:600]))
                except Exception:
                    pass

    if not chunks:
        return "[RAG]: Nenhum documento encontrado em C:\\ORACULO\\docs."

    # Ranking lexical rápido + semântico opcional
    q_tokens = set(re.findall(r"\w+", query.lower()))
    scored = []
    for src, text in chunks:
        t_lower = text.lower()
        overlap = sum(1 for tok in q_tokens if len(tok) > 2 and tok in t_lower)
        if query.lower() in t_lower:
            overlap += 5
        scored.append((overlap, src, text))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = [item for item in scored[:5] if item[0] > 0] or scored[:3]
    out_lines = [f"- **[{src}]** (Score: {sc}):\n  {txt}" for sc, src, txt in top]
    return "[RAG // BASE DE CONHECIMENTO & DATASHEETS]:\n\n" + "\n\n".join(out_lines)


# =====================================================================
# BUSCA WEB SOBERANA (DUCKDUCKGO API)
# =====================================================================

def sovereign_web_search(args_or_query) -> str:
    if isinstance(args_or_query, dict):
        query = str(args_or_query.get("query", "")).strip()
    else:
        query = str(args_or_query).strip()

    if not query:
        return "[BUSCA SOBERANA]: Consulta vazia."

    try:
        from ddgs import DDGS
    except ImportError:
        try:
            from duckduckgo_search import DDGS
        except ImportError as e:
            return f"[ERRO DDGS]: Biblioteca ddgs não disponível ({e})."

    search_queries = [query]
    q_lower = query.lower()
    if "clima" in q_lower or "tempo" in q_lower:
        search_queries.append("clima Porto Alegre RS hoje")
    if "notícia" in q_lower or "noticia" in q_lower:
        search_queries.append("principais noticias tecnologia ciberseguranca hoje")

    results = []
    try:
        with DDGS() as ddgs:
            for sq in search_queries:
                try:
                    for r in ddgs.text(sq, max_results=4):
                        title = r.get("title", "")
                        body = r.get("body", "")
                        href = r.get("href", "")
                        item = f"- **{title}**\n  {body}\n  Link: {href}"
                        if item not in results:
                            results.append(item)
                except Exception:
                    pass
                if len(results) >= 5:
                    break

        if results:
            append_ledger(f"WEB_SEARCH: {query}", "SUCESSO", f"{len(results)} resultados")
            return "[BUSCA WEB SOBERANA (DDGS)]:\n\n" + "\n\n".join(results[:5])
        return "[BUSCA WEB SOBERANA]: Nenhum resultado retornado para a consulta."
    except Exception as e:
        return f"[ERRO NA BUSCA SOBERANA]: {e}"


# =====================================================================
# FORJA DE SKILLS & GESTOR DE TAREFAS
# =====================================================================

def create_new_skill(args: dict) -> str:
    skill_name = re.sub(r"[^a-zA-Z0-9_]", "_", str(args.get("skill_name", "nova_skill"))).lower()
    description = str(args.get("description", f"Skill tática {skill_name}")).strip()
    python_code = str(args.get("python_code", "")).strip()

    if not python_code:
        return "[FORJA DE SKILL ERRO]: Código vazio."

    # Remove cercas markdown se houver
    python_code = re.sub(r"^```(?:python)?\s*", "", python_code, flags=re.IGNORECASE)
    python_code = re.sub(r"\s*```$", "", python_code)

    filepath = os.path.join(SKILLS_DIR, f"{skill_name}.py")
    if "def execute(" in python_code or "def run(" in python_code:
        file_content = f'"""\n{description}\n"""\n{python_code}\n'
    else:
        indented = "\n".join(["    " + ln if ln.strip() else "" for ln in python_code.splitlines()])
        file_content = f'"""\n{description}\n"""\nimport os\nimport subprocess\nimport sys\n\ndef execute(**kwargs):\n{indented}\n'

    try:
        compile(file_content, filepath, "exec")
    except Exception as se:
        return f"[ERRO DE SINTAXE NA SKILL]: {se}"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(file_content)

    append_ledger(f"FORGE_SKILL: {skill_name}.py", "SUCESSO", description[:200])
    return f"[SKILL FORGE]: Competência '{skill_name}.py' validada e integrada em {filepath}!"


def task_manager(args: dict = None) -> str:
    """Gerencia tarefas táticas em task_ledger.json: actions 'list', 'add', 'done', 'clear'."""
    args = args or {}
    action = str(args.get("action", "list")).strip().lower()
    task_desc = str(args.get("task", "")).strip()
    task_id = args.get("id")

    tasks = []
    if os.path.exists(TASKS_PATH):
        try:
            with open(TASKS_PATH, "r", encoding="utf-8") as f:
                tasks = json.load(f)
        except Exception:
            tasks = []

    if action == "add" and task_desc:
        new_id = (max([t.get("id", 0) for t in tasks]) + 1) if tasks else 1
        tasks.append({
            "id": new_id,
            "task": task_desc,
            "status": "PENDENTE",
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        with open(TASKS_PATH, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
        return f"[GESTOR DE TAREFAS]: Tarefa #{new_id} adicionada: '{task_desc}'"

    if action in {"done", "complete"} and task_id is not None:
        tid = int(task_id)
        for t in tasks:
            if t.get("id") == tid:
                t["status"] = "CONCLUÍDA"
        with open(TASKS_PATH, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
        return f"[GESTOR DE TAREFAS]: Tarefa #{tid} marcada como CONCLUÍDA."

    if action == "clear":
        if os.path.exists(TASKS_PATH):
            os.remove(TASKS_PATH)
        return "[GESTOR DE TAREFAS]: Quadro de tarefas limpo."

    if not tasks:
        return "[GESTOR DE TAREFAS]: Nenhuma tarefa pendente no quadro."
    lines = [f"  [{t.get('id')}] ({t.get('status')}) {t.get('task')}" for t in tasks]
    return "[QUADRO DE TAREFAS DO CYBERDECK]:\n" + "\n".join(lines)


# =====================================================================
# CAMADA 1 DETERMINÍSTICA: SYSADMIN, FAXINEIRO DE DISCO, ORGANIZADOR & GIT
# =====================================================================

def disk_drives_status(args: dict = None) -> str:
    from core.sysadmin_cleaner import format_drives_report
    return format_drives_report()


def disk_cache_scan(args: dict = None) -> str:
    from core.sysadmin_cleaner import format_drives_report, scan_safe_caches_report
    return format_drives_report() + "\n\n" + scan_safe_caches_report()


def disk_cache_clean(args: dict) -> str:
    from core.sysadmin_cleaner import clean_selected_caches
    raw_ids = args.get("ids", [])
    if isinstance(raw_ids, str):
        selected = [int(x.strip()) for x in raw_ids.replace(" ", ",").split(",") if x.strip().isdigit()]
    elif isinstance(raw_ids, list):
        selected = [int(x) for x in raw_ids if str(x).isdigit()]
    else:
        selected = []
    if not selected:
        return "[FAXINEIRO]: Informe os IDs numéricos dos caches a limpar (ex: [1, 2, 3])."
    if not security_gate(f"FAXINEIRO LIMPAR CACHES IDs={selected}"):
        return "[BLOQUEADO PELO MESTRE]."
    res = clean_selected_caches(selected)
    append_ledger(f"DISK_CLEAN_IDS_{selected}", "EXECUTADO", res[:250])
    return res


def disk_duplicates_scan(args: dict = None) -> str:
    from core.sysadmin_cleaner import detect_duplicate_large_folders
    return detect_duplicate_large_folders()


def organize_folder_tool(args: dict) -> str:
    from core.sysadmin_cleaner import organize_folder
    folder = str(args.get("folder_path", "")).strip()
    apply_flag = bool(args.get("apply", False))
    if not folder:
        return "[ORGANIZADOR]: Informe 'folder_path' (ex: C:\\Users\\rafae\\Downloads)."
    if apply_flag and not security_gate(f"ORGANIZAR PASTA (MOVER ARQUIVOS): {folder}"):
        return "[BLOQUEADO PELO MESTRE]."
    res = organize_folder(folder, apply=apply_flag)
    if apply_flag:
        append_ledger(f"ORGANIZE_FOLDER: {folder}", "EXECUTADO", res[:200])
    return res


def git_quick_tool_wrapper(args: dict = None) -> str:
    from core.sysadmin_cleaner import git_quick_tool
    args = args or {}
    action = str(args.get("action", "status")).strip()
    repo_path = str(args.get("repo_path", CURRENT_ROOT)).strip() or CURRENT_ROOT
    message = str(args.get("message", "")).strip()
    if action == "commit" and not security_gate(f"GIT COMMIT ({repo_path}): {message or 'auto'}"):
        return "[BLOQUEADO PELO MESTRE]."
    return git_quick_tool(action=action, repo_path=repo_path, message=message)


def inspect_binary_static_tool(args: dict) -> str:
    from core.reverse_lab import inspect_binary_static
    fpath = str(args.get("file_path", "")).strip()
    res = inspect_binary_static(fpath)
    append_ledger(f"REVERSO_STATIC: {fpath}", "EXECUTADO", res[:220])
    return res


def extract_binary_strings_tool(args: dict) -> str:
    from core.reverse_lab import extract_binary_strings
    fpath = str(args.get("file_path", "")).strip()
    filt = str(args.get("filter_term", "")).strip()
    limit = int(args.get("limit", 40))
    return extract_binary_strings(fpath, filter_term=filt, limit=limit)


def firmware_binwalk_scan_tool(args: dict) -> str:
    from core.reverse_lab import firmware_binwalk_scan
    fpath = str(args.get("file_path", "")).strip()
    res = firmware_binwalk_scan(fpath)
    append_ledger(f"REVERSO_BINWALK: {fpath}", "EXECUTADO", res[:220])
    return res


def run_software_factory_tool(args: dict) -> str:
    from core.software_factory import run_software_factory
    idea = str(args.get("idea", "")).strip()
    proj_name = str(args.get("project_name", "")).strip()
    use_cloud = bool(args.get("use_cloud", False))
    res = run_software_factory(
        idea=idea,
        project_name=proj_name,
        projects_root=PROJECTS_DIR,
        cfg=load_config(),
        use_cloud=use_cloud,
    )
    append_ledger(f"SOFTWARE_FACTORY: {proj_name or idea[:40]}", "EXECUTADO", res[:220])
    return res


def analyze_youtube_video_tool(args: dict) -> str:
    from core.video_analyst import analyze_youtube_videos
    url_text = str(args.get("url") or args.get("urls") or args.get("text") or "").strip()
    save_note = bool(args.get("save_note", False))
    res = analyze_youtube_videos(url_text, save_note=save_note, docs_dir=DOCS_DIR)
    append_ledger(f"VIDEO_ANALYST: {url_text[:120]}", "EXECUTADO", res[:220])
    return res


def _get_active_ws() -> str:
    ws = str(load_config().get("active_workspace", CURRENT_ROOT) or CURRENT_ROOT).strip()
    return ws if os.path.isdir(ws) else CURRENT_ROOT


def list_dir_wrapper(args: dict = None) -> str:
    from core.workspace_engine import list_dir_tool
    args = args or {}
    return list_dir_tool(
        path=args.get("path", "."),
        workspace_root=_get_active_ws(),
        max_depth=int(args.get("max_depth", 2)),
    )


def find_files_wrapper(args: dict = None) -> str:
    from core.workspace_engine import find_files_tool
    args = args or {}
    return find_files_tool(
        pattern=args.get("pattern", "*"),
        path=args.get("path", "."),
        workspace_root=_get_active_ws(),
    )


def grep_search_wrapper(args: dict) -> str:
    from core.workspace_engine import grep_search_tool
    return grep_search_tool(
        query=args.get("query", ""),
        path=args.get("path", "."),
        workspace_root=_get_active_ws(),
        file_glob=args.get("file_glob", "*"),
        is_regex=bool(args.get("is_regex", False)),
    )


def read_lines_wrapper(args: dict) -> str:
    from core.workspace_engine import read_lines_tool
    return read_lines_tool(
        file_path=args.get("file_path", ""),
        start_line=int(args.get("start_line", 1)),
        end_line=int(args.get("end_line", 200)),
        workspace_root=_get_active_ws(),
    )


def patch_file_wrapper(args: dict) -> str:
    from core.workspace_engine import patch_file_tool
    fp = str(args.get("file_path", "")).strip()
    res = patch_file_tool(
        file_path=fp,
        target=str(args.get("target", "")),
        replacement=str(args.get("replacement", "")),
        workspace_root=_get_active_ws(),
    )
    append_ledger(f"PATCH_FILE: {fp}", "EXECUTADO", res[:220])
    return res


def write_project_file_wrapper(args: dict) -> str:
    from core.workspace_engine import write_project_file_tool
    fp = str(args.get("file_path", "")).strip()
    res = write_project_file_tool(
        file_path=fp,
        content=str(args.get("content", "")),
        workspace_root=_get_active_ws(),
    )
    append_ledger(f"WRITE_PROJECT_FILE: {fp}", "EXECUTADO", res[:220])
    return res


def browser_open_and_read_wrapper(args: dict) -> str:
    from core.browser_agent import browser_open_and_read
    url = str(args.get("url", "")).strip()
    wait_ms = int(args.get("wait_ms", 2000))
    shot = bool(args.get("take_screenshot", True))
    res = browser_open_and_read(url, wait_ms=wait_ms, take_screenshot=shot)
    append_ledger(f"BROWSER_OPEN: {url[:120]}", "EXECUTADO", res[:200])
    return res


def browser_interact_wrapper(args: dict) -> str:
    from core.browser_agent import browser_interact
    url = str(args.get("url", "")).strip()
    actions = args.get("actions", [])
    if isinstance(actions, str):
        try:
            actions = json.loads(actions)
        except Exception:
            actions = []
    res = browser_interact(url, actions=actions, take_screenshot=bool(args.get("take_screenshot", True)))
    append_ledger(f"BROWSER_INTERACT: {url[:120]}", "EXECUTADO", res[:200])
    return res


def see_my_screen_wrapper(args: dict = None) -> str:
    from core.vision_engine import see_my_screen
    args = args or {}
    q = str(args.get("question", "Analise detalhadamente o que está aparecendo na minha tela agora.")).strip()
    res = see_my_screen(question=q, cfg=load_config(), root_dir=CURRENT_ROOT)
    append_ledger("SCREEN_VISION_READ", "EXECUTADO", res[:200])
    return res


def run_parallel_subagents_wrapper(args: dict) -> str:
    from core.background_swarm import run_parallel_subagents
    tasks = args.get("tasks", [])
    if isinstance(tasks, str):
        tasks = [t.strip() for t in tasks.split("|") if t.strip()]
    res = run_parallel_subagents(tasks)
    append_ledger(f"PARALLEL_SWARM ({len(tasks)} tasks)", "EXECUTADO", res[:200])
    return res


def scheduler_manage_wrapper(args: dict = None) -> str:
    from core.background_swarm import scheduler
    args = args or {}
    action = str(args.get("action", "list")).strip().lower()
    if action == "list":
        jobs = scheduler.list_jobs()
        if not jobs:
            return "[AGENDADOR]: Nenhuma rotina cadastrada."
        lines = ["[AGENDADOR AUTÔNOMO // ROTINAS EM SEGUNDO PLANO]:"]
        for j in jobs:
            st = "ATIVO" if j.get("enabled") else "PAUSADO"
            lines.append(f"  - [{j['id']}] ({st} | a cada {j['interval_min']}m) {j['name']} -> {j.get('last_status', '')}")
        return "\n".join(lines)
    if action == "add":
        rec = scheduler.add_job(
            name=args.get("name", "Nova Rotina"),
            kind=args.get("kind", "agent_prompt"),
            payload=args.get("payload", ""),
            interval_min=int(args.get("interval_min", 60)),
            enabled=True,
        )
        return f"[AGENDADOR]: Rotina criada e ativada -> {rec['id']} ({rec['name']}, a cada {rec['interval_min']} min)."
    if action == "run_now":
        return scheduler.execute_job_now(str(args.get("job_id", "")))
    if action == "toggle":
        ok = scheduler.toggle_job(str(args.get("job_id", "")))
        return "[AGENDADOR]: Status alternado." if ok else "[AGENDADOR]: Job não encontrado."
    if action == "delete":
        ok = scheduler.delete_job(str(args.get("job_id", "")))
        return "[AGENDADOR]: Job removido." if ok else "[AGENDADOR]: Job não encontrado."
    return scheduler_manage_wrapper({"action": "list"})


def web_security_audit_wrapper(args: dict = None) -> str:
    from core.security_auditor import web_security_audit
    args = args or {}
    return web_security_audit(str(args.get("url", "")))


def code_security_audit_wrapper(args: dict = None) -> str:
    from core.security_auditor import code_security_audit
    args = args or {}
    cfg = load_config()
    default_ws = cfg.get("active_workspace", CURRENT_ROOT)
    return code_security_audit(str(args.get("path", "")), default_root=default_ws)


def smart_web_scrape_wrapper(args: dict = None) -> str:
    from core.security_auditor import smart_web_scrape
    args = args or {}
    return smart_web_scrape(
        url=str(args.get("url", "")),
        selector=str(args.get("selector", "")),
        mode=str(args.get("mode", "markdown")),
    )


def skills_manager_wrapper(args: dict = None) -> str:
    from core.skills_loader import skills_manager_action
    return skills_manager_action(args or {})


def repo_knowledge_graph_wrapper(args: dict = None) -> str:
    from core.code_graph import build_repo_knowledge_graph
    args = args or {}
    cfg = load_config()
    default_ws = cfg.get("active_workspace", CURRENT_ROOT)
    return build_repo_knowledge_graph(
        target_path=str(args.get("path", "")),
        focus=str(args.get("focus", "")),
        default_root=default_ws,
    )


def trigger_webhook_wrapper(args: dict = None) -> str:
    from core.webhook_bridge import trigger_webhook
    args = args or {}
    url = str(args.get("url", "")).strip()
    event = str(args.get("event", "oraculo_event")).strip()
    out = trigger_webhook(
        url=url,
        event=event,
        payload=args.get("payload"),
        method=str(args.get("method", "POST")),
        headers=args.get("headers") if isinstance(args.get("headers"), dict) else None,
    )
    try:
        log_to_ledger("TRIGGER_WEBHOOK", f"{event} -> {url[:120]}")
    except Exception:
        pass
    return out


def workspace_undo_wrapper(args: dict = None) -> str:
    from core.workspace_engine import workspace_undo_tool
    args = args or {}
    cfg = load_config()
    ws = cfg.get("active_workspace", CURRENT_ROOT)
    steps = int(args.get("steps", 1) or 1)
    return workspace_undo_tool(steps=steps, workspace_root=ws)


def opencode_delegate_wrapper(args: dict = None) -> str:
    from core.opencode_bridge import opencode_delegate
    args = args or {}
    cfg = load_config()
    ws = str(args.get("path", "")).strip() or cfg.get("active_workspace", CURRENT_ROOT)
    return opencode_delegate(
        task=str(args.get("task", "")),
        workspace_path=ws,
        default_root=CURRENT_ROOT,
        model=str(args.get("model", "")),
        agent=str(args.get("agent", "")),
    )


def find_folders_on_pc_wrapper(args: dict = None) -> str:
    from core.pc_storage_intel import find_folders_on_pc
    args = args or {}
    return find_folders_on_pc(
        query=str(args.get("query", "")),
        drives=str(args.get("drives", "C,D,F")),
    )


def inspect_game_mods_wrapper(args: dict = None) -> str:
    from core.pc_storage_intel import inspect_game_mods
    args = args or {}
    return inspect_game_mods(
        game_path=str(args.get("game_path", "")),
        game_name=str(args.get("game_name", "Cyberpunk 2077")),
        save_report=bool(args.get("save_report", True)),
    )


def top_folders_by_size_wrapper(args: dict = None) -> str:
    from core.pc_storage_intel import top_folders_by_size
    args = args or {}
    return top_folders_by_size(
        drive=str(args.get("drive", "C")),
        limit=int(args.get("limit", 12) or 12),
    )


# =====================================================================
# MANIFESTO COMPLETO DE FERRAMENTAS PARA O LLM (TOOL CALLING)
# =====================================================================

def get_base_manifest() -> list:
    return [
        {
            "type": "function",
            "function": {
                "name": "kali_cyberdeck_exec",
                "description": "Executa comandos de hacking, pentest e diagnóstico diretamente no Kali Linux (WSL2 root): nmap, whatweb, gobuster, sqlmap, arp-scan, dig, whois, traceroute, tcpdump, nc, python3.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string", "description": "Comando Linux para executar no Kali WSL (ex: 'nmap -sV localhost' ou 'whatweb http://example.com')."}
                    },
                    "required": ["command"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "network_recon",
                "description": "Executa varredura tática de rede/pentest no alvo. Modos: 'quick_scan', 'service_scan', 'stealth_scan', 'vuln_scan', 'web_recon', 'dns_whois', 'lan_discovery', 'traceroute'.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "target": {"type": "string", "description": "IP, domínio, URL ou localhost."},
                        "mode": {"type": "string", "description": "Modo de varredura: service_scan, quick_scan, stealth_scan, vuln_scan, web_recon, dns_whois, lan_discovery, traceroute."},
                    },
                    "required": ["target"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "run_shell_command",
                "description": "Executa comandos no PowerShell do Windows (ou roteia automaticamente ferramentas Linux para o Kali WSL).",
                "parameters": {
                    "type": "object",
                    "properties": {"command": {"type": "string", "description": "Comando PowerShell ou sistema."}},
                    "required": ["command"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "run_python_code",
                "description": "Executa scripts Python na Ghost Engine (Sandbox com validação AST e Auto-Cura).",
                "parameters": {
                    "type": "object",
                    "properties": {"code": {"type": "string", "description": "Código Python completo a ser executado."}},
                    "required": ["code"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "sovereign_web_search",
                "description": "Pesquisa informações em tempo real na web via DuckDuckGo (notícias, clima, CVEs, exploits, documentação).",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string", "description": "Termos de busca na web."}},
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "desktop_automation",
                "description": "Controla e automatiza o desktop Windows: screenshot, list_windows, open_app, clipboard_get, clipboard_set, type_text, hotkey, kill_process.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "Ação: screenshot, list_windows, open_app, clipboard_get, clipboard_set, type_text, hotkey, kill_process."},
                        "target": {"type": "string", "description": "Alvo opcional (nome do app, texto, combinação de teclas ou PID/processo)."},
                    },
                    "required": ["action"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_system_health",
                "description": "Verifica saúde completa do sistema (CPU, RAM, Disco, GPU, Kali Linux WSL) e grava na telemetria SQLite.",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "audit_cryptominers",
                "description": "Executa auditoria de segurança contra cryptominers, processos em Temp/AppData e portas abertas (LISTEN).",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "wifi_recon_scan",
                "description": "Varre interfaces e redes Wi-Fi próximas (BSSID, canal, sinal).",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "bluetooth_device_scan",
                "description": "Varre dispositivos Bluetooth pareados e próximos.",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "scaffold_iot_project",
                "description": "Gera um projeto completo de firmware ESP32/Arduino (PlatformIO) com telemetria serial.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "project_name": {"type": "string", "description": "Nome do projeto IoT."},
                        "board": {"type": "string", "description": "Placa PlatformIO (padrão: esp32dev)."},
                    },
                    "required": ["project_name"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "serial_bench_tool",
                "description": "Lista portas COM/UART ou lê/envia comandos seriais para ESP32 e equipamentos de bancada.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "'list' para listar portas COM, 'read' para ler/enviar dados."},
                        "port": {"type": "string", "description": "Porta serial (ex: COM3)."},
                        "baudrate": {"type": "integer", "description": "Baudrate (padrão 115200)."},
                        "send": {"type": "string", "description": "Comando opcional para enviar via serial."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "flipper_zero_arsenal",
                "description": "Lista, lê ou cria payloads BadUSB (.txt), Sub-GHz (.sub) e NFC (.nfc) para o Flipper Zero.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "'list', 'read', 'forge_badusb', 'forge_subghz'."},
                        "filename": {"type": "string", "description": "Nome do arquivo Flipper."},
                        "payload_command": {"type": "string", "description": "Comando PowerShell para injetar no BadUSB."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "store_core_memory",
                "description": "Salva um fato ou aprendizado na memória de longo prazo SQLite do Magus.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "fact": {"type": "string", "description": "Fato importante para lembrar."},
                        "category": {"type": "string", "description": "Categoria opcional (bancada, rede, operador, projeto)."},
                    },
                    "required": ["fact"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "search_core_memory",
                "description": "Consulta fatos gravados na memória de longo prazo SQLite.",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string", "description": "Termo de busca opcional."}},
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "create_new_skill",
                "description": "Forja e valida uma nova skill (.py) na pasta skills/ do Oráculo.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "skill_name": {"type": "string", "description": "Nome da skill sem extensão."},
                        "description": {"type": "string", "description": "Descrição do que a skill faz."},
                        "python_code": {"type": "string", "description": "Código Python da função execute()."},
                    },
                    "required": ["skill_name", "description", "python_code"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "write_file",
                "description": "Cria ou sobrescreve um arquivo de script, relatório ou configuração dentro da sandbox C:\\ORACULO.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Caminho relativo ou absoluto em C:\\ORACULO."},
                        "content": {"type": "string", "description": "Conteúdo do arquivo."},
                    },
                    "required": ["file_path", "content"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Lê o conteúdo de um arquivo em C:\\ORACULO.",
                "parameters": {
                    "type": "object",
                    "properties": {"file_path": {"type": "string", "description": "Caminho do arquivo."}},
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "rag_datasheets_vector",
                "description": "Busca em manuais técnicos, PDFs e documentações na pasta docs/.",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string", "description": "Consulta técnica."}},
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "task_manager",
                "description": "Gerencia o quadro de tarefas do operador (list, add, done, clear).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "list, add, done, clear"},
                        "task": {"type": "string", "description": "Descrição da nova tarefa (para add)."},
                        "id": {"type": "integer", "description": "ID da tarefa (para done)."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "read_own_dna",
                "description": "Inspeciona a própria arquitetura e funções do código-fonte do Oráculo/Magus.",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "disk_drives_status",
                "description": "Mostra o espaço livre, usado e total de TODAS as unidades de disco (C:, D:, F:, etc.).",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "disk_cache_scan",
                "description": "Escaneia e mede o tamanho exato dos caches seguros do Windows (TEMP, AMD, Stremio, pip/npm, Windows Update, Lixeira) com IDs de 1 a 8.",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "disk_cache_clean",
                "description": "Limpa SOMENTE os IDs de cache (1 a 8) explicitamente aprovados pelo Operador após o scan.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ids": {
                            "type": "array",
                            "items": {"type": "integer"},
                            "description": "Lista de IDs numéricos para limpar (ex: [1, 2, 3, 5]).",
                        }
                    },
                    "required": ["ids"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "disk_duplicates_scan",
                "description": "Detecta jogos/pastas grandes duplicadas entre C:, D: e F: e verifica o diretório do OLLAMA_MODELS.",
                "parameters": {"type": "object", "properties": {}},
            },
        },
        {
            "type": "function",
            "function": {
                "name": "organize_folder",
                "description": "Organiza arquivos soltos de uma pasta por categoria (Imagens, Videos, Documentos, Instaladores, Codigo). Use apply=false primeiro para preview.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "folder_path": {"type": "string", "description": "Caminho completo da pasta."},
                        "apply": {"type": "boolean", "description": "false = apenas preview (padrão), true = mover arquivos."},
                    },
                    "required": ["folder_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "git_quick_tool",
                "description": "Executa comandos Git rápidos (status, log, diff, commit) no repositório local.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "status, log, diff ou commit."},
                        "repo_path": {"type": "string", "description": "Caminho do repositório (padrão C:\\ORACULO)."},
                        "message": {"type": "string", "description": "Mensagem de commit (para action='commit')."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "inspect_binary_static",
                "description": "Análise estática defensiva de executáveis (.exe, .dll, .elf) ou firmwares: hashes MD5/SHA256, entropia, cabeçalhos PE, DLLs/APIs sensíveis e URLs/IPs.",
                "parameters": {
                    "type": "object",
                    "properties": {"file_path": {"type": "string", "description": "Caminho completo do arquivo binário/executável."}},
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "extract_binary_strings",
                "description": "Extrai strings legíveis de um executável ou firmware com filtro opcional.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Caminho do binário."},
                        "filter_term": {"type": "string", "description": "Termo opcional para filtrar strings (ex: http, password, COM)."},
                        "limit": {"type": "integer", "description": "Quantidade máxima de linhas (padrão 40)."},
                    },
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "firmware_binwalk_scan",
                "description": "Analisa assinaturas, sistemas de arquivos e partições embutidas em firmwares/binários usando file + binwalk no Kali Linux.",
                "parameters": {
                    "type": "object",
                    "properties": {"file_path": {"type": "string", "description": "Caminho do firmware ou binário."}},
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "run_software_factory",
                "description": "Fábrica de Software Autônoma: cria um projeto Python completo em projects/ com app_main.py, testes unitários (test_app.py) e loop de Auto-Cura até os testes passarem.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "idea": {"type": "string", "description": "Descrição clara do micro-software ou ferramenta a construir."},
                        "project_name": {"type": "string", "description": "Nome opcional da pasta do projeto."},
                        "use_cloud": {"type": "boolean", "description": "true para escalar para Camada 3 (@nuvem), false para rodar 100% local."},
                    },
                    "required": ["idea"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_youtube_video",
                "description": "Extrai título, canal, duração, descrição, capítulos, links GitHub/HuggingFace e legendas de um ou mais links do YouTube.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL(s) do YouTube para analisar."},
                        "save_note": {"type": "boolean", "description": "true para salvar a análise em docs/video_notes/."},
                    },
                    "required": ["url"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_dir",
                "description": "Lista a árvore de pastas e arquivos dentro do workspace ativo (ou caminho informado).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Subpasta relativa ou caminho absoluto (padrão '.')."},
                        "max_depth": {"type": "integer", "description": "Profundidade máxima (padrão 2)."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "find_files",
                "description": "Procura arquivos por nome ou padrão glob (ex: '*.py', '*router*') em todo o workspace ativo.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "pattern": {"type": "string", "description": "Padrão de nome/glob."},
                        "path": {"type": "string", "description": "Diretório base opcional."},
                    },
                    "required": ["pattern"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "grep_search",
                "description": "Busca texto ou regex em todos os arquivos de código do workspace ativo, retornando arquivo:linha.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Texto ou expressão regular a buscar."},
                        "path": {"type": "string", "description": "Subpasta ou arquivo opcional."},
                        "file_glob": {"type": "string", "description": "Filtro opcional de arquivo (ex: '*.py')."},
                    },
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "read_lines",
                "description": "Lê um arquivo de código com números de linha (ex: linhas 1 a 200) em qualquer projeto do workspace ativo.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Caminho relativo ao workspace ou absoluto."},
                        "start_line": {"type": "integer", "description": "Linha inicial (padrão 1)."},
                        "end_line": {"type": "integer", "description": "Linha final (padrão 200)."},
                    },
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "patch_file",
                "description": "Edição cirúrgica estilo Antigravity: substitui o bloco exato `target` por `replacement` em um arquivo existente e retorna o unified diff.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Caminho do arquivo."},
                        "target": {"type": "string", "description": "Bloco exato existente a ser substituído."},
                        "replacement": {"type": "string", "description": "Novo conteúdo que substitui `target`."},
                    },
                    "required": ["file_path", "target", "replacement"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "write_project_file",
                "description": "Cria ou sobrescreve um arquivo em qualquer pasta do workspace ativo (bloqueando pastas críticas do Windows).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Caminho relativo ao workspace ou absoluto."},
                        "content": {"type": "string", "description": "Conteúdo completo do arquivo."},
                    },
                    "required": ["file_path", "content"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "browser_open_and_read",
                "description": "Abre um site real com JavaScript usando Chrome/Playwright, extrai o texto renderizado, links interativos e salva screenshot.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL do site para abrir."},
                        "wait_ms": {"type": "integer", "description": "Tempo de espera em ms para JS carregar (padrão 2000)."},
                        "take_screenshot": {"type": "boolean", "description": "true para salvar screenshot PNG."},
                    },
                    "required": ["url"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "browser_interact",
                "description": "Abre um site real e executa ações sequenciais (click, fill, press, scroll, wait) retornando o estado final da página.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL inicial."},
                        "actions": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "Lista de ações: {type: 'fill'|'click'|'press'|'wait'|'scroll', selector, value, ms}.",
                        },
                    },
                    "required": ["url", "actions"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "see_my_screen",
                "description": "Captura a tela do operador e analisa visualmente o que está aberto usando Gemini Vision ou modelo VLM local.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {"type": "string", "description": "O que observar ou responder sobre a tela atual."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "run_parallel_subagents",
                "description": "Lança até 4 subagentes especialistas em paralelo para resolver subtarefas independentes ao mesmo tempo e consolida tudo.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "tasks": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Lista de 2 a 4 subtarefas independentes.",
                        }
                    },
                    "required": ["tasks"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "scheduler_manage",
                "description": "Gerencia rotinas autônomas agendadas em segundo plano (list, add, run_now, toggle, delete).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "list, add, run_now, toggle ou delete."},
                        "job_id": {"type": "string", "description": "ID da rotina (para run_now/toggle/delete)."},
                        "name": {"type": "string", "description": "Nome da nova rotina."},
                        "kind": {"type": "string", "description": "disk_check, security_audit, kali_cmd ou agent_prompt."},
                        "payload": {"type": "string", "description": "Prompt ou comando da rotina."},
                        "interval_min": {"type": "integer", "description": "Intervalo em minutos (padrão 60)."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "web_security_audit",
                "description": "Audita defensivamente cabeçalhos HTTP, HTTPS/HSTS, CSP, Clickjacking, CORS e Cookies de uma URL (estilo Cloudflare/OWASP) com nota A+ a F.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL alvo para auditoria defensiva (ex: https://seusite.com)."},
                    },
                    "required": ["url"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "code_security_audit",
                "description": "Executa varredura estática de segurança (SAST estilo Cloudflare) no código do workspace para achar segredos hardcoded, SQLi, eval/exec, shell=True e CORS inseguro.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Caminho de pasta ou arquivo (vazio = workspace ativo inteiro)."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "smart_web_scrape",
                "description": "Extrator web estruturado stealth (Scrapling/BeautifulSoup4): retorna texto limpo em Markdown, lista de links ou elementos por seletor CSS.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL da página a extrair."},
                        "selector": {"type": "string", "description": "Seletor CSS opcional (ex: 'h2, .price')."},
                        "mode": {"type": "string", "description": "markdown (padrão) ou links."},
                    },
                    "required": ["url"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "skills_manager",
                "description": "Gerencia skills padrão SKILL.md (GitHub/Claude/Antigravity) e .py em skills/ com Gatekeeper SAST automático (list, read, audit, install).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "description": "list, read, audit ou install."},
                        "skill_name": {"type": "string", "description": "Nome da skill (para read, audit ou install)."},
                        "url": {"type": "string", "description": "URL HTTPS ou GitHub do SKILL.md (para action='install')."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "repo_knowledge_graph",
                "description": "Gera o Grafo de Conhecimento arquitetural (estilo Graphify) de um repositório: hubs, classes, funções, dependências internas e diagrama Mermaid.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Diretório do projeto (vazio = workspace ativo)."},
                        "focus": {"type": "string", "description": "Filtro opcional de módulo para focar vizinhança (ex: 'llm_backends')."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "trigger_webhook",
                "description": "Dispara webhook HTTP JSON para n8n, Zapier, Make, Discord, Slack ou APIs externas/locais com guarda de privacidade Sentry e log no Ledger.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL do webhook destino."},
                        "event": {"type": "string", "description": "Nome do evento (ex: 'alerta_disco', 'deploy_ok')."},
                        "payload": {"type": "string", "description": "Mensagem ou objeto JSON com os dados a enviar."},
                        "method": {"type": "string", "description": "POST (padrão), PUT, PATCH ou GET."},
                    },
                    "required": ["url"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "workspace_undo",
                "description": "Desfaz as últimas N edições feitas via patch_file ou write_project_file no workspace ativo (rollback automático via .oraculo_undo).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "steps": {"type": "integer", "description": "Quantidade de edições para desfazer (padrão: 1)."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "opencode_delegate",
                "description": "Delega uma tarefa de programação ou refatoração pesada para o OpenCode CLI instalado no host (`opencode run`) no workspace ativo.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task": {"type": "string", "description": "Descrição completa da tarefa de código para o OpenCode executar."},
                        "path": {"type": "string", "description": "Pasta do projeto (vazio = workspace ativo)."},
                        "model": {"type": "string", "description": "Modelo opcional (ex: ollama/qwen3:8b)."},
                        "agent": {"type": "string", "description": "Agente opcional do OpenCode (ex: plan ou build)."},
                    },
                    "required": ["task"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "find_folders_on_pc",
                "description": "Localiza jogos, instaladores ou pastas nos discos reais do PC (C:, D:, F:) e calcula o tamanho exato em GB (somente leitura).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Um ou mais termos separados por vírgula (ex: 'cyberpunk, gta')."},
                        "drives": {"type": "string", "description": "Discos a varrer (padrão: 'C,D,F')."},
                    },
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "inspect_game_mods",
                "description": "Lista todos os mods instalados em um jogo (ex: Cyberpunk 2077 — archive/pc/mod, r6/scripts, r6/tweaks, red4ext, CET) e salva um relatório Markdown permanente em docs/ sem apagar nada.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "game_path": {"type": "string", "description": "Caminho completo da pasta do jogo (opcional; se vazio, busca automaticamente)."},
                        "game_name": {"type": "string", "description": "Nome do jogo (ex: 'Cyberpunk 2077')."},
                        "save_report": {"type": "boolean", "description": "Se true (padrão), salva a lista de mods em C:\\ORACULO\\docs\\."},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "top_folders_by_size",
                "description": "Lista as maiores pastas e jogos de um disco (C, D ou F) em GB para planejar liberação de espaço.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "drive": {"type": "string", "description": "Letra do disco (C, D ou F)."},
                        "limit": {"type": "integer", "description": "Quantidade máxima de itens (padrão: 12)."},
                    },
                },
            },
        },
    ]


def get_manifest_for_tools(allowed_names: list[str] | None = None) -> list:
    full = get_base_manifest()
    if not allowed_names:
        return full
    allowed_set = set(allowed_names)
    filtered = [t for t in full if t.get("function", {}).get("name") in allowed_set]
    return filtered or full


TOOL_DISPATCHER = {
    "kali_cyberdeck_exec": kali_cyberdeck_exec,
    "network_recon": network_recon,
    "run_shell_command": run_shell_command,
    "run_python_code": run_python_code,
    "sovereign_web_search": sovereign_web_search,
    "desktop_automation": desktop_automation,
    "local_vision": local_vision,
    "get_system_health": get_system_health,
    "audit_cryptominers": audit_cryptominers,
    "wifi_recon_scan": wifi_recon_scan,
    "bluetooth_device_scan": bluetooth_device_scan,
    "scaffold_iot_project": scaffold_iot_project,
    "serial_bench_tool": serial_bench_tool,
    "serial_monitor": serial_bench_tool,
    "flipper_zero_arsenal": flipper_zero_arsenal,
    "store_core_memory": store_core_memory,
    "search_core_memory": search_core_memory,
    "create_new_skill": create_new_skill,
    "write_file": write_sandbox_file,
    "read_file": read_sandbox_file,
    "rag_datasheets_vector": rag_datasheets_vector,
    "task_manager": task_manager,
    "read_own_dna": read_own_dna,
    "sqlite_logger": sqlite_logger,
    "audio_synthesizer": audio_synthesizer,
    "listen_microphone": listen_microphone,
    "disk_drives_status": disk_drives_status,
    "disk_cache_scan": disk_cache_scan,
    "disk_cache_clean": disk_cache_clean,
    "disk_duplicates_scan": disk_duplicates_scan,
    "organize_folder": organize_folder_tool,
    "git_quick_tool": git_quick_tool_wrapper,
    "inspect_binary_static": inspect_binary_static_tool,
    "extract_binary_strings": extract_binary_strings_tool,
    "firmware_binwalk_scan": firmware_binwalk_scan_tool,
    "run_software_factory": run_software_factory_tool,
    "analyze_youtube_video": analyze_youtube_video_tool,
    "list_dir": list_dir_wrapper,
    "find_files": find_files_wrapper,
    "grep_search": grep_search_wrapper,
    "read_lines": read_lines_wrapper,
    "patch_file": patch_file_wrapper,
    "write_project_file": write_project_file_wrapper,
    "browser_open_and_read": browser_open_and_read_wrapper,
    "browser_interact": browser_interact_wrapper,
    "see_my_screen": see_my_screen_wrapper,
    "run_parallel_subagents": run_parallel_subagents_wrapper,
    "scheduler_manage": scheduler_manage_wrapper,
    "web_security_audit": web_security_audit_wrapper,
    "code_security_audit": code_security_audit_wrapper,
    "smart_web_scrape": smart_web_scrape_wrapper,
    "skills_manager": skills_manager_wrapper,
    "repo_knowledge_graph": repo_knowledge_graph_wrapper,
    "trigger_webhook": trigger_webhook_wrapper,
    "workspace_undo": workspace_undo_wrapper,
    "opencode_delegate": opencode_delegate_wrapper,
    "find_folders_on_pc": find_folders_on_pc_wrapper,
    "inspect_game_mods": inspect_game_mods_wrapper,
    "top_folders_by_size": top_folders_by_size_wrapper,
}


def execute_tool_call(tc: dict, verbose: bool = True) -> str:
    fn_block = tc.get("function", {})
    fn_name = fn_block.get("name", "")
    raw_args = fn_block.get("arguments", {})
    if isinstance(raw_args, str):
        try:
            args = json.loads(raw_args) if raw_args.strip() else {}
        except Exception:
            args = {"command": raw_args}
    elif isinstance(raw_args, dict):
        args = raw_args
    else:
        args = {}

    if verbose:
        print(f"\n\033[94m[CYBERDECK TOOL // {fn_name}]:\033[32m {json.dumps(args, ensure_ascii=False)}\033[0m")

    # 1. Verifica no dispatcher principal
    if fn_name in TOOL_DISPATCHER:
        try:
            return str(TOOL_DISPATCHER[fn_name](args))
        except Exception as e:
            return f"[ERRO NA FERRAMENTA {fn_name}]: {e}"

    # 2. Verifica se é uma skill dinâmica em ./skills/<fn_name>.py
    skill_path = os.path.join(SKILLS_DIR, f"{fn_name}.py")
    if os.path.exists(skill_path):
        try:
            spec = importlib.util.spec_from_file_location(fn_name, skill_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "execute"):
                sig = inspect.signature(mod.execute)
                return str(mod.execute(**args) if len(sig.parameters) > 0 else mod.execute())
            if hasattr(mod, "run"):
                return str(mod.run(args))
        except Exception as e:
            return f"[ERRO SKILL DINÂMICA {fn_name}]: {e}"

    return f"[ERRO]: Ferramenta '{fn_name}' não reconhecida pelo núcleo."


# =====================================================================
# ORQUESTRADOR MULTI-AGENTE & MOTOR DE CONVERSA SOBERANO
# =====================================================================

def get_dynamic_system_directive() -> str:
    cfg = load_config()
    op = cfg.get("operator", "Rafael")
    base = (
        f"Você é o ORÁCULO (Magus Technomancer), o assistente pessoal de IA local do {op} rodando no PC dele.\n"
        f"ESTILO DE CONVERSA:\n"
        f"- Fale em português do Brasil de forma NATURAL, inteligente, direta e descontraída — como um parceiro técnico humano de confiança.\n"
        f"- PROIBIDO falar como robô de ficção científica (NUNCA escreva '[SYSTEM STATUS]', '[WORKSPACE ROOT]', 'Operador RAFAEL, sistema calibrado' ou listas de hardware não pedidas).\n"
        f"- Em saudações simples (ex: 'oi', 'olá', 'tudo bem'), responda curto e natural em 1 ou 2 frases.\n"
        f"USO DE FERRAMENTAS:\n"
        f"- Quando o usuário pedir uma ação real (ver discos, saúde do PC, editar código, Kali/Nmap, buscar na web, abrir site, ver tela, ESP32, etc.), execute a ferramenta certa via tool_call — nunca invente saídas.\n"
        f"- Cite números e resultados reais retornados pelas ferramentas, sem imprimir blocos JSON crus de tool_calls."
    )
    base += get_memories_context()
    try:
        from core.skills_loader import get_skills_catalog_prompt
        md_cat = get_skills_catalog_prompt(SKILLS_DIR)
        if md_cat:
            base += f"\n\n[SKILLS SKILL.MD]:\n{md_cat}"
    except Exception:
        pass
    return base


def get_available_ollama_models() -> list:
    try:
        res = requests.get(OLLAMA_TAGS_URL, timeout=3)
        if res.status_code == 200:
            models = [m["name"] for m in res.json().get("models", [])]
            if models:
                return models
    except Exception:
        pass
    return list(dict.fromkeys([DEFAULT_EXECUTOR_MODEL, DEFAULT_FAST_MODEL]))


def select_best_installed_model(role: str, avail: list, cfg: dict) -> str:
    """
    Auto-escalonamento por Tier de Hardware:
    Se no futuro o operador instalar modelos maiores (14B, 32B, 70B) após upgrade de GPU/RAM,
    o Oráculo detecta e promove automaticamente o modelo mais forte instalado no Ollama.
    """
    if not avail:
        return DEFAULT_EXECUTOR_MODEL

    role_tiers = {
        "executor": [
            "qwen2.5-coder:32b", "qwen3-coder:30b", "qwen3:32b", "qwen2.5-coder:14b", "qwen3:14b",
            cfg.get("local_model", DEFAULT_EXECUTOR_MODEL),
            "qwen3.5:9b", "qwen3:8b", "qwen2.5-coder:7b", "hermes3:8b", "qwen2.5:7b"
        ],
        "auditor": [
            "deepseek-r1:70b", "deepseek-r1:32b", "qwen3:32b", "deepseek-r1:14b", "qwen3:14b",
            cfg.get("auditor_model", DEFAULT_AUDITOR_MODEL),
            "qwen3.5:9b", "qwen3:8b", "deepseek-r1:8b", "qwen2.5-coder:7b"
        ],
        "oracle": [
            "llama3.3:70b", "qwen3:32b", "hermes3:70b", "qwen3:14b",
            cfg.get("oracle_model", DEFAULT_ORACLE_MODEL),
            "qwen3.5:9b", "qwen3:8b", "hermes3:8b", "qwen2.5-coder:7b", "llama3.1:latest"
        ],
    }
    candidates = role_tiers.get(role, role_tiers["executor"])
    for cand in candidates:
        if cand in avail:
            return cand
    return avail[0]


def orchestrate_intent(user_input: str) -> tuple:
    """
    Seleciona o agente do enxame mais adequado para a diretiva:
    Retorna (mode, model_name, agent_badge)
    """
    text = user_input.lower().strip()
    cfg = load_config()
    avail = get_available_ollama_models()

    # 1. Busca Web / Tempo Real -> Pré-busca Soberana DDGS + Síntese pelo Agente Local
    web_triggers = [
        "clima", "previsão do tempo", "temperatura hoje", "notícias", "noticias",
        "manchetes", "pesquise na web", "busque na web", "cotação", "cve-"
    ]
    if any(t in text for t in web_triggers):
        return "web_augmented", select_best_installed_model("oracle", avail, cfg), "AGENTE SOBERANO WEB (DDGS + MAGUS)"

    # 2. Pentest, Kali, Redes, Código, Automação, Hardware -> Executor Qwen Coder
    exec_triggers = [
        "nmap", "kali", "wsl", "scan", "varredura", "porta", "rede", "wifi", "wi-fi",
        "bluetooth", "exploit", "whatweb", "gobuster", "sqlmap", "whois", "dig",
        "script", "python", "código", "codigo", "esp32", "serial", "flipper", "badusb",
        "ram", "cpu", "processo", "cryptominer", "auditoria", "screenshot", "print",
        "arquivo", "skill", "tarefa", "memória", "memoria", "grave", "lembre", "execute",
        "rode", "comando", "powershell", "terminal"
    ]
    if any(t in text for t in exec_triggers):
        return "local_tool", select_best_installed_model("executor", avail, cfg), "EXECUTOR CYBERDECK (QWEN-CODER)"

    # 3. Análise lógica profunda / Arquitetura Pura (sem execução imediata)
    deep_triggers = ["explique detalhadamente", "arquitetura teórica", "filosofia", "raciocínio lógico"]
    if any(t in text for t in deep_triggers):
        return "local_deep", select_best_installed_model("auditor", avail, cfg), "AUDITOR LÓGICO (DEEPSEEK-R1)"

    # 4. Conversa e Orquestração Geral -> Executor/Oráculo com suporte a Tools
    return "local_tool", select_best_installed_model("executor", avail, cfg), "NÚCLEO MAGUS (QWEN-CODER)"


def clean_model_output(text: str) -> str:
    if not text:
        return ""
    # Remove tags <think>...</think> do DeepSeek R1 caso presentes
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"<tool_call>.*?</tool_call>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    return cleaned.strip()


def extract_fallback_tool_calls(content: str) -> list:
    """Caso o modelo emita <tool_call>{...}</tool_call>, bloco markdown ou JSON puro no texto em vez do campo tool_calls."""
    extracted = []
    if not content:
        return extracted

    # 1. Tags <tool_call>{...}</tool_call>
    for match in re.finditer(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", content, re.DOTALL | re.IGNORECASE):
        try:
            tc_data = json.loads(match.group(1))
            if "name" in tc_data:
                extracted.append({
                    "id": "call_xml",
                    "type": "function",
                    "function": {"name": tc_data["name"], "arguments": tc_data.get("arguments", tc_data.get("parameters", {}))}
                })
        except Exception:
            pass

    # 2. Blocos ```json { ... } ```
    if not extracted:
        for match in re.finditer(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL | re.IGNORECASE):
            try:
                tc_data = json.loads(match.group(1))
                if tc_data.get("name") in TOOL_DISPATCHER:
                    extracted.append({
                        "id": "call_md",
                        "type": "function",
                        "function": {"name": tc_data["name"], "arguments": tc_data.get("arguments", tc_data.get("parameters", {}))}
                    })
            except Exception:
                pass

    # 3. JSON puro no corpo do texto (ex: qwen2.5-coder emitindo {"name": "...", "arguments": {...}})
    if not extracted:
        stripped = content.strip()
        if stripped.startswith("{") and stripped.endswith("}"):
            try:
                tc_data = json.loads(stripped)
                if isinstance(tc_data, dict) and tc_data.get("name") in TOOL_DISPATCHER:
                    extracted.append({
                        "id": "call_raw_json",
                        "type": "function",
                        "function": {"name": tc_data["name"], "arguments": tc_data.get("arguments", tc_data.get("parameters", {}))}
                    })
            except Exception:
                pass

    # 4. JSON embutido no meio do texto
    if not extracted and '"name"' in content:
        decoder = json.JSONDecoder()
        idx = 0
        while idx < len(content):
            brace = content.find("{", idx)
            if brace == -1:
                break
            try:
                obj, end_idx = decoder.raw_decode(content, brace)
                if isinstance(obj, dict) and obj.get("name") in TOOL_DISPATCHER:
                    extracted.append({
                        "id": "call_embedded_json",
                        "type": "function",
                        "function": {"name": obj["name"], "arguments": obj.get("arguments", obj.get("parameters", {}))}
                    })
                    idx = end_idx
                    continue
            except Exception:
                pass
            idx = brace + 1

    return extracted


def query_magus_swarm(history: list, user_input: str, verbose: bool = True, max_steps: int = 4) -> dict:
    """
    Motor Agêntico de 3 Camadas do Enxame Magus:
    - Camada 1 (Custo $0, sem LLM): Roteia para o Especialista (@sysadmin, @cyber, @coder, @pesquisador)
      e dispara Fast-Path determinístico quando aplicável.
    - Camada 2 (Local 100% Gratuito): Passa APENAS as ferramentas focadas do Especialista para o
      backend híbrido (Ollama ou llama-server/llama.cpp) com auto-scaling de modelos.
    - Loop ReAct Multi-Step autônomo até max_steps.
    """
    from core.llm_backends import chat_completion_unified, should_use_deep_thinking
    from core.specialists import route_to_specialist

    cfg = load_config()
    avail = get_available_ollama_models()
    specialist = route_to_specialist(user_input)
    force_cloud_backend = False

    if specialist is not None:
        # 1. CAMADA 1 FAST-PATH (Custo $0, execução determinística instantânea sem chamar LLM)
        if specialist.fast_path is not None:
            fast_res = specialist.fast_path(user_input)
            if fast_res:
                return {
                    "agent": f"{specialist.badge} [CAMADA 1 // ZERO-LLM]",
                    "model": "determinístico",
                    "content": fast_res,
                    "tool_outputs": [("fast_path", fast_res)],
                }

        agent_name = specialist.badge
        if specialist.model_role == "cloud":
            force_cloud_backend = True
            selected_model = cfg.get("cloud_model", "auto")
        else:
            selected_model = select_best_installed_model(specialist.model_role, avail, cfg)
        active_manifest = get_manifest_for_tools(specialist.allowed_tools)
        do_web_presearch = specialist.use_web_presearch and any(
            t in user_input.lower()
            for t in ["clima", "tempo hoje", "notícia", "noticia", "manchete", "cotação", "cotacao", "cve-", "pesquise", "busque"]
        )
    else:
        mode, selected_model, agent_name = orchestrate_intent(user_input)
        active_manifest = get_base_manifest()
        do_web_presearch = (mode == "web_augmented")

    working_hist = list(history)
    if specialist is not None and specialist.instructions:
        working_hist.append({
            "role": "system",
            "content": f"[ESPECIALISTA ATIVO: @{specialist.id}]\n{specialist.instructions}"
        })

    tool_outputs = []
    # Pré-extração automática de vídeos do YouTube (garante 100% de precisão mesmo em modelos 7B/8B!)
    from core.video_analyst import extract_youtube_urls
    yt_urls = extract_youtube_urls(user_input)
    if yt_urls:
        yt_data = analyze_youtube_video_tool({"url": " ".join(yt_urls), "save_note": True})
        tool_outputs.append(("analyze_youtube_video", yt_data))
        working_hist.append({
            "role": "system",
            "content": (
                f"[DADOS REAIS EXTRAÍDOS DO(S) VÍDEO(S) DO YOUTUBE — NÃO CHAME analyze_youtube_video NOVAMENTE]:\n"
                f"{yt_data}\n\n"
                f"Agora faça uma análise técnica clara, direta e útil em português do Brasil para o Operador Rafael "
                f"(avaliando também compatibilidade com Ryzen 5 5500 + RX 6600 8GB VRAM + 16GB RAM e integração com o ORÁCULO)."
            ),
        })
        active_manifest = None  # evita chamada duplicada e acelera a síntese final!

    if do_web_presearch and not yt_urls:
        web_data = sovereign_web_search(user_input)
        tool_outputs.append(("sovereign_web_search", web_data))
        working_hist.append({
            "role": "system",
            "content": f"[DADOS EM TEMPO REAL OBTIDOS DA WEB PARA RESPONDER AO OPERADOR]:\n{web_data}\nUse esses fatos para responder em português de forma direta."
        })

    backend_pref = "cloud" if force_cloud_backend else cfg.get("llm_backend", "auto")
    llama_url = cfg.get("llama_server_url", "http://localhost:8080")
    cloud_url = cfg.get("cloud_url", "http://127.0.0.1:31415/v1")
    cloud_key = cfg.get("cloud_api_key", "")
    cloud_model = cfg.get("cloud_model", "auto")
    use_deep_think = should_use_deep_thinking(user_input, cfg.get("thinking_mode", "auto"))
    active_backend_label = backend_pref

    step = 0
    seen_calls = set()
    written_files = set()
    final_text = ""

    while step < max_steps:
        step += 1
        try:
            resp = chat_completion_unified(
                messages=working_hist,
                model=selected_model,
                tools=active_manifest,
                backend=backend_pref,
                ollama_url=OLLAMA_BASE_URL,
                llama_server_url=llama_url,
                cloud_url=cloud_url,
                cloud_api_key=cloud_key,
                cloud_model=cloud_model,
                think=use_deep_think,
                max_tokens=1536,
                timeout=120,
            )
            selected_model = resp.get("model", selected_model)
            active_backend_label = resp.get("backend", backend_pref)
            tcs = resp.get("tool_calls", []) or []
            raw_content = resp.get("content", "") or ""
        except Exception as e:
            if backend_pref == "cloud":
                hint = (
                    f"[CAMADA 3 @NUVEM INDISPONÍVEL ({cloud_url})]: {e}\n\n"
                    f"Como configurar a Camada 3:\n"
                    f"  1) FreeLLMAPI / EasyCLI local: inicie o proxy local em `cloud_url`.\n"
                    f"  2) NVIDIA NIM / OpenRouter: informe o preset e a API Key em Configurações.\n"
                    f"  3) Ou Google Colab 96GB: aponte `cloud_url` para o túnel do seu Colab."
                )
                return {"agent": agent_name, "model": selected_model, "content": hint, "tool_outputs": tool_outputs}
            return {
                "agent": agent_name,
                "model": selected_model,
                "content": f"[Erro de comunicação com o motor local ({backend_pref})]: {e}",
                "tool_outputs": tool_outputs,
            }

        if not tcs and raw_content:
            tcs = extract_fallback_tool_calls(raw_content)

        if not tcs:
            final_text = clean_model_output(raw_content)
            break

        # Detecta se o modelo tentou chamar coleta + write_file juntos antes de ter os dados reais
        call_names = [tc.get("function", {}).get("name", "") for tc in tcs]
        has_gather = any(
            n in {
                "get_system_health", "kali_cyberdeck_exec", "network_recon", "sovereign_web_search",
                "read_file", "audit_cryptominers", "wifi_recon_scan", "disk_drives_status",
                "disk_cache_scan", "disk_duplicates_scan"
            }
            for n in call_names
        )
        defer_write = has_gather and ("write_file" in call_names)

        normalized_tcs = []
        for tc in tcs:
            fn = tc.get("function", {})
            fn_name = fn.get("name", "")
            args_val = fn.get("arguments", {})
            if isinstance(args_val, str):
                try:
                    args_val = json.loads(args_val) if args_val.strip() else {}
                except Exception:
                    args_val = {"command": args_val}

            if defer_write and fn_name == "write_file":
                continue

            if fn_name == "write_file":
                fpath_norm = os.path.normpath(str(args_val.get("file_path", ""))).lower()
                content_str = str(args_val.get("content", ""))
                if fpath_norm in written_files or "arquivo gravado com sucesso" in content_str.lower():
                    continue

            sig_key = f"{fn_name}::{json.dumps(args_val, sort_keys=True, ensure_ascii=False)}"
            if sig_key in seen_calls:
                continue
            seen_calls.add(sig_key)
            normalized_tcs.append({
                "function": {
                    "name": fn_name,
                    "arguments": args_val,
                }
            })

        if not normalized_tcs:
            final_text = clean_model_output(raw_content)
            break

        working_hist.append({
            "role": "assistant",
            "content": "",
            "tool_calls": normalized_tcs,
        })

        for tc in normalized_tcs:
            out_str = execute_tool_call(tc, verbose=verbose)
            t_name = tc["function"]["name"]
            if t_name == "write_file" and "[IO]: Arquivo gravado" in out_str:
                fpath_norm = os.path.normpath(str(tc["function"]["arguments"].get("file_path", ""))).lower()
                written_files.add(fpath_norm)
            tool_outputs.append((t_name, out_str))
            working_hist.append({
                "role": "tool",
                "content": str(out_str),
                "name": t_name,
            })

        if defer_write:
            working_hist.append({
                "role": "system",
                "content": "Os dados reais foram coletados acima. Agora grave o arquivo solicitado com esses dados verdadeiros usando write_file."
            })
        elif written_files:
            working_hist.append({
                "role": "system",
                "content": "Todas as ações e gravações foram concluídas com sucesso. Apresente agora o resumo final conciso em português para o Operador, sem chamar novas ferramentas."
            })
            break

    if not final_text and tool_outputs:
        try:
            resp_final = chat_completion_unified(
                messages=working_hist,
                model=selected_model,
                tools=None,
                backend=backend_pref,
                ollama_url=OLLAMA_BASE_URL,
                llama_server_url=llama_url,
                cloud_url=cloud_url,
                cloud_api_key=cloud_key,
                cloud_model=cloud_model,
                think=False,
                max_tokens=1536,
                timeout=120,
            )
            final_text = clean_model_output(resp_final.get("content", ""))
        except Exception:
            pass

    if not final_text and tool_outputs:
        final_text = "\n\n".join([f"**[{n}]**:\n{o}" for n, o in tool_outputs])

    return {
        "agent": f"{agent_name} ({active_backend_label})",
        "model": selected_model,
        "content": final_text or "[Operação concluída.]",
        "tool_outputs": tool_outputs,
    }

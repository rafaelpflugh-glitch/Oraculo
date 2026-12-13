# -*- coding: utf-8 -*-
"""
Agente Especialista: CYBER / KALI HACKER (@cyber)
Opera o arsenal real no Kali Linux WSL2 (root), reconhecimento de rede, Wi-Fi, Bluetooth e Flipper Zero.
"""

from core.specialists.base import SpecialistAgent

AGENT = SpecialistAgent(
    id="cyber",
    badge="AGENTE CYBER // KALI LINUX & PENTEST",
    description="Executa reconhecimento de rede (Nmap, WhatWeb, Gobuster, SQLMap, DNS/WHOIS), Kali Linux root, Wi-Fi, Bluetooth e Flipper Zero.",
    model_role="executor",
    triggers=[
        "kali", "nmap", "scan", "varredura", "porta", "portas", "pentest", "hack",
        "hacking", "whatweb", "gobuster", "sqlmap", "whois", "dig", "traceroute",
        "arp", "lan", "wifi", "wi-fi", "bssid", "bluetooth", "flipper", "badusb",
        "subghz", "sub-ghz", "nfc", "exploit", "vulnerabilidade", "tcpdump", "wsl",
        "auditoria", "sast", "cloudflare", "owasp", "csp", "hsts", "cors", "headers"
    ],
    allowed_tools=[
        "kali_cyberdeck_exec",
        "network_recon",
        "web_security_audit",
        "code_security_audit",
        "skills_manager",
        "wifi_recon_scan",
        "bluetooth_device_scan",
        "flipper_zero_arsenal",
        "audit_cryptominers",
        "write_file",
        "run_shell_command",
    ],
    instructions=(
        "Você é o Agente Cyber / Kali Linux do ORÁCULO. Você opera ferramentas reais dentro do Kali Linux WSL2 (root) "
        "e o arsenal de rádio/hardware (Wi-Fi, Bluetooth, Flipper Zero). "
        "Sempre execute a ferramenta real para coletar dados concretos — nunca simule saídas de Nmap ou Kali."
    ),
)

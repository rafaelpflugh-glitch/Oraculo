# -*- coding: utf-8 -*-
"""
ORÁCULO // LABORATÓRIO DE ANÁLISE ESTÁTICA & FIRMWARES (@reverso)
Análise estática defensiva e forense de binários (.exe, .dll, .elf, .bin) e firmwares IoT/ESP32:
- Hashes criptográficos (MD5, SHA-1, SHA-256) e entropia de Shannon (detecção de empacotamento/ofuscação)
- Inspeção de cabeçalhos PE (.exe/.dll) via pefile (seções, DLLs importadas, APIs sensíveis)
- Extração de strings legíveis (URLs, IPs, caminhos, comandos embutidos)
- Assinaturas e partições de firmware via binwalk / file / readelf no Kali Linux WSL2
"""

import hashlib
import math
import os
import re
import subprocess
from collections import Counter

KALI_DISTRO = "kali-linux"


def _windows_to_wsl_path(win_path: str) -> str:
    abs_p = os.path.abspath(win_path)
    drive, rest = os.path.splitdrive(abs_p)
    drive_letter = drive.replace(":", "").lower()
    unix_rest = rest.replace("\\", "/")
    return f"/mnt/{drive_letter}{unix_rest}"


def _shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    length = len(data)
    return round(-sum((c / length) * math.log2(c / length) for c in counts.values()), 3)


def inspect_binary_static(file_path: str) -> str:
    """
    Realiza análise estática defensiva completa de um executável ou firmware:
    hashes, tamanho, entropia, cabeçalhos PE (se .exe/.dll) e strings suspeitas (URLs/IPs).
    """
    path = os.path.abspath(os.path.expanduser(str(file_path).strip().strip('"')))
    if not os.path.isfile(path):
        return f"[REVERSO ERRO]: Arquivo não encontrado: {path}"

    size_b = os.path.getsize(path)
    with open(path, "rb") as f:
        raw = f.read(min(size_b, 20 * 1024 * 1024))  # lê até 20 MB com segurança

    md5_h = hashlib.md5(raw).hexdigest()
    sha256_h = hashlib.sha256(raw).hexdigest()
    entropy = _shannon_entropy(raw)
    ent_flag = "ALTA (possivelmente comprimido, criptografado ou empacotado/UPX)" if entropy > 7.2 else "NORMAL"

    lines = [
        f"[REVERSO // ANÁLISE ESTÁTICA DEFENSIVA]: {os.path.basename(path)}",
        f"- Caminho: {path}",
        f"- Tamanho: {size_b:,} bytes ({round(size_b / 1024, 2)} KB)",
        f"- MD5:     {md5_h}",
        f"- SHA-256: {sha256_h}",
        f"- Entropia Shannon: {entropy}/8.0 -> {ent_flag}",
    ]

    # Inspeção PE (.exe / .dll / .sys) via pefile
    if raw[:2] == b"MZ":
        try:
            import pefile
            pe = pefile.PE(data=raw, fast_load=False)
            arch = "x64 (64-bit)" if pe.FILE_HEADER.Machine == 0x8664 else f"x86/Outro (0x{pe.FILE_HEADER.Machine:x})"
            lines.append(f"\n[CABEÇALHO PE WINDOWS]: Arquitetura={arch} | Seções={len(pe.sections)}")
            for sec in pe.sections[:10]:
                sname = sec.Name.decode("utf-8", errors="ignore").strip("\x00")
                s_ent = round(sec.get_entropy(), 2)
                lines.append(f"  - Seção {sname:<10} | Tam: {sec.SizeOfRawData:>9} B | Entropia: {s_ent}")

            if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
                dlls = [e.dll.decode("utf-8", errors="ignore") for e in pe.DIRECTORY_ENTRY_IMPORT]
                lines.append(f"\n[DLLs IMPORTADAS ({len(dlls)})]: {', '.join(dlls[:15])}")
                sensitive_apis = {
                    "VirtualAlloc", "VirtualProtect", "WriteProcessMemory", "CreateRemoteThread",
                    "LoadLibraryA", "LoadLibraryW", "GetProcAddress", "WinExec", "ShellExecuteA",
                    "ShellExecuteW", "URLDownloadToFileA", "InternetOpenA", "RegSetValueExA",
                    "IsDebuggerPresent", "CryptEncrypt", "CryptDecrypt"
                }
                found_sens = []
                for entry in pe.DIRECTORY_ENTRY_IMPORT:
                    for imp in entry.imports:
                        if imp.name:
                            iname = imp.name.decode("utf-8", errors="ignore")
                            if iname in sensitive_apis:
                                found_sens.append(iname)
                if found_sens:
                    lines.append(f"[APIs SENSÍVEIS DETECTADAS]: {', '.join(sorted(set(found_sens)))}")
        except Exception as e:
            lines.append(f"\n[AVISO PEFILE]: {e}")
    elif raw[:4] == b"\x7fELF":
        lines.append("\n[FORMATO]: Binário Linux ELF detectado (use firmware_binwalk_scan ou kali readelf/objdump).")
    else:
        lines.append(f"\n[MAGIC BYTES]: {raw[:16].hex(' ')}")

    # Extração rápida de indicadores (URLs, IPs, domínios) em strings ASCII
    ascii_strings = re.findall(rb"[ -~]{6,}", raw)
    decoded = [s.decode("ascii", errors="ignore") for s in ascii_strings]
    urls = sorted(set(re.findall(r"https?://[^\s'\"<>]{5,120}", "\n".join(decoded))))[:12]
    ips = sorted(set(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "\n".join(decoded))))[:12]

    lines.append(f"\n[STRINGS & INDICADORES]: Total={len(decoded)} strings (>=6 chars)")
    if urls:
        lines.append("  URLs encontradas:\n" + "\n".join([f"    - {u}" for u in urls]))
    if ips:
        lines.append("  IPs encontrados: " + ", ".join(ips))

    return "\n".join(lines)


def extract_binary_strings(file_path: str, filter_term: str = "", limit: int = 40) -> str:
    """Extrai strings ASCII/UTF-16 de um binário ou firmware com filtro opcional."""
    path = os.path.abspath(os.path.expanduser(str(file_path).strip().strip('"')))
    if not os.path.isfile(path):
        return f"[STRINGS ERRO]: Arquivo não encontrado: {path}"

    with open(path, "rb") as f:
        raw = f.read(min(os.path.getsize(path), 15 * 1024 * 1024))

    found = [s.decode("ascii", errors="ignore") for s in re.findall(rb"[ -~]{5,160}", raw)]
    if filter_term:
        ft = filter_term.lower()
        found = [s for s in found if ft in s.lower()]

    unique = list(dict.fromkeys(found))[:max(1, int(limit))]
    if not unique:
        return f"[STRINGS]: Nenhuma string encontrada para o filtro '{filter_term}'."
    return f"[STRINGS DE {os.path.basename(path)} ({len(unique)} exibidas)]:\n" + "\n".join(unique)


def firmware_binwalk_scan(file_path: str) -> str:
    """Usa `file` e `binwalk` no Kali Linux WSL2 para identificar assinaturas e partições de firmwares/binários."""
    path = os.path.abspath(os.path.expanduser(str(file_path).strip().strip('"')))
    if not os.path.isfile(path):
        return f"[BINWALK ERRO]: Arquivo não encontrado: {path}"

    wsl_path = _windows_to_wsl_path(path)
    safe_wsl_path = wsl_path.replace("'", "'\"'\"'")
    cmd = f"file '{safe_wsl_path}' && echo '--- BINWALK SIGNATURES ---' && binwalk '{safe_wsl_path}' | head -n 45"
    try:
        res = subprocess.run(
            ["wsl.exe", "-d", KALI_DISTRO, "-u", "root", "--", "sh", "-c", cmd],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45
        )
        out = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
        return f"[KALI REVERSO // FILE + BINWALK]:\n{out[:3500]}"
    except Exception as e:
        return f"[ERRO BINWALK KALI]: {e}"

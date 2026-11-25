# integrations/hermes_adapter.py

import subprocess
from typing import Dict, Any, Optional
from core.cyberdeck_arsenal import KALI_DISTRO, check_command_safety, append_ledger


class HermesAdapter:
    """Ponte WSL (Kali Linux Cyberdeck) do ORÁCULO."""

    def __init__(self):
        self.last_command = None
        self.distro = KALI_DISTRO

    def execute(self, command: str, shell: bool = False) -> Dict[str, Any]:
        self.last_command = command
        if not check_command_safety(command):
            return {
                "command": command,
                "stdout": "",
                "stderr": "[SENTRY]: Comando bloqueado pelo filtro de segurança.",
                "return_code": 1,
            }
        try:
            process = subprocess.run(
                ["wsl.exe", "-d", self.distro, "-u", "root", "--", "sh", "-c", command],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
            append_ledger(f"HERMES_KALI: {command}", "EXECUTADO", (process.stdout or "")[:200])
            return {
                "command": command,
                "distro": self.distro,
                "stdout": process.stdout,
                "stderr": process.stderr,
                "return_code": process.returncode,
            }
        except Exception as e:
            return {
                "error": str(e),
                "command": command,
                "return_code": -1,
            }

    def safe_execute(self, command: str) -> Dict[str, Any]:
        return self.execute(command)

    def run_skill(self, skill_name: str = "auto", payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = payload or {}
        user_input = payload.get("input") or payload.get("prompt") or ""
        command = self._build_skill_command(skill_name=skill_name, user_input=user_input)
        return self.safe_execute(command)

    def _build_skill_command(self, skill_name: str, user_input: str) -> str:
        clean_in = str(user_input).strip()
        if skill_name != "auto" and skill_name:
            return f"{skill_name} {clean_in}".strip()
        if clean_in.startswith(("nmap ", "whatweb ", "whois ", "dig ", "traceroute ", "ip ", "ss ", "uname")):
            return clean_in
        escaped = clean_in.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
        return f'echo "[KALI HERMES]: {escaped}"'


hermes_adapter = HermesAdapter()


def run_hermes_skill(skill_name: str = "auto", payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return hermes_adapter.run_skill(skill_name=skill_name, payload=payload)

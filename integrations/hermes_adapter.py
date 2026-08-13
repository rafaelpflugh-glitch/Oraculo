# integrations/hermes_adapter.py

import subprocess
from typing import Dict, Any, Optional


# ==================================
# HERMES ADAPTER (WSL BRIDGE)
# ==================================
class HermesAdapter:

    def __init__(self):

        self.last_command = None

    # ==================================
    # EXECUTE COMMAND (WSL SAFE)
    # ==================================
    def execute(
        self,
        command: str,
        shell: bool = True
    ) -> Dict[str, Any]:

        self.last_command = command

        try:

            process = subprocess.run(
                ["wsl", command],
                capture_output=True,
                text=True,
                shell=shell
            )

            return {
                "command": command,
                "stdout": process.stdout,
                "stderr": process.stderr,
                "return_code": process.returncode
            }

        except Exception as e:

            return {
                "error": str(e),
                "command": command
            }

    # ==================================
    # SAFE EXECUTION WRAPPER
    # ==================================
    def safe_execute(
        self,
        command: str
    ) -> Dict[str, Any]:

        # Aqui pode evoluir com whitelist depois.
        return self.execute(command)

    # ==================================
    # EXECUTE HERMES SKILL
    # ==================================
    def run_skill(
        self,
        skill_name: str = "auto",
        payload: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Interface de compatibilidade para execução de uma skill Hermes.

        Esta camada não altera a ponte WSL existente.
        Apenas transforma a chamada do ORÁCULO em um comando
        compatível com o adapter.
        """

        if payload is None:
            payload = {}

        user_input = payload.get("input", "")

        if not user_input:
            user_input = payload.get("prompt", "")

        if not user_input:
            user_input = ""

        # ==================================
        # COMANDO HERMES
        # ==================================
        #
        # IMPORTANTE:
        # Mantemos a execução genérica neste momento.
        # A integração específica com o ambiente Hermes
        # será refinada depois que o runtime estiver estável.
        #
        command = self._build_skill_command(
            skill_name=skill_name,
            user_input=user_input
        )

        return self.safe_execute(command)

    # ==================================
    # BUILD SKILL COMMAND
    # ==================================
    def _build_skill_command(
        self,
        skill_name: str,
        user_input: str
    ) -> str:
        """
        Constrói o comando que será enviado ao WSL.

        Por enquanto usamos uma estrutura simples.
        """

        if skill_name == "auto":

            return (
                "echo "
                + self._escape_argument(user_input)
            )

        return (
            "echo "
            + self._escape_argument(user_input)
        )

    # ==================================
    # ESCAPE ARGUMENT
    # ==================================
    @staticmethod
    def _escape_argument(value: str) -> str:

        value = str(value)

        # Proteção mínima para não quebrar o shell.
        value = value.replace("\\", "\\\\")

        value = value.replace(
            '"',
            '\\"'
        )

        value = value.replace(
            "\n",
            " "
        )

        return f'"{value}"'


# ==================================
# SINGLETON
# ==================================
hermes_adapter = HermesAdapter()


# ==================================
# COMPATIBILITY API
# ==================================
def run_hermes_skill(
    skill_name: str = "auto",
    payload: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    API pública utilizada pelo core.router.

    Mantemos esta função fora da classe para preservar
    compatibilidade com a arquitetura atual do ORÁCULO.
    """

    return hermes_adapter.run_skill(
        skill_name=skill_name,
        payload=payload
    )
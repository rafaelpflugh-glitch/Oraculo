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

        # aqui pode evoluir com whitelist depois

        return self.execute(command)


# ==================================
# SINGLETON
# ==================================
hermes_adapter = HermesAdapter()
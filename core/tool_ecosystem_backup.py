# =====================================
# TOOL ECOSYSTEM
# =====================================

import os


class ToolEcosystem:

    # ---------------------------------

    def filesystem(

        self,

        path="."

    ):

        try:

            files = os.listdir(path)

            return {

                "status": "success",

                "files": files

            }

        except Exception as e:

            return {

                "status": "error",

                "error": str(e)

            }

    # ---------------------------------

    def system_status(self):

        return {

            "status": "online",

            "brain": "MAGUS",

            "memory": "active"

        }


tool_ecosystem = ToolEcosystem()
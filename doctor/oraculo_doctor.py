# doctor/oraculo_doctor.py

import os
import ast
from collections import defaultdict


# =====================================
# ORACULO DOCTOR
# =====================================
class OraculoDoctor:

    def __init__(self):

        self.empty_files = []

        self.import_errors = []

        self.python_files = []

        self.imports = defaultdict(list)

    # =====================================
    # FIND PYTHON FILES
    # =====================================
    def scan_files(

        self,

        root="."

    ):

        self.python_files = []

        for path, _, files in os.walk(root):

            if "__pycache__" in path:

                continue

            if "backups" in path:

                continue

            for file in files:

                if file.endswith(".py"):

                    full_path = os.path.join(

                        path,

                        file

                    )

                    self.python_files.append(

                        full_path

                    )

        return self.python_files

    # =====================================
    # FIND EMPTY FILES
    # =====================================
    def scan_empty_files(self):

        self.empty_files = []

        for file in self.python_files:

            if os.path.getsize(file) == 0:

                self.empty_files.append(

                    file

                )

        return self.empty_files

    # =====================================
    # EXTRACT IMPORTS
    # =====================================
    def scan_imports(self):

        self.imports.clear()

        for file in self.python_files:

            try:

                with open(

                    file,

                    encoding="utf-8"

                ) as f:

                    tree = ast.parse(

                        f.read()

                    )

                for node in ast.walk(tree):

                    if isinstance(

                        node,

                        ast.ImportFrom

                    ):

                        module = node.module

                        self.imports[file].append(

                            module

                        )

            except Exception as e:

                self.import_errors.append(

                    {

                        "file": file,

                        "error": str(e)

                    }

                )

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return {

            "python_files":

                len(

                    self.python_files

                ),

            "empty_files":

                self.empty_files,

            "empty_count":

                len(

                    self.empty_files

                ),

            "import_errors":

                self.import_errors

        }

    # =====================================
    # FULL SCAN
    # =====================================
    def run(self):

        print()

        print("===== ORACULO DOCTOR =====")

        self.scan_files()

        self.scan_empty_files()

        self.scan_imports()

        return self.report()


# =====================================
# SINGLETON
# =====================================
oraculo_doctor = OraculoDoctor()
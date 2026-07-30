# =========================================
# core/audit_engine.py
# =========================================

import os
import hashlib
from pathlib import Path
from collections import defaultdict


class AuditEngine:
    """
    Auditor do sistema ORÁCULO.

    Detecta:
    - arquivos vazios
    - arquivos duplicados
    - inconsistências estruturais
    """

    def __init__(self, root_path="."):

        self.root_path = Path(root_path)

        self.empty_files = []

        self.duplicate_files = defaultdict(list)

        self.hash_map = {}

        self.report_data = {}

    # =========================================
    # HASH DE CONTEÚDO
    # =========================================
    def _hash_file(self, file_path: Path):

        try:

            content = file_path.read_bytes()

            if len(content) == 0:

                return None

            return hashlib.md5(content).hexdigest()

        except Exception:

            return None

    # =========================================
    # SCAN COMPLETO
    # =========================================
    def scan(self):

        self.empty_files = []

        self.duplicate_files = defaultdict(list)

        self.hash_map = {}

        for file_path in self.root_path.rglob("*"):

            if not file_path.is_file():

                continue

            # ignora pastas técnicas
            if ".git" in file_path.parts or "__pycache__" in file_path.parts:

                continue

            # ==================================
            # DETECÇÃO DE ARQUIVO VAZIO
            # ==================================
            try:

                size = file_path.stat().st_size

                if size == 0:

                    self.empty_files.append(str(file_path))

                    continue

            except Exception:

                continue

            # ==================================
            # HASH PARA DUPLICADOS
            # ==================================
            file_hash = self._hash_file(file_path)

            if file_hash is None:

                continue

            if file_hash in self.hash_map:

                self.duplicate_files[file_hash].append(str(file_path))

                self.duplicate_files[file_hash].append(
                    self.hash_map[file_hash]
                )

            else:

                self.hash_map[file_hash] = str(file_path)

        # limpar duplicados repetidos
        for k in self.duplicate_files:

            self.duplicate_files[k] = list(set(self.duplicate_files[k]))

        return self.generate_report()

    # =========================================
    # RELATÓRIO FINAL
    # =========================================
    def generate_report(self):

        report = {

            "empty_files": self.empty_files,

            "empty_count": len(self.empty_files),

            "duplicate_groups": len(self.duplicate_files),

            "duplicates": self.duplicate_files,

        }

        self.report_data = report

        return report

    # =========================================
    # SALVAR RELATÓRIO
    # =========================================
    def save_report(self, path="data/audit/audit_report.json"):

        Path(path).parent.mkdir(parents=True, exist_ok=True)

        import json

        with open(path, "w", encoding="utf-8") as f:

            json.dump(self.report_data, f, indent=2, ensure_ascii=False)

        return path


# =========================================
# SINGLETON
# =========================================
audit_engine = AuditEngine()
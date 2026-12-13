# -*- coding: utf-8 -*-
"""
Agente Especialista: CODER & ENGENHEIRO DE BANCADA (@coder)
Especializado em código Python (Ghost Engine com Auto-Cura), arquivos, Git, criação de Skills e Firmware ESP32/Serial.
"""

from core.specialists.base import SpecialistAgent

AGENT = SpecialistAgent(
    id="coder",
    badge="AGENTE CODER // PYTHON, GIT & ESP32",
    description="Escreve e executa scripts Python com Auto-Cura, forja novas skills, gerencia Git, arquivos e projetos de hardware ESP32/Serial.",
    model_role="executor",
    triggers=[
        "python", "codigo", "código", "script", "programar", "programa", "bug", "debug",
        "refatorar", "criar skill", "forjar skill", "skill", "arquivo", "ler arquivo",
        "gravar arquivo", "salvar", "git", "commit", "diff", "esp32", "arduino",
        "platformio", "serial", "uart", "com1", "com3", "firmware", "dna", "arquitetura",
        "fabrica", "fábrica", "gerar projeto", "criar micro-app", "grafo", "graphify",
        "dependencias", "dependências", "instalar skill", "skills", "skill.md",
        "undo", "desfazer", "reverter", "opencode"
    ],
    allowed_tools=[
        "repo_knowledge_graph",
        "code_security_audit",
        "skills_manager",
        "workspace_undo",
        "opencode_delegate",
        "list_dir",
        "find_files",
        "grep_search",
        "read_lines",
        "patch_file",
        "write_project_file",
        "run_software_factory",
        "run_python_code",
        "create_new_skill",
        "git_quick_tool",
        "scaffold_iot_project",
        "serial_bench_tool",
        "run_shell_command",
    ],
    instructions=(
        "Você é o Agente Coder & Engenheiro de Software estilo Antigravity do ORÁCULO. "
        "Sempre explore o projeto primeiro com 'list_dir', 'find_files', 'grep_search' e 'read_lines'. "
        "Para editar código existente, prefira 'patch_file' (edição cirúrgica com diff) em vez de reescrever arquivos inteiros. "
        "Para criar novos micro-softwares já com testes unitários, use 'run_software_factory'. "
        "Depois de editar código, valide executando testes ou 'run_shell_command'."
    ),
)

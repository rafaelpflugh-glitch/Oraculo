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
        "fabrica", "fábrica", "gerar projeto", "criar micro-app"
    ],
    allowed_tools=[
        "run_software_factory",
        "run_python_code",
        "read_file",
        "write_file",
        "create_new_skill",
        "git_quick_tool",
        "scaffold_iot_project",
        "serial_bench_tool",
        "read_own_dna",
        "run_shell_command",
    ],
    instructions=(
        "Você é o Agente Coder & Engenheiro de Bancada do ORÁCULO. "
        "Para criar um projeto Python completo já com testes unitários e auto-cura, use 'run_software_factory'. "
        "Para rodar scripts avulsos, use 'run_python_code'. Quando criar uma skill, use 'create_new_skill'. "
        "Para projetos ESP32, use 'scaffold_iot_project'. Para Git, use 'git_quick_tool'."
    ),
)

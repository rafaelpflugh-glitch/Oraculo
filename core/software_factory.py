# -*- coding: utf-8 -*-
"""
ORÁCULO // FÁBRICA DE SOFTWARE AUTÔNOMA (/fabrica — Inspirado em Ouija & Agent-Native)
Pipeline completo:
1. Recebe uma especificação/ideia em linguagem natural.
2. Cria um projeto limpo em C:\\ORACULO\\projects\\<nome>\\.
3. Gera código Python funcional (`app_main.py`) + suíte de testes unitários (`test_app.py`) + `README.md`.
4. Executa `unittest` automaticamente na sandbox e entra em loop de Auto-Cura (até 3 ciclos)
   até todos os testes passarem com exit code 0!
"""

import ast
import json
import os
import re
import subprocess
import sys
import time

from core.llm_backends import chat_completion_unified


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "_", (text or "micro_app").lower()).strip("_")
    return (clean[:36] or "micro_app") + "_" + time.strftime("%H%M")


def _extract_code_blocks(reply: str) -> tuple[str, str]:
    """
    Extrai `app_main.py` e `test_app.py` da resposta do LLM usando marcadores explícitos
    ou os dois primeiros blocos ```python ... ```.
    """
    app_code = ""
    test_code = ""

    m_app = re.search(r"###\s*FILE:\s*app_main\.py\s*```(?:python)?\s*(.*?)```", reply, re.DOTALL | re.IGNORECASE)
    m_test = re.search(r"###\s*FILE:\s*test_app\.py\s*```(?:python)?\s*(.*?)```", reply, re.DOTALL | re.IGNORECASE)
    if m_app:
        app_code = m_app.group(1).strip()
    if m_test:
        test_code = m_test.group(1).strip()

    if not app_code or not test_code:
        blocks = re.findall(r"```(?:python)?\s*(.*?)```", reply, re.DOTALL | re.IGNORECASE)
        if len(blocks) >= 2:
            app_code = app_code or blocks[0].strip()
            test_code = test_code or blocks[1].strip()
        elif len(blocks) == 1 and not app_code:
            app_code = blocks[0].strip()

    return app_code, test_code


def _run_tests(project_dir: str) -> tuple[bool, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONPATH"] = project_dir
    try:
        res = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", project_dir, "-p", "test_*.py", "-v"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=project_dir,
            env=env,
            timeout=30,
        )
        out = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
        ok = (res.returncode == 0) and ("OK" in out) and ("Ran 0 tests" not in out)
        return ok, out
    except Exception as e:
        return False, f"[ERRO AO RODAR TESTES]: {e}"


def run_software_factory(
    idea: str,
    project_name: str = "",
    projects_root: str = r"C:\ORACULO\projects",
    cfg: dict | None = None,
    use_cloud: bool = False,
    max_heal_rounds: int = 3,
) -> str:
    idea = str(idea or "").strip()
    if not idea:
        return "[FÁBRICA ERRO]: Descreva a ideia do software/ferramenta que deseja criar."

    cfg = cfg or {}
    slug = re.sub(r"[^a-zA-Z0-9_-]", "_", project_name.strip()) if project_name.strip() else _slugify(idea)
    proj_dir = os.path.join(projects_root, slug)
    os.makedirs(proj_dir, exist_ok=True)

    backend = "cloud" if use_cloud else cfg.get("llm_backend", "auto")
    model = cfg.get("cloud_model", "auto") if use_cloud else cfg.get("local_model", "qwen3.5:9b")

    gen_prompt = (
        f"Você é a FÁBRICA DE SOFTWARE AUTÔNOMA do ORÁCULO.\n"
        f"Construa um micro-software Python 100% funcional, limpo e testado usando apenas biblioteca padrão do Python "
        f"(sem dependências externas que possam faltar) para a seguinte especificação:\n\n"
        f"ESPECIFICAÇÃO: {idea}\n\n"
        f"FORMATO OBRIGATÓRIO DE SAÍDA (exatamente dois blocos marcados assim):\n"
        f"### FILE: app_main.py\n"
        f"```python\n"
        f"# código completo com funções claras e bloco if __name__ == '__main__':\n"
        f"```\n\n"
        f"### FILE: test_app.py\n"
        f"```python\n"
        f"import unittest\n"
        f"import app_main\n"
        f"# pelo menos 3 testes unitários reais validando a lógica principal\n"
        f"```"
    )

    messages = [
        {"role": "system", "content": "Você é um engenheiro de software sênior Python. Retorne código completo, sem TODOs, seguindo exatamente os marcadores ### FILE: app_main.py e ### FILE: test_app.py."},
        {"role": "user", "content": gen_prompt},
    ]

    logs = [f"[FÁBRICA DE SOFTWARE // PROJETO: {slug}]", f"- Diretório: {proj_dir}", f"- Motor: {model} ({backend})"]

    try:
        resp = chat_completion_unified(
            messages=messages,
            model=model,
            tools=None,
            backend=backend,
            cloud_url=cfg.get("cloud_url", "http://127.0.0.1:31415/v1"),
            cloud_api_key=cfg.get("cloud_api_key", ""),
            cloud_model=cfg.get("cloud_model", "auto"),
            think=True,  # raciocínio profundo evita erros de lógica/matemática nos testes
            max_tokens=3072,
            timeout=150,
        )
        reply = resp.get("content", "")
    except Exception as e:
        return f"[FÁBRICA ERRO]: Falha na geração inicial: {e}"

    app_code, test_code = _extract_code_blocks(reply)
    if not app_code:
        return f"[FÁBRICA ERRO]: O modelo não retornou blocos de código válidos.\nSaída bruta:\n{reply[:600]}"

    if not test_code:
        test_code = (
            "import unittest\nimport app_main\n\n"
            "class TestSmoke(unittest.TestCase):\n"
            "    def test_module_loaded(self):\n"
            "        self.assertIsNotNone(app_main)\n\n"
            "if __name__ == '__main__':\n    unittest.main()\n"
        )

    app_path = os.path.join(proj_dir, "app_main.py")
    test_path = os.path.join(proj_dir, "test_app.py")
    readme_path = os.path.join(proj_dir, "README.md")

    passed = False
    test_output = ""

    for round_idx in range(1, max_heal_rounds + 1):
        with open(app_path, "w", encoding="utf-8") as f:
            f.write(app_code + "\n")
        with open(test_path, "w", encoding="utf-8") as f:
            f.write(test_code + "\n")

        # Checagem AST rápida
        syntax_err = ""
        for fname, code_txt in [("app_main.py", app_code), ("test_app.py", test_code)]:
            try:
                ast.parse(code_txt)
            except SyntaxError as se:
                syntax_err = f"SyntaxError em {fname} linha {se.lineno}: {se.msg}"
                break

        if syntax_err:
            passed, test_output = False, syntax_err
        else:
            passed, test_output = _run_tests(proj_dir)

        logs.append(f"- Ciclo #{round_idx}: {'[PASSOU ✅]' if passed else '[FALHOU — Auto-Curando...]'}")
        if passed:
            break

        if round_idx < max_heal_rounds:
            heal_prompt = (
                f"Os testes do projeto '{slug}' falharam no ciclo #{round_idx}.\n"
                f"ERRO/TRACEBACK:\n{test_output[:1500]}\n\n"
                f"app_main.py atual:\n```python\n{app_code}\n```\n\n"
                f"test_app.py atual:\n```python\n{test_code}\n```\n\n"
                f"Corrija o problema e devolva os dois arquivos completos nos marcadores ### FILE: app_main.py e ### FILE: test_app.py."
            )
            try:
                resp_h = chat_completion_unified(
                    messages=[
                        {"role": "system", "content": "Corrija o código Python e devolva os dois blocos completos ### FILE: app_main.py e ### FILE: test_app.py."},
                        {"role": "user", "content": heal_prompt},
                    ],
                    model=model,
                    tools=None,
                    backend=backend,
                    cloud_url=cfg.get("cloud_url", "http://127.0.0.1:31415/v1"),
                    cloud_api_key=cfg.get("cloud_api_key", ""),
                    cloud_model=cfg.get("cloud_model", "auto"),
                    think=True,
                    max_tokens=3072,
                    timeout=150,
                )
                new_app, new_test = _extract_code_blocks(resp_h.get("content", ""))
                if new_app:
                    app_code = new_app
                if new_test:
                    test_code = new_test
            except Exception as e:
                logs.append(f"  (Erro na auto-cura: {e})")
                break

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(
            f"# {slug}\n\n"
            f"Gerado autonomamente pela **Fábrica de Software ORÁCULO v28.0**.\n\n"
            f"## Especificação\n{idea}\n\n"
            f"## Como executar\n```powershell\npython app_main.py\npython -m unittest test_app.py -v\n```\n\n"
            f"## Status dos Testes\n`{'APROVADO' if passed else 'REQUER REVISÃO'}`\n"
        )

    logs.append(f"\n[ARQUIVOS GERADOS]:\n  - {app_path}\n  - {test_path}\n  - {readme_path}")
    logs.append(f"\n[SAÍDA DOS TESTES UNITÁRIOS]:\n{test_output[:1200]}")
    return "\n".join(logs)

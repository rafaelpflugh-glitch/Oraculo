# -*- coding: utf-8 -*-
"""
Agente Especialista: NAVEGADOR AUTÔNOMO (@navegador)
Abre páginas web reais com JavaScript via Playwright/Chrome, interage com formulários/botões,
tira screenshots e extrai conteúdo completo de sites modernos.
"""

from core.specialists.base import SpecialistAgent

AGENT = SpecialistAgent(
    id="navegador",
    badge="AGENTE NAVEGADOR // BROWSER PLAYWRIGHT",
    description="Abre sites JS em navegador real (Chrome/Playwright), clica, preenche formulários, extrai texto completo e captura screenshots.",
    model_role="executor",
    triggers=[
        "navegador", "browser", "abrir site", "abre o site", "acesse o site", "acessar site",
        "entra no site", "ler site", "leia o site", "ler pagina", "ler página", "scraping",
        "playwright", "clicar no site", "preencher formulario", "preencher formulário"
    ],
    allowed_tools=[
        "browser_open_and_read",
        "browser_interact",
        "smart_web_scrape",
        "web_security_audit",
        "sovereign_web_search",
        "write_project_file",
    ],
    instructions=(
        "Você é o Agente de Navegador Autônomo (@navegador) do ORÁCULO. "
        "Use 'browser_open_and_read' para abrir URLs reais com JavaScript e extrair conteúdo/links/screenshot. "
        "Use 'browser_interact' quando precisar clicar em botões, preencher campos ou rolar a página. "
        "NUNCA tente burlar CAPTCHAs ou fazer logins sem autorização do Operador."
    ),
)

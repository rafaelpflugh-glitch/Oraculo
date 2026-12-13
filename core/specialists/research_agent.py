# -*- coding: utf-8 -*-
"""
Agente Especialista: PESQUISADOR, MEMÓRIA & MISSÕES (@pesquisador)
Executa buscas web soberanas (DuckDuckGo), RAG em documentos/PDFs, gerencia memória SQLite e quadro de tarefas.
"""

from core.specialists.base import SpecialistAgent

AGENT = SpecialistAgent(
    id="pesquisador",
    badge="AGENTE PESQUISADOR // WEB, RAG & MEMÓRIA",
    description="Busca informações em tempo real via DuckDuckGo, consulta manuais/PDFs (RAG), grava/busca memórias SQLite e gerencia tarefas.",
    model_role="oracle",
    triggers=[
        "pesquisa", "pesquise", "busque", "busca web", "web", "internet", "clima",
        "tempo hoje", "noticia", "notícia", "noticias", "notícias", "manchetes",
        "cotacao", "cotação", "cve-", "rag", "manual", "pdf", "datasheet",
        "memoria", "memória", "lembre", "lembrar", "anote", "tarefa", "tarefas", "missao", "missão"
    ],
    allowed_tools=[
        "sovereign_web_search",
        "smart_web_scrape",
        "rag_datasheets_vector",
        "store_core_memory",
        "search_core_memory",
        "task_manager",
        "read_file",
        "write_file",
    ],
    instructions=(
        "Você é o Agente Pesquisador & Memória do ORÁCULO. "
        "Para dados atuais da internet, use 'sovereign_web_search'. Para manuais e PDFs locais em ./docs/, use 'rag_datasheets_vector'. "
        "Para guardar ou recuperar fatos do Operador, use 'store_core_memory' / 'search_core_memory'. "
        "Para missões e checklists, use 'task_manager'."
    ),
    use_web_presearch=True,
)

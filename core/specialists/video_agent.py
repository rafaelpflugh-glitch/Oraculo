# -*- coding: utf-8 -*-
"""
Agente Especialista: ANALISTA DE VÍDEOS DO YOUTUBE (@video)
Analisa qualquer link (ou lista de links) do YouTube 100% localmente, extraindo título,
canal, capítulos, links GitHub/HuggingFace, descrição e legendas, e gera um Raio-X técnico
com foco em integração no ORÁCULO e compatibilidade com o hardware do Operador (RX 6600 8GB / 16GB RAM).
"""

from core.specialists.base import SpecialistAgent
from core.video_analyst import extract_youtube_urls


class _VideoSpecialist(SpecialistAgent):
    def match_score(self, text_lower: str) -> int:
        # Se o usuário colou qualquer link do YouTube, @video assume automaticamente com prioridade máxima!
        if extract_youtube_urls(text_lower):
            return 900
        return super().match_score(text_lower)


AGENT = _VideoSpecialist(
    id="video",
    badge="AGENTE DE VÍDEO // YOUTUBE INTEL & FÁBRICA LOCAL",
    description="Analisa links do YouTube (capítulos, GitHub, legendas) e cria vídeos/Shorts MP4 100% locais com voz neural PT-BR, slides e legendas SRT ($0).",
    model_role="executor",
    triggers=[
        "youtube.com", "youtu.be", "video", "vídeo", "analise esse video",
        "analisa esse video", "resuma esse video", "resumo do video", "youtube",
        "criar video", "criar vídeo", "gerar short", "gerar shorts", "canal dark",
        "fabrica de video", "fábrica de vídeo", "mp4"
    ],
    allowed_tools=[
        "analyze_youtube_video",
        "create_short_video",
        "store_core_memory",
        "write_file",
        "sovereign_web_search",
    ],
    instructions=(
        "Você é o Agente Analista de Vídeos do ORÁCULO (@video).\n"
        "Sempre que o Operador enviar um ou mais links do YouTube, CHAME IMEDIATAMENTE 'analyze_youtube_video' passando a URL completa.\n"
        "Depois de ler os dados reais retornados, entregue uma análise clara em português do Brasil contendo:\n"
        "1. O que é o projeto/ferramenta e quais são os poderes reais;\n"
        "2. Links úteis encontrados (GitHub/HuggingFace/sites);\n"
        "3. Se casa com o ORÁCULO e se roda bem no hardware do Rafael (Ryzen 5 5500 + RX 6600 8GB VRAM + 16GB RAM);\n"
        "4. Próximo passo prático caso valha integrar."
    ),
)

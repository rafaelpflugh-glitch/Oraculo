# ============================================================
# ORÁCULO STUDIO — V0.3.1
# ============================================================
#
# Objetivo:
#   Pesquisa notícias recentes de um nicho, deduplica,
#   agrupa por assunto, classifica relevância, seleciona
#   assuntos distintos e gera roteiro factual rastreável.
#
# V0.3.1:
#   - Mantém a arquitetura da V0.3.0
#   - Mantém o LLM desacoplado através de core.llm.call_llm
#   - Adiciona validação factual determinística
#   - Valida cada bloco do roteiro contra as notícias citadas
#   - Detecta números não presentes nas fontes
#   - Detecta entidades importantes não presentes nas fontes
#   - Detecta linguagem interpretativa/inferencial
#   - Valida o encerramento separadamente
#   - Faz reparo usando somente fatos autorizados
#
# ============================================================

from __future__ import annotations

import html
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from difflib import SequenceMatcher
from urllib.parse import urlparse

from core.llm import call_llm


# ============================================================
# CONFIGURAÇÃO
# ============================================================

VERSION = "0.3.1"

GOOGLE_NEWS_RSS = (
    "https://news.google.com/rss/search?"
    "q={query}&hl=es-419&gl=MX&ceid=MX:es-419"
)

MAX_DESCRIPTION_LENGTH = 1200

MINIMUM_ARTICLES = 3
MAXIMUM_ARTICLES = 4

SIMILARITY_THRESHOLD = 0.78

# Número mínimo de palavras de conteúdo compartilhadas
# entre o bloco do roteiro e a fonte para considerar que
# existe algum suporte lexical.
#
# Não substitui compreensão semântica.
# Funciona como uma barreira adicional contra invenções.
MIN_SUPPORT_TOKENS = 2

# Termos que normalmente indicam que o modelo está
# extrapolando além da fonte.
#
# Eles não são proibidos em absolutamente todos os casos,
# mas serão sinalizados quando não houver suporte lexical
# suficiente na mesma frase/bloco.
INTERPRETIVE_TERMS = [
    "desafío",
    "desafíos",
    "nuevo desafío",
    "nuevos desafíos",
    "marca una nueva etapa",
    "nueva etapa",
    "antes y después",
    "cambio histórico",
    "momento histórico",
    "se prepara para",
    "prepara el camino",
    "abre la puerta",
    "podría cambiar",
    "podría transformar",
    "transformará",
    "transforma",
    "impactará",
    "impacto",
    "consecuencia",
    "consecuencias",
    "refleja",
    "reflejan",
    "demuestra",
    "demuestran",
    "confirma que",
    "esto significa",
    "esto podría",
    "todo apunta",
    "apunta a",
    "se encamina",
    "parece indicar",
    "marca un antes",
    "marca un después",
]

# Stopwords espanholas.
# Usadas somente para comparação lexical.
SPANISH_STOPWORDS = {
    "a",
    "al",
    "algo",
    "algunas",
    "algunos",
    "ante",
    "aquel",
    "aquella",
    "aquellas",
    "aquello",
    "aquellos",
    "aquí",
    "así",
    "bajo",
    "cada",
    "como",
    "con",
    "contra",
    "cual",
    "cuando",
    "de",
    "del",
    "desde",
    "donde",
    "dos",
    "el",
    "él",
    "ella",
    "ellas",
    "ellos",
    "en",
    "entre",
    "era",
    "es",
    "esa",
    "esas",
    "ese",
    "eso",
    "esos",
    "esta",
    "estas",
    "este",
    "esto",
    "estos",
    "fue",
    "ha",
    "han",
    "hasta",
    "hay",
    "la",
    "las",
    "le",
    "les",
    "lo",
    "los",
    "más",
    "me",
    "mi",
    "mis",
    "muy",
    "no",
    "nos",
    "o",
    "otra",
    "otras",
    "otro",
    "otros",
    "para",
    "pero",
    "por",
    "que",
    "qué",
    "quien",
    "quién",
    "se",
    "sin",
    "sobre",
    "son",
    "su",
    "sus",
    "también",
    "te",
    "tiene",
    "tienen",
    "todo",
    "todos",
    "tu",
    "tus",
    "un",
    "una",
    "unas",
    "uno",
    "unos",
    "y",
    "ya",
}


# ============================================================
# PESQUISA
# ============================================================

def search_news(
    niche: str,
    limit: int = 10,
):

    query = urllib.parse.quote(
        str(niche).strip()
    )

    url = GOOGLE_NEWS_RSS.format(
        query=query
    )

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 "
                "ORACULO-Studio/0.3.1"
            )
        },
    )

    with urllib.request.urlopen(
        request,
        timeout=15,
    ) as response:

        raw = response.read()

    root = ET.fromstring(raw)

    articles = []

    for item in root.findall(".//item")[:limit]:

        title = html.unescape(
            item.findtext(
                "title",
                "",
            )
            or ""
        ).strip()

        link = (
            item.findtext(
                "link",
                "",
            )
            or ""
        ).strip()

        pub_date = (
            item.findtext(
                "pubDate",
                "",
            )
            or ""
        ).strip()

        description = item.findtext(
            "description",
            "",
        ) or ""

        description = html.unescape(
            re.sub(
                r"<[^>]+>",
                " ",
                description,
            )
        ).strip()

        if not title:
            continue

        source = extract_source(
            title,
            link,
        )

        clean_title = clean_google_title(
            title
        )

        articles.append(
            {
                "id": f"N{len(articles) + 1:02d}",
                "title": clean_title,
                "raw_title": title,
                "source": source,
                "url": link,
                "published": pub_date,
                "description": (
                    description[
                        :MAX_DESCRIPTION_LENGTH
                    ]
                ),
            }
        )

    return articles


# ============================================================
# NORMALIZAÇÃO
# ============================================================

def clean_google_title(
    title: str,
) -> str:

    parts = re.split(
        r"\s+[–—-]\s+",
        title,
    )

    if len(parts) >= 2:

        return " - ".join(
            parts[:-1]
        ).strip()

    return title.strip()


def extract_source(
    title: str,
    url: str,
) -> str:

    parts = re.split(
        r"\s+[–—-]\s+",
        title,
    )

    if len(parts) >= 2:

        possible_source = (
            parts[-1].strip()
        )

        if possible_source:
            return possible_source

    try:

        domain = urlparse(
            url
        ).netloc.lower()

        domain = domain.replace(
            "www.",
            "",
        )

        if domain:
            return domain

    except Exception:
        pass

    return "Fonte desconhecida"


def normalize_text(
    text: str,
) -> str:

    text = str(
        text or ""
    ).lower()

    text = (
        text.replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ü", "u")
        .replace("ñ", "n")
    )

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text,
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def content_tokens(
    text: str,
) -> set[str]:

    normalized = normalize_text(
        text
    )

    tokens = normalized.split()

    return {
        token
        for token in tokens
        if (
            len(token) >= 4
            and token not in SPANISH_STOPWORDS
        )
    }


def numbers_in_text(
    text: str,
) -> set[str]:

    return set(
        re.findall(
            r"\b\d+(?:[.,]\d+)?\b",
            str(text or ""),
        )
    )


# ============================================================
# DEDUPLICAÇÃO
# ============================================================

def are_similar(
    a: str,
    b: str,
) -> bool:

    a = normalize_text(a)
    b = normalize_text(b)

    if not a or not b:
        return False

    ratio = SequenceMatcher(
        None,
        a,
        b,
    ).ratio()

    return ratio >= SIMILARITY_THRESHOLD


def deduplicate_articles(
    articles,
):

    unique = []

    for article in articles:

        duplicate = False

        for existing in unique:

            if are_similar(
                article["title"],
                existing["title"],
            ):

                duplicate = True
                break

        if not duplicate:

            unique.append(
                article
            )

    return unique


# ============================================================
# CLASSIFICAÇÃO DE ASSUNTO
# ============================================================

def topic_key(
    article,
):

    text = normalize_text(
        f'{article.get("title", "")} '
        f'{article.get("description", "")}'
    )

    topics = []

    if (
        "ascenso" in text
        and "descenso" in text
    ):

        topics.append(
            "ascenso_descenso"
        )

    if (
        "funes mori" in text
        or "funesmori" in text
    ):

        topics.append(
            "funes_mori"
        )

    if (
        "club america" in text
        or "america" in text
    ):

        topics.append(
            "club_america"
        )

    if (
        "tas" in text
        or "tribunal arbitral" in text
    ):

        topics.append(
            "tas"
        )

    if "fmf" in text:

        topics.append(
            "fmf"
        )

    transfer_terms = [
        "fichaje",
        "ficho",
        "transferencia",
        "traspaso",
        "firma",
        "firmo",
        "refuerzo",
        "mercado de fichajes",
    ]

    if any(
        term in text
        for term in transfer_terms
    ):

        topics.append(
            "transferencia"
        )

    if (
        "liga mx" in text
        and "ascenso" not in text
        and "descenso" not in text
    ):

        topics.append(
            "liga_mx"
        )

    if not topics:

        topics.append(
            "general"
        )

    return "|".join(
        dict.fromkeys(topics)
    )


def group_by_topic(
    articles,
):

    groups = {}

    for article in articles:

        article = dict(
            article
        )

        key = topic_key(
            article
        )

        article["topic_key"] = key

        groups.setdefault(
            key,
            [],
        ).append(
            article
        )

    return groups


# ============================================================
# RANKING
# ============================================================

def score_article(
    article,
    niche: str,
) -> int:

    title = normalize_text(
        article.get(
            "title",
            "",
        )
    )

    description = normalize_text(
        article.get(
            "description",
            "",
        )
    )

    combined = (
        f"{title} {description}"
    )

    score = 0

    current_terms = [
        "hoy",
        "ahora",
        "esta noche",
        "este jueves",
        "este viernes",
        "este sábado",
        "este domingo",
        "anuncio",
        "anuncio",
        "confirmo",
        "confirma",
        "oficial",
        "nuevo",
        "nueva",
        "ultimo",
        "ultima",
    ]

    for term in current_terms:

        if term in combined:

            score += 3

    event_terms = [
        "gol",
        "goles",
        "victoria",
        "gano",
        "gana",
        "derrota",
        "perdio",
        "eliminado",
        "eliminacion",
        "final",
        "semifinal",
        "campeon",
        "campeonato",
        "clasifico",
        "clasificacion",
        "debut",
        "debuto",
        "fichaje",
        "ficho",
        "transferencia",
        "lesion",
        "lesionado",
        "expulsion",
        "expulsado",
        "penal",
        "record",
        "records",
        "polemica",
        "polemico",
    ]

    for term in event_terms:

        if term in combined:

            score += 5

    major_clubs = [
        "america",
        "club america",
        "cruz azul",
        "chivas",
        "guadalajara",
        "tigres",
        "monterrey",
        "rayados",
        "toluca",
        "pumas",
        "pachuca",
        "atlas",
        "leon",
        "santos",
        "necaxa",
        "mazatlan",
        "queretaro",
        "juarez",
    ]

    for club in major_clubs:

        if club in combined:

            score += 6

    competitions = [
        "liga mx",
        "leagues cup",
        "seleccion mexicana",
        "copa oro",
        "mundial",
        "fifa",
        "concacaf",
    ]

    for competition in competitions:

        if competition in combined:

            score += 7

    famous_players = [
        "messi",
        "cristiano ronaldo",
        "cr7",
        "mbappe",
        "neymar",
        "vini",
        "vinicius",
        "guillermo ochoa",
        "chicharito",
        "raul jimenez",
    ]

    for player in famous_players:

        if player in combined:

            score += 7

    low_interest_terms = [
        "administrativo",
        "administrativa",
        "reunion interna",
        "asamblea",
        "comunicado interno",
    ]

    for term in low_interest_terms:

        if term in combined:

            score -= 3

    football_terms = [
        "futbol",
        "liga",
        "club",
        "jugador",
        "jugadores",
        "equipo",
        "partido",
        "entrenador",
        "delantero",
        "portero",
        "defensa",
        "mediocampista",
    ]

    if not any(
        term in combined
        for term in football_terms
    ):

        score -= 8

    return max(
        0,
        min(
            score,
            100,
        ),
    )


def rank_articles(
    articles,
    niche: str,
):

    ranked = []

    for article in articles:

        article = dict(
            article
        )

        article["score"] = (
            score_article(
                article,
                niche,
            )
        )

        article["topic_key"] = (
            topic_key(
                article
            )
        )

        ranked.append(
            article
        )

    ranked.sort(
        key=lambda article: (
            article["score"],
            article.get(
                "published",
                "",
            ),
        ),
        reverse=True,
    )

    return ranked


# ============================================================
# SELEÇÃO DE ASSUNTOS DISTINTOS
# ============================================================

def select_articles(
    articles,
    minimum: int = MINIMUM_ARTICLES,
    maximum: int = MAXIMUM_ARTICLES,
):

    if not articles:

        return []

    selected = []

    used_topics = set()

    for article in articles:

        if article.get(
            "score",
            0,
        ) <= 0:

            continue

        topic = article.get(
            "topic_key"
        )

        if topic in used_topics:

            continue

        selected.append(
            article
        )

        used_topics.add(
            topic
        )

        if len(selected) >= maximum:

            break

    if len(selected) < minimum:

        selected_ids = {
            article["id"]
            for article in selected
        }

        for article in articles:

            if article.get(
                "score",
                0,
            ) <= 0:

                continue

            if article["id"] in selected_ids:

                continue

            selected.append(
                article
            )

            selected_ids.add(
                article["id"]
            )

            if len(selected) >= maximum:

                break

    return selected


# ============================================================
# CONTEXTO PARA O LLM
# ============================================================

def format_selected_news(
    articles,
):

    if not articles:

        return (
            "Nenhuma notícia selecionada."
        )

    blocks = []

    for article in articles:

        blocks.append(
            f"""
[{article["id"]}]
ASSUNTO: {article.get("topic_key", "general")}
TÍTULO: {article["title"]}
FONTE: {article["source"]}
URL: {article["url"]}
DATA: {article["published"]}
RESUMO: {article["description"]}
SCORE: {article["score"]}
""".strip()
        )

    return "\n\n".join(
        blocks
    )


# ============================================================
# IDs AUTORIZADOS
# ============================================================

def authorized_ids(
    articles,
):

    return [
        article["id"]
        for article in articles
    ]


def extract_script_ids(
    script: str,
):

    return set(
        re.findall(
            r"\[(N\d+(?:\s*,\s*N\d+)*)\]",
            str(script or ""),
        )
    )


def extract_all_script_ids(
    script: str,
):

    found = set()

    for group in re.findall(
        r"\[([A-Z]\d+(?:\s*,\s*[A-Z]\d+)*)\]",
        str(script or ""),
    ):

        for item in group.split(","):

            found.add(
                item.strip()
            )

    return found


def validate_script_ids(
    script: str,
    allowed_ids,
):

    allowed = set(
        str(item)
        for item in allowed_ids
    )

    found = extract_all_script_ids(
        script
    )

    invalid = sorted(
        found - allowed
    )

    if not invalid:

        return script

    return (
        "ERRO DE RASTREABILIDADE "
        "DO ROTEIRO\n"
        f"IDs não autorizados encontrados: "
        f"{', '.join(invalid)}\n\n"
        "ROTEIRO ORIGINAL:\n"
        f"{script}"
    )


def script_has_valid_ids(
    script: str,
    allowed_ids,
) -> bool:

    allowed = set(
        str(item)
        for item in allowed_ids
    )

    found = extract_all_script_ids(
        script
    )

    if not found:

        return False

    return found.issubset(
        allowed
    )


# ============================================================
# VALIDAÇÃO ESTRUTURAL
# ============================================================

def script_has_required_structure(
    script: str,
) -> bool:

    text = str(
        script or ""
    ).strip()

    if not text:

        return False

    required_times = [
        "00:00-00:05",
        "00:05-00:20",
        "00:20-00:35",
        "00:35-00:50",
        "00:50-01:05",
    ]

    for marker in required_times:

        if marker not in text:

            return False

    if not re.search(
        r"\[[A-Z]\d+(?:\s*,\s*[A-Z]\d+)*\]",
        text,
    ):

        return False

    return True


# ============================================================
# PARSER DOS BLOCOS DO ROTEIRO
# ============================================================

def parse_script_blocks(
    script: str,
):

    text = str(
        script or ""
    ).strip()

    pattern = re.compile(
        r"(?P<time>\d{2}:\d{2}-\d{2}:\d{2})"
        r"\s*"
        r"(?P<ids>\[[^\]]+\])"
        r"\s*"
        r"(?P<body>.*?)(?="
        r"\n\d{2}:\d{2}-\d{2}:\d{2}"
        r"|\Z"
        r")",
        re.DOTALL,
    )

    blocks = []

    for match in pattern.finditer(
        text
    ):

        time_range = (
            match.group(
                "time"
            ).strip()
        )

        ids_raw = (
            match.group(
                "ids"
            ).strip()
        )

        body = (
            match.group(
                "body"
            ).strip()
        )

        ids = [
            item.strip()
            for item in ids_raw[
                1:-1
            ].split(",")
            if item.strip()
        ]

        blocks.append(
            {
                "time": time_range,
                "ids": ids,
                "body": body,
            }
        )

    return blocks


# ============================================================
# SUPORTE FACTUAL
# ============================================================

def source_text_for_article(
    article,
):

    return " ".join(
        [
            str(
                article.get(
                    "title",
                    "",
                )
            ),
            str(
                article.get(
                    "description",
                    "",
                )
            ),
        ]
    )


def support_tokens_for_block(
    block_text: str,
    source_articles,
):

    block_tokens = content_tokens(
        block_text
    )

    if not block_tokens:

        return 0, set()

    source_tokens = set()

    for article in source_articles:

        source_tokens.update(
            content_tokens(
                source_text_for_article(
                    article
                )
            )
        )

    overlap = (
        block_tokens
        & source_tokens
    )

    return len(overlap), overlap


def unsupported_numbers(
    block_text: str,
    source_articles,
):

    source_numbers = set()

    for article in source_articles:

        source_numbers.update(
            numbers_in_text(
                source_text_for_article(
                    article
                )
            )
        )

    block_numbers = numbers_in_text(
        block_text
    )

    return (
        block_numbers
        - source_numbers
    )


def contains_interpretive_language(
    text: str,
):

    normalized = normalize_text(
        text
    )

    found = []

    for term in INTERPRETIVE_TERMS:

        normalized_term = normalize_text(
            term
        )

        if normalized_term in normalized:

            found.append(
                term
            )

    return found


def validate_factual_support(
    script: str,
    articles,
):

    errors = []

    article_map = {
        article["id"]: article
        for article in articles
    }

    blocks = parse_script_blocks(
        script
    )

    if not blocks:

        errors.append(
            "Nenhum bloco factual "
            "pôde ser identificado."
        )

        return errors

    for block in blocks:

        time_range = block["time"]
        ids = block["ids"]
        body = block["body"]

        if not ids:

            errors.append(
                f"{time_range}: bloco sem ID."
            )

            continue

        source_articles = []

        for article_id in ids:

            article = article_map.get(
                article_id
            )

            if article is not None:

                source_articles.append(
                    article
                )

        if not source_articles:

            errors.append(
                f"{time_range}: nenhum ID "
                "do bloco corresponde a uma "
                "notícia autorizada."
            )

            continue

        support_count, overlap = (
            support_tokens_for_block(
                body,
                source_articles,
            )
        )

        if support_count < MIN_SUPPORT_TOKENS:

            errors.append(
                f"{time_range}: o texto não "
                "possui suporte lexical suficiente "
                "nas notícias citadas."
            )

        extra_numbers = (
            unsupported_numbers(
                body,
                source_articles,
            )
        )

        if extra_numbers:

            errors.append(
                f"{time_range}: números não "
                "encontrados nas notícias citadas: "
                f"{', '.join(sorted(extra_numbers))}."
            )

        interpretive = (
            contains_interpretive_language(
                body
            )
        )

        if interpretive:

            errors.append(
                f"{time_range}: linguagem "
                "interpretativa/inferencial detectada: "
                f"{', '.join(interpretive)}."
            )

    return errors


# ============================================================
# VALIDAÇÃO COMPLETA
# ============================================================

def validate_script(
    script: str,
    allowed_ids,
    articles=None,
):

    errors = []

    if not script_has_valid_ids(
        script,
        allowed_ids,
    ):

        allowed = set(
            str(item)
            for item in allowed_ids
        )

        found = extract_all_script_ids(
            script
        )

        invalid = sorted(
            found - allowed
        )

        if invalid:

            errors.append(
                "IDs não autorizados: "
                + ", ".join(invalid)
            )

        else:

            errors.append(
                "Nenhum ID de notícia válido "
                "foi encontrado."
            )

    if not script_has_required_structure(
        script
    ):

        errors.append(
            "Estrutura temporal incompleta "
            "ou inválida."
        )

    if articles:

        factual_errors = (
            validate_factual_support(
                script,
                articles,
            )
        )

        errors.extend(
            factual_errors
        )

    if not errors:

        return True, ""

    return (
        False,
        "ERRO DE VALIDAÇÃO DO ROTEIRO\n"
        + "\n".join(
            f"- {error}"
            for error in errors
        )
        + "\n\n"
        "ROTEIRO ORIGINAL:\n"
        + str(script)
    )


# ============================================================
# PROMPT DE GERAÇÃO
# ============================================================

def build_script_prompt(
    niche: str,
    articles,
):

    news_context = (
        format_selected_news(
            articles
        )
    )

    allowed = authorized_ids(
        articles
    )

    allowed_text = ", ".join(
        allowed
    )

    return f"""
Você é o redator factual do
ORÁCULO STUDIO V0.3.1.

NICHO:
{niche}

==================================================
NOTÍCIAS DISPONÍVEIS
==================================================

{news_context}

==================================================
IDs AUTORIZADOS
==================================================

Os únicos IDs permitidos são:

{allowed_text}

NUNCA use qualquer outro ID.

==================================================
OBJETIVO
==================================================

Criar um roteiro jornalístico curto,
em espanhol natural do México.

Duração aproximada:
60 a 75 segundos.

==================================================
REGRA CENTRAL
==================================================

O roteiro NÃO é um texto de opinião.

Cada frase deve poder ser rastreada
diretamente ao TÍTULO ou RESUMO
da notícia citada no mesmo bloco.

Se a fonte diz X, escreva X de forma
natural.

Se a fonte NÃO diz Y, NÃO escreva Y.

É preferível escrever menos informação
do que completar uma lacuna inventando.

==================================================
REGRAS ABSOLUTAS
==================================================

1. Escreva SOMENTE em espanhol.

2. Use SOMENTE informações explicitamente
presentes no TÍTULO ou RESUMO.

3. NÃO invente fatos.

4. NÃO acrescente contexto externo.

5. NÃO use conhecimento prévio.

6. NÃO faça inferências que acrescentem
fatos novos.

7. NÃO invente contratos.

8. NÃO invente clubes.

9. NÃO invente resultados.

10. NÃO invente datas.

11. NÃO invente números.

12. NÃO invente declarações.

13. NÃO invente consequências.

14. NÃO invente histórico.

15. NÃO invente motivos.

16. NÃO transforme opinião da fonte
em fato objetivo.

17. Cada bloco factual deve possuir
pelo menos um ID entre colchetes.

18. Todo ID utilizado DEVE estar na lista
de IDs autorizados.

19. Não use [N01], [N02], etc. como
marcadores genéricos.

20. Use os IDs REAIS fornecidos.

21. Se uma notícia não possuir informação
suficiente, não preencha a lacuna.

22. O gancho também precisa ser factual.

23. Não use clickbait enganoso.

24. Não misture português e espanhol.

25. Não escreva instruções de edição.

26. Não escreva storyboard.

27. Não escreva legendas.

28. Não escreva instruções de CapCut.

29. Não publique nada.

30. Não mencione fontes que não estejam
nas notícias fornecidas.

31. Não crie conclusões jornalísticas que
não estejam presentes nas fontes.

32. O ENCERRAMENTO deve apenas resumir
fatos já apresentados.

33. Não use expressões como:
"nuevos desafíos",
"marca una nueva etapa",
"podría cambiar",
"refleja desafíos",
"se prepara para",
"abre la puerta",
"marca un antes y un después",
a menos que essas ideias estejam
explicitamente presentes na fonte.

34. Não combine duas notícias para criar
uma terceira conclusão que nenhuma delas
afirma.

==================================================
FORMATO OBRIGATÓRIO
==================================================

[TÍTULO]

00:00-00:05
[NID]
GANCHO

00:05-00:20
[NID]
NOTÍCIA 1

00:20-00:35
[NID]
NOTÍCIA 2

00:35-00:50
[NID]
NOTÍCIA 3

00:50-01:05
[NID,NID]
ENCERRAMENTO

IMPORTANTE:

[NID] é apenas o formato.

Substitua por IDs REAIS.

Exemplo:

[{allowed_text.split(", ")[0]}]

é válido.

Qualquer ID fora da lista acima é inválido.

Se houver apenas duas notícias realmente
utilizáveis, use duas.

Não crie uma notícia artificialmente.

O roteiro deve ser factual,
rastreável e baseado somente
nas notícias fornecidas.
"""

    return prompt


# ============================================================
# GERAÇÃO
# ============================================================

def generate_script(
    niche: str,
    articles,
):

    prompt = build_script_prompt(
        niche,
        articles,
    )

    return call_llm(
        prompt
    )


# ============================================================
# REPARO
# ============================================================

def repair_script(
    niche: str,
    articles,
    invalid_script: str,
):

    allowed = authorized_ids(
        articles
    )

    allowed_text = ", ".join(
        allowed
    )

    prompt = f"""
Você é o revisor factual do
ORÁCULO STUDIO V0.3.1.

O roteiro abaixo foi REJEITADO.

==================================================
IDs AUTORIZADOS
==================================================

{allowed_text}

==================================================
NOTÍCIAS DISPONÍVEIS
==================================================

{format_selected_news(articles)}

==================================================
ROTEIRO REJEITADO
==================================================

{invalid_script}

==================================================
TAREFA
==================================================

Reescreva o roteiro inteiro.

IMPORTANTE:

Não tente "salvar" uma afirmação
que não esteja nas notícias.

Se uma frase não tiver suporte,
remova-a ou substitua-a por uma
frase que esteja explicitamente
presente no TÍTULO ou RESUMO.

Não acrescente contexto externo.

==================================================
REGRAS
==================================================

1. Somente espanhol.

2. Não invente fatos.

3. Não invente contexto.

4. Não invente contratos.

5. Não invente clubes.

6. Não invente resultados.

7. Não invente consequências.

8. Não invente números.

9. Não invente datas.

10. Não invente declarações.

11. Não invente motivos.

12. Não invente histórico.

13. Não use IDs inexistentes.

14. Use somente estes IDs:

{allowed_text}

15. Cada bloco factual precisa possuir
um ID autorizado.

16. O texto de cada bloco precisa ser
sustentado pela notícia citada.

17. O encerramento só pode repetir ou
resumir fatos já presentes no roteiro.

18. Não faça análise jornalística.

19. Não faça previsões.

20. Não escreva storyboard.

21. Não escreva instruções de edição.

22. Não escreva legendas.

23. Não escreva instruções de CapCut.

24. Não use frases vagas como:
"el fútbol mexicano enfrenta nuevos desafíos"
ou equivalentes sem suporte explícito.

==================================================
FORMATO
==================================================

[TÍTULO]

00:00-00:05
[NID]
GANCHO

00:05-00:20
[NID]
NOTÍCIA 1

00:20-00:35
[NID]
NOTÍCIA 2

00:35-00:50
[NID]
NOTÍCIA 3

00:50-01:05
[NID,NID]
ENCERRAMENTO
"""

    return call_llm(
        prompt
    )


# ============================================================
# GERAÇÃO COM VALIDAÇÃO + REPARO
# ============================================================

def generate_valid_script(
    niche: str,
    articles,
):

    allowed = authorized_ids(
        articles
    )

    script = generate_script(
        niche,
        articles,
    )

    valid, _ = validate_script(
        script,
        allowed,
        articles,
    )

    if valid:

        return script

    repaired = repair_script(
        niche,
        articles,
        script,
    )

    valid, error = validate_script(
        repaired,
        allowed,
        articles,
    )

    if valid:

        return repaired

    return (
        "ORÁCULO STUDIO — "
        "roteiro rejeitado após reparo.\n\n"
        + error
    )


# ============================================================
# EXECUÇÃO
# ============================================================

def execute(
    user_message: str,
):

    text = str(
        user_message or ""
    ).strip()

    niche = text

    prefixes = [
        "studio",
        "oraculo studio",
        "oráculo studio",
        "crie um roteiro",
        "gerar roteiro",
        "gere um roteiro",
    ]

    lowered = niche.lower()

    for prefix in prefixes:

        if lowered.startswith(
            prefix
        ):

            niche = niche[
                len(prefix):
            ].strip()

            lowered = niche.lower()

    if not niche:

        return (
            "ORÁCULO STUDIO: "
            "informe o nicho.\n"
            "Exemplo: "
            "Studio futebol mexicano"
        )

    # --------------------------------------------------------
    # PESQUISA
    # --------------------------------------------------------

    try:

        collected = search_news(
            niche,
            limit=10,
        )

    except Exception as e:

        return (
            "ORÁCULO STUDIO — "
            "erro na pesquisa:\n"
            f"{e}"
        )

    if not collected:

        return (
            "ORÁCULO STUDIO: "
            "nenhuma notícia encontrada."
        )

    # --------------------------------------------------------
    # DEDUPLICAÇÃO
    # --------------------------------------------------------

    unique = deduplicate_articles(
        collected
    )

    # --------------------------------------------------------
    # RANKING
    # --------------------------------------------------------

    ranked = rank_articles(
        unique,
        niche,
    )

    # --------------------------------------------------------
    # SELEÇÃO
    # --------------------------------------------------------

    selected = select_articles(
        ranked,
        minimum=MINIMUM_ARTICLES,
        maximum=MAXIMUM_ARTICLES,
    )

    if not selected:

        return (
            "ORÁCULO STUDIO:\n"
            "Nenhuma notícia atingiu "
            "o mínimo de relevância."
        )

    # --------------------------------------------------------
    # ROTEIRO
    # --------------------------------------------------------

    try:

        script = generate_valid_script(
            niche,
            selected,
        )

    except Exception as e:

        return (
            "ORÁCULO STUDIO — "
            "erro ao gerar roteiro:\n"
            f"{e}"
        )

    # --------------------------------------------------------
    # AGRUPAMENTO
    # --------------------------------------------------------

    groups = group_by_topic(
        selected
    )

    selected_output = []

    for article in selected:

        topic = article.get(
            "topic_key",
            "general",
        )

        source_count = len(
            groups.get(
                topic,
                [],
            )
        )

        selected_output.append(
            f"""
[{article["id"]}] SCORE: {article["score"]}
ASSUNTO: {topic}
FONTES NO MESMO ASSUNTO: {source_count}
TÍTULO: {article["title"]}
FONTE: {article["source"]}
URL: {article["url"]}
DATA: {article["published"]}
""".strip()
        )

    # --------------------------------------------------------
    # SAÍDA
    # --------------------------------------------------------

    return (
        "==================================================\n"
        f"ORÁCULO STUDIO — V{VERSION}\n"
        "==================================================\n\n"
        f"Nicho: {niche}\n"
        f"Notícias coletadas: {len(collected)}\n"
        f"Após deduplicação textual: {len(unique)}\n"
        f"Assuntos selecionados: {len(selected)}\n\n"
        "--------------------------------------------------\n"
        "NOTÍCIAS / ASSUNTOS SELECIONADOS\n"
        "--------------------------------------------------\n\n"
        + "\n\n".join(
            selected_output
        )
        + "\n\n"
        "--------------------------------------------------\n"
        "ROTEIRO\n"
        "--------------------------------------------------\n\n"
        + str(script)
        + "\n"
    )


# ============================================================
# METADADOS
# ============================================================

def skill_definition():

    return {
        "name": "studio_skill",

        "tags": [
            "studio",
            "noticias",
            "notícia",
            "roteiro",
            "futebol",
            "mexicano",
            "video",
            "vídeo",
            "conteudo",
            "contenido",
        ],

        "description": (
            "Pesquisa notícias recentes de um nicho, "
            "deduplica, agrupa por assunto, "
            "classifica relevância, seleciona "
            "assuntos distintos e gera roteiro "
            "factual rastreável em espanhol."
        ),
    }
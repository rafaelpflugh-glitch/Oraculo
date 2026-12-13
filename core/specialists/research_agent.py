# -*- coding: utf-8 -*-
"""
Agente Especialista: PESQUISADOR, CLIMA, MEMÓRIA & MISSÕES (@pesquisador)
Executa buscas web soberanas (DuckDuckGo), previsão do tempo instantânea (Open-Meteo),
RAG em documentos/PDFs, memória SQLite e quadro de tarefas.
"""

import re
import requests
from core.specialists.base import SpecialistAgent

DEFAULT_CITY = "Porto Alegre, RS"

WMO_DESC = {
    0: "Céu limpo ☀️",
    1: "Predominantemente limpo 🌤️",
    2: "Parcialmente nublado ⛅",
    3: "Nublado ☁️",
    45: "Neblina 🌫️",
    48: "Nevoeiro 🌫️",
    51: "Garoa leve 🌦️",
    53: "Garoa moderada 🌦️",
    55: "Garoa intensa 🌧️",
    61: "Chuva leve 🌦️",
    63: "Chuva moderada 🌧️",
    65: "Chuva forte 🌧️",
    80: "Pancadas leves 🌦️",
    81: "Pancadas moderadas 🌧️",
    82: "Pancadas fortes ⛈️",
    95: "Tempestade ⛈️",
    96: "Tempestade com granizo ⛈️",
    99: "Tempestade severa ⛈️",
}


def _extract_weather_city(text: str) -> str:
    m = re.search(r"(?:em|para|pra|de)\s+([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ\s,.-]{2,40})", text, re.IGNORECASE)
    if m:
        cand = m.group(1).strip(" ?!.,")
        low = cand.lower()
        ignore = ("essa semana", "esta semana", "hoje", "amanha", "amanhã", "agora", "semana", "proximos dias", "próximos dias")
        if not any(low.startswith(ig) for ig in ignore):
            return cand
    return DEFAULT_CITY


def _fetch_open_meteo(city: str) -> str | None:
    try:
        geo_name = city.split(",")[0].strip()
        g = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": geo_name, "count": 5, "language": "pt", "format": "json"},
            timeout=8,
        )
        g.raise_for_status()
        results = g.json().get("results") or []
        if not results:
            return None
        # Prioriza Brasil se houver múltiplos resultados
        pick = next((r for r in results if str(r.get("country_code", "")).upper() == "BR"), results[0])
        lat, lon = pick["latitude"], pick["longitude"]
        place_lbl = f"{pick.get('name', geo_name)}"
        if pick.get("admin1"):
            place_lbl += f", {pick['admin1']}"

        f = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "auto",
                "forecast_days": 7,
            },
            timeout=10,
        )
        f.raise_for_status()
        data = f.json()
        cur = data.get("current", {})
        daily = data.get("daily", {})

        cur_desc = WMO_DESC.get(int(cur.get("weather_code", 0)), "Variável")
        lines = [
            f"### 🌤️ Previsão do Tempo — {place_lbl}",
            f"**Agora:** **{cur.get('temperature_2m')}°C** (sensação {cur.get('apparent_temperature')}°C) • {cur_desc} • Umidade {cur.get('relative_humidity_2m')}% • Vento {cur.get('wind_speed_10m')} km/h",
            "",
            "| Data | Condição | Máx | Mín | Chuva |",
            "|---|---|---|---|---|",
        ]
        dates = daily.get("time", [])
        wcodes = daily.get("weather_code", [])
        tmax = daily.get("temperature_2m_max", [])
        tmin = daily.get("temperature_2m_min", [])
        rain = daily.get("precipitation_probability_max", [])
        for i in range(min(7, len(dates))):
            d_br = "/".join(reversed(dates[i].split("-")[1:]))
            cond = WMO_DESC.get(int(wcodes[i]), "Variável") if i < len(wcodes) else "-"
            mx = f"{tmax[i]}°C" if i < len(tmax) else "-"
            mn = f"{tmin[i]}°C" if i < len(tmin) else "-"
            rn = f"{rain[i]}%" if i < len(rain) else "-"
            lines.append(f"| {d_br} | {cond} | {mx} | {mn} | {rn} |")

        return "\n".join(lines)
    except Exception:
        return None


def _research_fast_path(user_input: str):
    low = (user_input or "").lower().strip()
    weather_keys = ("previsao do tempo", "previsão do tempo", "previsao", "previsão", "clima", "vai chover", "temperatura hoje", "tempo hoje", "tempo pra essa semana", "tempo para essa semana", "tempo essa semana")
    if any(k in low for k in weather_keys) and not any(k in low for k in ("esp32", "cpu", "gpu", "sensor")):
        city = _extract_weather_city(user_input)
        return _fetch_open_meteo(city)
    return None


AGENT = SpecialistAgent(
    id="pesquisador",
    badge="AGENTE PESQUISADOR // WEB, CLIMA & MEMÓRIA",
    description="Busca informações em tempo real (DuckDuckGo), previsão do tempo instantânea (Open-Meteo), manuais/PDFs (RAG), memória SQLite e tarefas.",
    model_role="oracle",
    triggers=[
        "pesquisa", "pesquise", "busque", "busca web", "web", "internet", "clima",
        "previsao", "previsão", "previsao do tempo", "previsão do tempo", "tempo hoje",
        "tempo pra essa semana", "vai chover", "chuva", "noticia", "notícia", "noticias",
        "notícias", "manchetes", "cotacao", "cotação", "cve-", "rag", "manual", "pdf",
        "datasheet", "memoria", "memória", "lembre", "lembrar", "anote", "tarefa", "tarefas", "missao", "missão"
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
    fast_path=_research_fast_path,
)

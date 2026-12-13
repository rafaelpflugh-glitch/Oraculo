# -*- coding: utf-8 -*-
"""
ORÁCULO // AGENTE ANALISTA DE VÍDEOS DO YOUTUBE (@video)
Extrai título, canal, duração, descrição completa, capítulos, links de GitHub/projetos
e transcrição/legendas (quando disponíveis) de qualquer link do YouTube — 100% local em Python,
sem precisar de navegador pago nem API key!
"""

import html
import json
import os
import re
import time
import xml.etree.ElementTree as ET
from urllib.parse import parse_qs, unquote, urlparse

import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}


def extract_youtube_urls(text: str) -> list[str]:
    pattern = r"https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?v=[\w-]+[^\s]*|shorts/[\w-]+[^\s]*)|youtu\.be/[\w-]+[^\s]*)"
    found = re.findall(pattern, text or "")
    # Remove pontuação colada no final
    cleaned = [u.rstrip(".,);]>\"'") for u in found]
    return list(dict.fromkeys(cleaned))


def extract_video_id(url: str) -> str:
    parsed = urlparse(url.strip())
    host = (parsed.netloc or "").lower()
    if "youtu.be" in host:
        return parsed.path.lstrip("/").split("/")[0]
    if "/shorts/" in parsed.path:
        return parsed.path.split("/shorts/")[1].split("/")[0]
    qs = parse_qs(parsed.query)
    return (qs.get("v") or [""])[0]


def _extract_balanced_json(text: str, marker: str) -> dict | None:
    idx = text.find(marker)
    if idx == -1:
        return None
    brace_start = text.find("{", idx + len(marker))
    if brace_start == -1:
        return None
    decoder = json.JSONDecoder()
    try:
        obj, _ = decoder.raw_decode(text, brace_start)
        if isinstance(obj, dict):
            return obj
    except Exception:
        return None
    return None


def _decode_youtube_redirect(url: str) -> str:
    if "youtube.com/redirect" in url:
        qs = parse_qs(urlparse(url).query)
        if "q" in qs and qs["q"]:
            return unquote(qs["q"][0])
    return url


def _fetch_transcript_from_player(player_resp: dict, max_chars: int = 3500) -> str:
    try:
        tracks = (
            player_resp.get("captions", {})
            .get("playerCaptionsTracklistRenderer", {})
            .get("captionTracks", [])
        )
        if not tracks:
            return ""

        # Prioriza PT-BR / PT / EN
        preferred = None
        for lang_pref in ("pt", "pt-BR", "en"):
            for tr in tracks:
                lc = (tr.get("languageCode") or "").lower()
                if lc.startswith(lang_pref.lower()):
                    preferred = tr
                    break
            if preferred:
                break
        if not preferred:
            preferred = tracks[0]

        cap_url = preferred.get("baseUrl", "")
        if not cap_url:
            return ""

        res = requests.get(cap_url, headers=HEADERS, timeout=12)
        if res.status_code != 200 or not res.text.strip():
            return ""

        root = ET.fromstring(res.text)
        parts = []
        for node in root.findall(".//text"):
            t = html.unescape((node.text or "").replace("\n", " ")).strip()
            if t:
                parts.append(t)
        full_txt = re.sub(r"\s+", " ", " ".join(parts)).strip()
        return full_txt[:max_chars]
    except Exception:
        return ""


def fetch_youtube_video_data(url: str, include_transcript: bool = True) -> dict:
    vid = extract_video_id(url)
    if not vid:
        return {"ok": False, "url": url, "error": "ID do vídeo YouTube inválido."}

    watch_url = f"https://www.youtube.com/watch?v={vid}"
    data = {
        "ok": False,
        "video_id": vid,
        "url": watch_url,
        "title": "",
        "channel": "",
        "duration_s": 0,
        "views": "",
        "publish_date": "",
        "description": "",
        "links": [],
        "github_links": [],
        "chapters": [],
        "transcript": "",
    }

    try:
        res = requests.get(watch_url, headers=HEADERS, timeout=18)
        res.raise_for_status()
        page_html = res.text

        player = _extract_balanced_json(page_html, "var ytInitialPlayerResponse =")
        if not player:
            player = _extract_balanced_json(page_html, "ytInitialPlayerResponse =")

        if player:
            vd = player.get("videoDetails", {}) or {}
            mf = player.get("microformat", {}).get("playerMicroformatRenderer", {}) or {}
            data["title"] = vd.get("title") or mf.get("title", {}).get("simpleText", "")
            data["channel"] = vd.get("author") or mf.get("ownerChannelName", "")
            data["duration_s"] = int(vd.get("lengthSeconds") or 0)
            data["views"] = str(vd.get("viewCount") or "")
            data["publish_date"] = mf.get("publishDate") or mf.get("uploadDate") or ""
            data["description"] = vd.get("shortDescription") or ""
            if include_transcript:
                data["transcript"] = _fetch_transcript_from_player(player)
            data["ok"] = bool(data["title"])

        # Fallback oEmbed caso a página não tenha retornado playerResponse
        if not data["ok"]:
            oe = requests.get(f"https://www.youtube.com/oembed?url={watch_url}&format=json", timeout=10)
            if oe.status_code == 200:
                oj = oe.json()
                data["title"] = oj.get("title", "")
                data["channel"] = oj.get("author_name", "")
                data["ok"] = True

        # Extrai links, GitHub/HuggingFace e capítulos da descrição
        desc = data["description"] or ""
        raw_urls = re.findall(r"https?://[^\s<>'\"\\)]+", desc)
        clean_urls = list(dict.fromkeys([_decode_youtube_redirect(u.rstrip(".,;")) for u in raw_urls]))
        data["links"] = clean_urls[:20]
        data["github_links"] = [u for u in clean_urls if any(d in u.lower() for d in ("github.com", "huggingface.co", "gitlab.com"))]

        chapters = re.findall(r"(?m)^\s*(\d{1,2}:\d{2}(?::\d{2})?)\s*[-–—]?\s*(.+)$", desc)
        data["chapters"] = [f"{ts} — {lbl.strip()}" for ts, lbl in chapters[:25]]

    except Exception as e:
        data["error"] = str(e)

    return data


def format_video_brief(info: dict) -> str:
    if not info.get("ok"):
        return f"[ERRO AO LER VÍDEO {info.get('url', '')}]: {info.get('error', 'Falha desconhecida')}"

    mins, secs = divmod(int(info.get("duration_s", 0)), 60)
    dur_str = f"{mins}:{secs:02d}" if info.get("duration_s") else "N/A"

    lines = [
        f"### 📺 {info['title']}",
        f"- **Canal:** {info.get('channel') or 'N/A'} | **Duração:** {dur_str} | **Data:** {info.get('publish_date') or 'N/A'} | **Views:** {info.get('views') or 'N/A'}",
        f"- **Link:** {info['url']}",
    ]

    if info.get("github_links"):
        lines.append("- **Repositórios / Modelos encontrados:**")
        for g in info["github_links"][:10]:
            lines.append(f"  - {g}")

    if info.get("chapters"):
        lines.append("- **Capítulos:**")
        for ch in info["chapters"][:15]:
            lines.append(f"  - {ch}")

    desc = (info.get("description") or "").strip()
    if desc:
        lines.append(f"\n**Descrição (trecho):**\n{desc[:1500]}")

    tr = (info.get("transcript") or "").strip()
    if tr:
        lines.append(f"\n**Transcrição / Legenda capturada (trecho):**\n{tr[:2000]}")
    else:
        lines.append("\n*(Legenda automática não exposta no player; análise baseada em metadados, capítulos e descrição.)*")

    return "\n".join(lines)


def analyze_youtube_videos(urls_or_text: str, save_note: bool = False, docs_dir: str = r"C:\ORACULO\docs") -> str:
    from concurrent.futures import ThreadPoolExecutor
    urls = extract_youtube_urls(urls_or_text)
    if not urls:
        return "[ANALISTA DE VÍDEOS]: Nenhum link válido do YouTube encontrado no texto."

    batch = urls[:12]
    include_tr = len(batch) <= 3  # transcrição completa para até 3 vídeos; modo turbo em lote para 4-12
    with ThreadPoolExecutor(max_workers=min(6, len(batch))) as pool:
        infos = list(pool.map(lambda u: fetch_youtube_video_data(u, include_transcript=include_tr), batch))

    sections = []
    for idx, info in enumerate(infos, start=1):
        sections.append(f"--- VÍDEO {idx}/{len(batch)} ---\n" + format_video_brief(info))

    full_report = "\n\n".join(sections)

    if save_note:
        notes_dir = os.path.join(docs_dir, "video_notes")
        os.makedirs(notes_dir, exist_ok=True)
        fname = f"video_analise_{time.strftime('%Y%m%d_%H%M%S')}.md"
        fpath = os.path.join(notes_dir, fname)
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(f"# Análise de Vídeos — ORÁCULO @video\n\n{full_report}\n")
        full_report += f"\n\n[SECOND BRAIN]: Nota salva em `{fpath}`."

    return full_report

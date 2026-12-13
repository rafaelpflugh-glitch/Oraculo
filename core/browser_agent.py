# -*- coding: utf-8 -*-
"""
ORÁCULO v31.0 // AGENTE DE NAVEGADOR REAL (@navegador — Playwright + Chrome Local)
Navega em páginas reais renderizadas com JavaScript (SPAs, React, dashboards, documentação),
interage com elementos (clicar, preencher, rolar), captura screenshots e extrai texto/links
usando o Google Chrome já instalado no Windows (sem precisar baixar Chromium extra!).
"""

import os
import re
import time
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

SHOTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "browser_shots"))
os.makedirs(SHOTS_DIR, exist_ok=True)


def _normalize_url(url: str) -> str:
    u = str(url or "").strip().strip('"').strip("'")
    if not u:
        return ""
    if not u.startswith(("http://", "https://")):
        u = "https://" + u
    return u


def _fallback_static_fetch(url: str, max_chars: int = 4500) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    }
    res = requests.get(url, headers=headers, timeout=15)
    res.raise_for_status()
    soup = BeautifulSoup(res.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    title = (soup.title.string or "").strip() if soup.title else url
    text = re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()
    links = []
    for a in soup.find_all("a", href=True)[:15]:
        href = a["href"].strip()
        lbl = a.get_text(strip=True)[:60]
        if href.startswith("http") and lbl:
            links.append(f"  - {lbl}: {href}")
    out = [
        f"[NAVEGADOR HTTP FALLBACK]: {title}",
        f"- URL: {url} (HTTP {res.status_code})",
        f"\n[CONTEÚDO]:\n{text[:max_chars]}",
    ]
    if links:
        out.append("\n[LINKS PRINCIPAIS]:\n" + "\n".join(links))
    return "\n".join(out)


def _launch_browser(p):
    """Tenta usar Chrome instalado -> Edge instalado -> Chromium padrão do Playwright."""
    for channel in ("chrome", "msedge", None):
        try:
            kwargs = {"headless": True}
            if channel:
                kwargs["channel"] = channel
            return p.chromium.launch(**kwargs)
        except Exception:
            continue
    raise RuntimeError("Nenhum navegador Chromium/Chrome/Edge disponível para o Playwright.")


def browser_open_and_read(url: str, wait_ms: int = 2000, take_screenshot: bool = True, max_chars: int = 4500) -> str:
    """Abre uma URL real em navegador headless (com JS), extrai texto, links e salva screenshot."""
    target = _normalize_url(url)
    if not target:
        return "[NAVEGADOR ERRO]: Informe uma URL válida."

    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = _launch_browser(p)
            context = browser.new_context(
                viewport={"width": 1366, "height": 850},
                locale="pt-BR",
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            )
            page = context.new_page()
            page.goto(target, wait_until="domcontentloaded", timeout=25000)
            if wait_ms > 0:
                page.wait_for_timeout(min(int(wait_ms), 8000))

            title = page.title() or target
            final_url = page.url
            body_text = page.evaluate("() => (document.body && document.body.innerText) ? document.body.innerText : ''") or ""
            body_clean = re.sub(r"\n{3,}", "\n\n", body_text).strip()

            links = page.evaluate(
                """() => Array.from(document.querySelectorAll('a[href]'))
                .map(a => ({text: (a.innerText || '').trim().slice(0, 60), href: a.href}))
                .filter(x => x.text && x.href.startsWith('http'))
                .slice(0, 15)"""
            ) or []

            shot_note = ""
            if take_screenshot:
                safe_host = re.sub(r"[^a-zA-Z0-9_-]", "_", urlparse(final_url).netloc or "page")
                shot_path = os.path.join(SHOTS_DIR, f"shot_{safe_host}_{time.strftime('%H%M%S')}.png")
                page.screenshot(path=shot_path, full_page=False)
                shot_note = f"\n- Screenshot salvo: {shot_path}"

            browser.close()

        lines = [
            f"[NAVEGADOR PLAYWRIGHT // {title}]",
            f"- URL Final: {final_url}{shot_note}",
            f"\n[CONTEÚDO RENDERIZADO (JS)]:\n{body_clean[:max_chars]}",
        ]
        if links:
            lines.append("\n[LINKS INTERATIVOS]:")
            for lk in links:
                lines.append(f"  - {lk['text']}: {lk['href']}")
        return "\n".join(lines)

    except Exception as e:
        try:
            return _fallback_static_fetch(target, max_chars=max_chars) + f"\n\n*(Nota Playwright: {e})*"
        except Exception as e2:
            return f"[NAVEGADOR ERRO]: Playwright falhou ({e}) e fallback HTTP falhou ({e2})."


def browser_interact(url: str, actions: list[dict] | None = None, take_screenshot: bool = True) -> str:
    """
    Executa uma sequência de ações reais numa página web:
    actions = [
      {"type": "fill", "selector": "input[name='q']", "value": "oraculo"},
      {"type": "click", "selector": "button[type='submit']"},
      {"type": "press", "key": "Enter"},
      {"type": "wait", "ms": 2000},
      {"type": "scroll", "y": 800}
    ]
    """
    target = _normalize_url(url)
    if not target:
        return "[NAVEGADOR ERRO]: URL vazia."
    actions = actions or []

    try:
        from playwright.sync_api import sync_playwright

        step_logs = []
        with sync_playwright() as p:
            browser = _launch_browser(p)
            page = browser.new_page(viewport={"width": 1366, "height": 850}, locale="pt-BR")
            page.goto(target, wait_until="domcontentloaded", timeout=25000)
            page.wait_for_timeout(1200)

            for idx, act in enumerate(actions[:12], start=1):
                atype = str(act.get("type", "")).lower().strip()
                sel = str(act.get("selector", "")).strip()
                val = str(act.get("value", ""))
                if atype == "click" and sel:
                    page.click(sel, timeout=8000)
                    step_logs.append(f"  #{idx} click({sel}) OK")
                elif atype == "fill" and sel:
                    page.fill(sel, val, timeout=8000)
                    step_logs.append(f"  #{idx} fill({sel}) OK")
                elif atype == "press":
                    key = str(act.get("key") or val or "Enter")
                    page.keyboard.press(key)
                    step_logs.append(f"  #{idx} press({key}) OK")
                elif atype == "wait":
                    ms = min(int(act.get("ms", 1500)), 8000)
                    page.wait_for_timeout(ms)
                    step_logs.append(f"  #{idx} wait({ms}ms) OK")
                elif atype == "scroll":
                    y = int(act.get("y", 700))
                    page.mouse.wheel(0, y)
                    page.wait_for_timeout(600)
                    step_logs.append(f"  #{idx} scroll({y}px) OK")

            title = page.title() or target
            final_url = page.url
            body_text = page.evaluate("() => (document.body && document.body.innerText) ? document.body.innerText : ''") or ""
            body_clean = re.sub(r"\n{3,}", "\n\n", body_text).strip()

            shot_note = ""
            if take_screenshot:
                shot_path = os.path.join(SHOTS_DIR, f"interact_{time.strftime('%H%M%S')}.png")
                page.screenshot(path=shot_path, full_page=False)
                shot_note = f"\n- Screenshot final: {shot_path}"

            browser.close()

        return (
            f"[NAVEGADOR INTERAÇÃO // {title}]\n"
            f"- URL Final: {final_url}{shot_note}\n"
            f"- Passos executados:\n" + ("\n".join(step_logs) or "  (nenhum)") +
            f"\n\n[ESTADO FINAL DA PÁGINA]:\n{body_clean[:3500]}"
        )
    except Exception as e:
        return f"[NAVEGADOR INTERAÇÃO ERRO]: {e}"

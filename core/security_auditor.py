# -*- coding: utf-8 -*-
"""
ORÁCULO // AUDITORIA DE SEGURANÇA ESTILO CLOUDFLARE & SMART WEB SCRAPER (v33.0)
Inspirado nos repositórios open-source:
- cloudflare/security-audit-skill (Auditoria defensiva de cabeçalhos HTTP/TLS + SAST estático de código)
- D4Vinci/Scrapling (Coleta estruturada stealth com suporte nativo a scrapling se instalado + fallback BeautifulSoup4)
"""

import os
import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

STEALTH_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", "venv", ".venv", "env",
    "dist", "build", "browser_shots", "logs", "jobs_logs", ".next",
}

CODE_EXTS = {".py", ".js", ".ts", ".jsx", ".tsx", ".json", ".env", ".yml", ".yaml", ".sh", ".ps1", ".html"}

SAST_RULES = [
    ("CRÍTICO", "Chave/Token Hardcoded", re.compile(r"(?:sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|nvapi-[A-Za-z0-9\-_]{20,}|BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY)")),
    ("ALTO", "Execução Dinâmica (eval/exec)", re.compile(r"(?<![\w.])(?:eval|exec)\s*\(")),
    ("ALTO", "Shell Injection Potencial (shell=True)", re.compile(r"subprocess\.[A-Za-z_]+\([^)]*shell\s*=\s*True")),
    ("ALTO", "Desserialização Insegura (pickle/yaml.load)", re.compile(r"(?:pickle\.loads?\s*\(|yaml\.load\s*\([^)]*\))")),
    ("ALTO", "SQL Injection Potencial (interpolação em query)", re.compile(r"(?:SELECT|INSERT|UPDATE|DELETE)\b[^\n]{0,80}(?:\{\s*[\w.]+\s*\}|%\s*\(|\+\s*[\w.]+)", re.IGNORECASE)),
    ("MÉDIO", "Verificação TLS Desabilitada (verify=False)", re.compile(r"verify\s*=\s*False|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0")),
    ("MÉDIO", "CORS Permissivo (Access-Control-Allow-Origin: *)", re.compile(r"Access-Control-Allow-Origin['\"]?\s*[:=]\s*['\"]\*['\"]")),
    ("MÉDIO", "Hash Criptográfico Fraco (MD5/SHA1)", re.compile(r"hashlib\.(?:md5|sha1)\s*\(")),
    ("BAIXO", "Modo Debug Ativo (debug=True)", re.compile(r"\bdebug\s*=\s*True\b")),
]


def web_security_audit(url: str) -> str:
    """
    Audita defensivamente os cabeçalhos HTTP, HTTPS/HSTS, CSP, CORS, Cookies e exposição de servidor
    de uma URL alvo e retorna nota (A+ a F) com recomendações práticas.
    """
    raw = (url or "").strip()
    if not raw:
        return "[ERRO]: Informe uma URL para auditar (ex: https://exemplo.com)."
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw

    try:
        resp = requests.get(raw, headers=STEALTH_HEADERS, timeout=15, allow_redirects=True)
    except Exception as e:
        return f"[WEB SECURITY AUDIT — ERRO DE CONEXÃO]: Não foi possível acessar `{raw}`: {e}"

    final_url = resp.url
    parsed = urlparse(final_url)
    hdrs = {k.lower(): v for k, v in resp.headers.items()}
    score = 100
    findings: list[tuple[str, str, str]] = []

    if parsed.scheme != "https":
        score -= 30
        findings.append(("CRÍTICO", "Sem HTTPS", "O destino final não utiliza TLS/HTTPS. Ative certificado TLS e redirecionamento 301."))
    else:
        findings.append(("OK", "HTTPS Ativo", f"Conexão criptografada em `{final_url}`."))

    checks = [
        ("strict-transport-security", 15, "ALTO", "HSTS ausente", "Adicione `Strict-Transport-Security: max-age=31536000; includeSubDomains`."),
        ("content-security-policy", 15, "ALTO", "CSP ausente", "Defina `Content-Security-Policy` restritiva para mitigar XSS."),
        ("x-content-type-options", 10, "MÉDIO", "X-Content-Type-Options ausente", "Adicione `X-Content-Type-Options: nosniff`."),
        ("x-frame-options", 10, "MÉDIO", "Proteção Clickjacking ausente", "Configure `X-Frame-Options: DENY` ou `frame-ancestors` no CSP."),
        ("referrer-policy", 5, "BAIXO", "Referrer-Policy ausente", "Configure `Referrer-Policy: strict-origin-when-cross-origin`."),
        ("permissions-policy", 5, "BAIXO", "Permissions-Policy ausente", "Restrinja câmera/microfone/geolocalização via `Permissions-Policy`."),
    ]

    for h_key, penalty, sev, title, fix in checks:
        if h_key not in hdrs:
            # frame-ancestors no CSP substitui X-Frame-Options
            if h_key == "x-frame-options" and "frame-ancestors" in hdrs.get("content-security-policy", "").lower():
                findings.append(("OK", "Clickjacking protegido via CSP", "Diretiva `frame-ancestors` presente."))
                continue
            score -= penalty
            findings.append((sev, title, fix))
        else:
            findings.append(("OK", f"{h_key}", f"`{hdrs[h_key][:110]}`"))

    # Exposição de fingerprinting
    for leak_h in ("server", "x-powered-by", "x-aspnet-version"):
        if leak_h in hdrs and any(ch.isdigit() for ch in hdrs[leak_h]):
            score -= 5
            findings.append(("BAIXO", f"Versão exposta em `{leak_h}`", f"Valor `{hdrs[leak_h]}` facilita fingerprinting. Remova ou generalize o banner."))

    # CORS wildcard + credenciais
    acao = hdrs.get("access-control-allow-origin", "")
    acac = hdrs.get("access-control-allow-credentials", "").lower()
    if acao == "*" and acac == "true":
        score -= 20
        findings.append(("CRÍTICO", "CORS Inseguro (* + credentials)", "Nunca combine `Access-Control-Allow-Origin: *` com `Allow-Credentials: true`."))
    elif acao == "*":
        findings.append(("INFO", "CORS público (`*`)", "Aceitável apenas para APIs estritamente públicas sem sessão."))

    # Cookies
    set_cookie = resp.headers.get("Set-Cookie", "")
    if set_cookie:
        low_c = set_cookie.lower()
        missing_flags = [f for f in ("secure", "httponly", "samesite") if f not in low_c]
        if missing_flags:
            score -= 10
            findings.append(("MÉDIO", f"Cookies sem flags: {', '.join(missing_flags)}", "Ative `Secure; HttpOnly; SameSite=Lax` em cookies de sessão."))

    score = max(0, min(100, score))
    grade = "A+" if score >= 95 else ("A" if score >= 85 else ("B" if score >= 75 else ("C" if score >= 60 else ("D" if score >= 45 else "F"))))

    lines = [
        f"## 🛡 Auditoria de Segurança Web — `{final_url}`",
        f"- **HTTP Status:** `{resp.status_code}` | **Pontuação:** **{score}/100 (Nota {grade})**",
        "",
        "| Severidade | Item | Detalhe / Ação Recomendada |",
        "|---|---|---|",
    ]
    for sev, title, detail in findings:
        lines.append(f"| **{sev}** | {title} | {detail} |")
    return "\n".join(lines)


def code_security_audit(target_path: str = "", default_root: str = r"C:\ORACULO", max_files: int = 250) -> str:
    """
    Scanner SAST estático local (inspirado em cloudflare/security-audit-skill):
    varre arquivos do workspace em busca de segredos hardcoded, SQLi, shell=True, eval/exec, TLS off e CORS *.
    """
    base = os.path.abspath(target_path.strip() or default_root)
    if not os.path.exists(base):
        return f"[SAST ERRO]: Caminho não encontrado: `{base}`"

    files_to_scan: list[str] = []
    if os.path.isfile(base):
        files_to_scan.append(base)
    else:
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fn in files:
                ext = os.path.splitext(fn)[1].lower()
                if ext in CODE_EXTS or fn.lower() == ".env":
                    files_to_scan.append(os.path.join(root, fn))
                    if len(files_to_scan) >= max_files:
                        break
            if len(files_to_scan) >= max_files:
                break

    hits: list[tuple[str, str, str, int, str]] = []
    for fpath in files_to_scan:
        # Ignora o próprio arquivo de regras SAST para não gerar falso-positivo nas regexes
        if os.path.basename(fpath) in {"security_auditor.py", "llm_backends.py"}:
            continue
        try:
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                for lineno, line in enumerate(f, start=1):
                    if len(line) > 500:
                        continue
                    for sev, label, rx in SAST_RULES:
                        if rx.search(line):
                            # Ignora falsos positivos óbvios de comentários ou SafeLoader
                            if label.startswith("Desserialização") and "SafeLoader" in line:
                                continue
                            rel = os.path.relpath(fpath, base) if os.path.isdir(base) else os.path.basename(fpath)
                            snippet = line.strip()[:110]
                            hits.append((sev, label, rel, lineno, snippet))
                            break
        except Exception:
            continue

    order = {"CRÍTICO": 0, "ALTO": 1, "MÉDIO": 2, "BAIXO": 3}
    hits.sort(key=lambda x: (order.get(x[0], 9), x[2], x[3]))

    counts = {k: sum(1 for h in hits if h[0] == k) for k in ("CRÍTICO", "ALTO", "MÉDIO", "BAIXO")}
    lines = [
        f"## 🔍 Auditoria Estática de Código (SAST) — `{base}`",
        f"- **Arquivos varridos:** `{len(files_to_scan)}` | **Achados:** `{len(hits)}` "
        f"(CRÍTICO: **{counts['CRÍTICO']}**, ALTO: **{counts['ALTO']}**, MÉDIO: **{counts['MÉDIO']}**, BAIXO: **{counts['BAIXO']}**)",
        "",
    ]

    if not hits:
        lines.append("✅ Nenhum padrão crítico ou de risco evidente encontrado nos arquivos analisados.")
        return "\n".join(lines)

    lines.append("| Severidade | Regra | Local | Trecho |")
    lines.append("|---|---|---|---|")
    for sev, label, rel, lineno, snippet in hits[:45]:
        safe_snip = snippet.replace("|", "\\|").replace("`", "'")
        lines.append(f"| **{sev}** | {label} | `{rel}:{lineno}` | `{safe_snip}` |")

    if len(hits) > 45:
        lines.append(f"\n*(Exibindo os 45 achados prioritários de {len(hits)} no total.)*")

    return "\n".join(lines)


def smart_web_scrape(url: str, selector: str = "", mode: str = "markdown") -> str:
    """
    Extrator web inteligente (usa `scrapling` se instalado; fallback nativo stealth requests + BeautifulSoup4).
    Suporta modo `markdown` (texto limpo), `links` (todos os links relevantes) ou filtro CSS `selector`.
    """
    raw = (url or "").strip()
    if not raw:
        return "[ERRO]: Informe uma URL para extrair."
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw

    html_body = ""
    engine = "requests+bs4"

    try:
        from scrapling.fetchers import Fetcher  # type: ignore
        page = Fetcher.get(raw, stealthy_headers=True, timeout=15)
        html_body = str(getattr(page, "html_content", "") or getattr(page, "body", "") or "")
        engine = "scrapling"
    except Exception:
        try:
            r = requests.get(raw, headers=STEALTH_HEADERS, timeout=15)
            r.raise_for_status()
            html_body = r.text
        except Exception as e:
            return f"[SMART SCRAPE ERRO]: Falha ao baixar `{raw}`: {e}"

    soup = BeautifulSoup(html_body, "html.parser")
    title = (soup.title.string or "").strip() if soup.title and soup.title.string else raw

    for tag in soup(["script", "style", "noscript", "svg", "iframe"]):
        tag.decompose()

    if selector and selector.strip():
        nodes = soup.select(selector.strip())
        if not nodes:
            return f"## 🌐 Smart Scrape ({engine}) — {title}\nNenhum elemento correspondeu ao seletor CSS `{selector}`."
        extracted = []
        for idx, n in enumerate(nodes[:30], start=1):
            txt = " ".join(n.get_text(" ", strip=True).split())
            if txt:
                extracted.append(f"{idx}. {txt[:300]}")
        return f"## 🌐 Smart Scrape ({engine}) — {title}\n**Seletor:** `{selector}` ({len(nodes)} itens)\n\n" + "\n".join(extracted)

    if (mode or "").lower() == "links":
        seen = set()
        link_lines = []
        for a in soup.find_all("a", href=True):
            href = urljoin(raw, a["href"].strip())
            if not href.startswith(("http://", "https://")) or href in seen:
                continue
            seen.add(href)
            label = " ".join(a.get_text(" ", strip=True).split())[:90] or href
            link_lines.append(f"- [{label}]({href})")
            if len(link_lines) >= 40:
                break
        return f"## 🔗 Links extraídos ({engine}) — {title}\n\n" + ("\n".join(link_lines) or "Nenhum link encontrado.")

    # Modo Markdown limpo (artigo principal)
    main = soup.find("main") or soup.find("article") or soup.body or soup
    chunks = []
    for el in main.find_all(["h1", "h2", "h3", "p", "li", "pre"]):
        txt = " ".join(el.get_text(" ", strip=True).split())
        if len(txt) < 4:
            continue
        if el.name == "h1":
            chunks.append(f"# {txt}")
        elif el.name == "h2":
            chunks.append(f"## {txt}")
        elif el.name == "h3":
            chunks.append(f"### {txt}")
        elif el.name == "li":
            chunks.append(f"- {txt}")
        elif el.name == "pre":
            chunks.append(f"```\n{txt[:600]}\n```")
        else:
            chunks.append(txt)

    body = "\n\n".join(chunks)
    if len(body) > 5500:
        body = body[:5500] + "\n\n...[conteúdo truncado em 5500 chars]"

    return f"## 🌐 {title}\n- **URL:** {raw} | **Engine:** `{engine}`\n\n{body}"

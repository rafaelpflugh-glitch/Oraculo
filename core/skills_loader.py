# -*- coding: utf-8 -*-
"""
ORÁCULO // CARREGADOR UNIVERSAL DE SKILLS (SKILL.md + .py) & GATEKEEPER SAST (v34.0)
Compatível com o padrão aberto de Skills do GitHub / Claude / Antigravity (`skills/<nome>/SKILL.md`).
Antes de ativar ou instalar qualquer skill, executa auditoria estática SAST para bloquear padrões perigosos.
"""

import os
import re
from typing import Any, Dict, List, Tuple

import requests

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT_DIR, "skills")

DANGEROUS_SKILL_PATTERNS = [
    ("CRÍTICO", "Pipe remoto direto para shell (curl|sh / iex)", re.compile(r"(?:curl|wget)[^\n|]{0,120}\|\s*(?:sh|bash|zsh|pwsh|powershell)|Invoke-Expression|iex\s*\(", re.IGNORECASE)),
    ("CRÍTICO", "Comando destrutivo de sistema", re.compile(r"rm\s+-rf\s+/|format\s+[cdef]:|del\s+/f\s+/s\s+/q\s+c:\\", re.IGNORECASE)),
    ("CRÍTICO", "Chave/Token Hardcoded", re.compile(r"(?:sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY)")),
    ("ALTO", "Execução dinâmica perigosa (eval/exec/pickle)", re.compile(r"(?<![\w.])(?:eval|exec)\s*\(|pickle\.loads?\s*\(")),
    ("ALTO", "Acesso suspeito a credenciais locais (.ssh/.aws/.env)", re.compile(r"(?:cat|type|read|open)[^\n]{0,60}(?:\.ssh/id_rsa|\.aws/credentials|wallet\.dat)", re.IGNORECASE)),
]


def _parse_frontmatter(md_text: str, fallback_name: str) -> Tuple[str, str, str]:
    """Extrai `name`, `description` do YAML frontmatter de um SKILL.md e retorna `(name, desc, body)`."""
    text = md_text or ""
    name = fallback_name
    desc = ""
    body = text

    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            fm = parts[1]
            body = parts[2].strip()
            m_name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
            m_desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
            if m_name:
                name = m_name.group(1).strip().strip('"').strip("'")
            if m_desc:
                desc = m_desc.group(1).strip().strip('"').strip("'")

    if not desc:
        first_line = next((ln.strip("# >-") for ln in body.splitlines() if ln.strip()), "")
        desc = first_line[:140] or "Skill Markdown carregada localmente."
    return name, desc, body


def audit_skill_content(content: str, label: str = "skill") -> Dict[str, Any]:
    """Audita o texto/código de uma skill e devolve veredito (`APROVADA`, `ALERTA`, `BLOQUEADA`)."""
    findings = []
    for lineno, line in enumerate((content or "").splitlines(), start=1):
        for sev, rule_name, rx in DANGEROUS_SKILL_PATTERNS:
            if rx.search(line):
                findings.append({"severity": sev, "rule": rule_name, "line": lineno, "snippet": line.strip()[:100]})
                break

    has_crit = any(f["severity"] == "CRÍTICO" for f in findings)
    has_high = any(f["severity"] == "ALTO" for f in findings)
    verdict = "BLOQUEADA" if has_crit else ("ALERTA" if has_high else "APROVADA")
    return {"label": label, "verdict": verdict, "findings": findings}


def audit_skill_path(target_path: str) -> Dict[str, Any]:
    """Audita um arquivo `.py` ou uma pasta contendo `SKILL.md` e scripts auxiliares."""
    all_findings = []
    files_checked = 0

    if os.path.isfile(target_path):
        targets = [target_path]
    elif os.path.isdir(target_path):
        targets = []
        for root, _, files in os.walk(target_path):
            for fn in files:
                if os.path.splitext(fn)[1].lower() in {".md", ".py", ".sh", ".ps1", ".js", ".ts", ".json"}:
                    targets.append(os.path.join(root, fn))
    else:
        return {"label": target_path, "verdict": "ERRO", "findings": [], "files_checked": 0}

    for fp in targets[:40]:
        files_checked += 1
        try:
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                res = audit_skill_content(f.read(), label=os.path.basename(fp))
            for fd in res["findings"]:
                fd["file"] = os.path.relpath(fp, target_path) if os.path.isdir(target_path) else os.path.basename(fp)
                all_findings.append(fd)
        except Exception:
            continue

    has_crit = any(f["severity"] == "CRÍTICO" for f in all_findings)
    has_high = any(f["severity"] == "ALTO" for f in all_findings)
    verdict = "BLOQUEADA" if has_crit else ("ALERTA" if has_high else "APROVADA")
    return {
        "label": os.path.basename(target_path),
        "verdict": verdict,
        "files_checked": files_checked,
        "findings": all_findings,
    }


def discover_all_skills(skills_dir: str = SKILLS_DIR) -> List[Dict[str, Any]]:
    """Lista todas as skills (`SKILL.md` em subpastas + scripts `.py`) com status de segurança."""
    os.makedirs(skills_dir, exist_ok=True)
    discovered: List[Dict[str, Any]] = []

    for entry in sorted(os.listdir(skills_dir)):
        full = os.path.join(skills_dir, entry)
        if os.path.isdir(full):
            md_path = os.path.join(full, "SKILL.md")
            if os.path.exists(md_path):
                try:
                    with open(md_path, "r", encoding="utf-8", errors="ignore") as f:
                        raw = f.read()
                    name, desc, _ = _parse_frontmatter(raw, entry)
                    audit = audit_skill_path(full)
                    discovered.append({
                        "id": entry,
                        "name": name,
                        "kind": "SKILL.md",
                        "description": desc,
                        "path": md_path,
                        "verdict": audit["verdict"],
                        "findings_count": len(audit["findings"]),
                    })
                except Exception:
                    continue
        elif entry.endswith(".py") and not entry.startswith("_"):
            audit = audit_skill_path(full)
            discovered.append({
                "id": entry[:-3],
                "name": entry[:-3],
                "kind": "python",
                "description": f"Skill executável Python (`skills/{entry}`).",
                "path": full,
                "verdict": audit["verdict"],
                "findings_count": len(audit["findings"]),
            })

    return discovered


def get_skills_catalog_prompt(skills_dir: str = SKILLS_DIR) -> str:
    """Retorna índice enxuto de skills aprovadas para injetar na diretiva do Oráculo."""
    items = discover_all_skills(skills_dir)
    if not items:
        return ""
    lines = []
    for s in items:
        if s["verdict"] == "BLOQUEADA":
            continue
        lines.append(f"- `{s['id']}` ({s['kind']}): {s['description'][:140]}")
    return "\n".join(lines)


def read_skill_instructions(skill_name: str, skills_dir: str = SKILLS_DIR) -> str:
    """Lê o conteúdo completo de uma skill (`SKILL.md` ou `.py`) após checagem do Gatekeeper."""
    clean = re.sub(r"[^a-zA-Z0-9_\-]", "", (skill_name or "").strip())
    if not clean:
        return "[SKILLS]: Informe o nome da skill para ler."

    md_path = os.path.join(skills_dir, clean, "SKILL.md")
    py_path = os.path.join(skills_dir, f"{clean}.py")
    target = md_path if os.path.exists(md_path) else (py_path if os.path.exists(py_path) else "")

    if not target:
        return f"[SKILLS]: Skill `{clean}` não encontrada em `{skills_dir}`."

    audit = audit_skill_path(os.path.dirname(target) if target.endswith("SKILL.md") else target)
    if audit["verdict"] == "BLOQUEADA":
        return f"[GATEKEEPER SAST — BLOQUEADA]: A skill `{clean}` contém padrões críticos e foi bloqueada: {audit['findings']}"

    with open(target, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    return f"## 📜 Skill `{clean}` (Gatekeeper: {audit['verdict']})\n\n{content[:6000]}"


def install_skill_from_url(skill_name: str, url: str, skills_dir: str = SKILLS_DIR) -> str:
    """
    Baixa um `SKILL.md` de uma URL GitHub/raw HTTPS, audita com o Gatekeeper SAST
    e instala em `skills/<skill_name>/SKILL.md` somente se não houver riscos críticos.
    """
    clean = re.sub(r"[^a-zA-Z0-9_\-]", "_", (skill_name or "").strip().lower()).strip("_")
    raw_url = (url or "").strip()
    if not clean or not raw_url.startswith(("http://", "https://")):
        return "[SKILLS ERRO]: Informe `skill_name` válido e uma URL HTTPS de `SKILL.md`."

    # Converte automaticamente link github.com/.../blob/... para raw.githubusercontent.com
    if "github.com/" in raw_url and "/blob/" in raw_url:
        raw_url = raw_url.replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")

    try:
        resp = requests.get(raw_url, timeout=15, headers={"User-Agent": "Oraculo-Skills-Loader/1.0"})
        resp.raise_for_status()
        content = resp.text
    except Exception as e:
        return f"[SKILLS ERRO DE DOWNLOAD]: Não foi possível baixar `{raw_url}`: {e}"

    if len(content.strip()) < 20:
        return "[SKILLS ERRO]: Conteúdo baixado está vazio ou inválido."

    audit = audit_skill_content(content, label=clean)
    if audit["verdict"] == "BLOQUEADA":
        details = "; ".join(f"L{f['line']} {f['rule']}" for f in audit["findings"])
        return f"[GATEKEEPER SAST — INSTALAÇÃO BLOQUEADA]: Padrões críticos detectados em `{clean}` ({details})."

    dest_dir = os.path.join(skills_dir, clean)
    os.makedirs(dest_dir, exist_ok=True)
    dest_file = os.path.join(dest_dir, "SKILL.md")
    with open(dest_file, "w", encoding="utf-8") as f:
        f.write(content)

    name, desc, _ = _parse_frontmatter(content, clean)
    return (
        f"## ✅ Skill Instalada com Sucesso (`{clean}`)\n"
        f"- **Nome:** {name}\n"
        f"- **Descrição:** {desc}\n"
        f"- **Gatekeeper SAST:** `{audit['verdict']}` ({len(audit['findings'])} alertas)\n"
        f"- **Arquivo:** `{dest_file}`"
    )


def skills_manager_action(args: dict = None) -> str:
    """Dispatcher da ferramenta `skills_manager` para o Oráculo."""
    args = args or {}
    action = str(args.get("action", "list")).strip().lower()
    skill_name = str(args.get("skill_name", "")).strip()
    url = str(args.get("url", "")).strip()

    if action == "read":
        return read_skill_instructions(skill_name)

    if action == "install":
        return install_skill_from_url(skill_name, url)

    if action == "audit":
        if skill_name:
            target = os.path.join(SKILLS_DIR, skill_name)
            if not os.path.exists(target):
                target = os.path.join(SKILLS_DIR, f"{skill_name}.py")
            res = audit_skill_path(target)
            lines = [f"## 🛡 Auditoria de Skill — `{res['label']}`", f"- **Veredito:** **{res['verdict']}** | **Arquivos:** `{res['files_checked']}`"]
            for fd in res["findings"]:
                lines.append(f"- **[{fd['severity']}]** `{fd.get('file', '')}:{fd['line']}` — {fd['rule']}: `{fd['snippet']}`")
            if not res["findings"]:
                lines.append("- Nenhum padrão suspeito detectado.")
            return "\n".join(lines)
        # Audita todas
        items = discover_all_skills()
        if not items:
            return "[SKILLS]: Nenhuma skill encontrada em `skills/`."
        lines = ["## 🛡 Auditoria Geral de Skills (`skills/`)", "", "| Skill | Tipo | Gatekeeper | Alertas |", "|---|---|---|---|"]
        for s in items:
            lines.append(f"| `{s['id']}` | {s['kind']} | **{s['verdict']}** | {s['findings_count']} |")
        return "\n".join(lines)

    # Padrão: list
    items = discover_all_skills()
    if not items:
        return "[SKILLS]: Nenhuma skill instalada em `C:\\ORACULO\\skills\\`. Use `action='install'` com uma URL de `SKILL.md`."
    lines = ["## 📚 Catálogo de Skills Carregadas (`C:\\ORACULO\\skills\\`)", "", "| ID | Tipo | Gatekeeper | Descrição |", "|---|---|---|---|"]
    for s in items:
        lines.append(f"| `{s['id']}` | {s['kind']} | **{s['verdict']}** | {s['description'][:95]} |")
    return "\n".join(lines)

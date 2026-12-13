---
name: cyberdeck-recon-playbook
description: Fluxo estruturado de reconhecimento defensivo em rede local e auditoria web/SAST para o ORÁCULO Cyberdeck.
---

# Playbook de Reconhecimento Defensivo — Cyberdeck

Sempre que o Operador solicitar um levantamento completo de um host autorizado ou projeto local:

1. **Perímetro de Rede:** execute `network_recon` em modo `quick_scan` ou `service_scan` via Kali Linux WSL2.
2. **Cabeçalhos & TLS (quando houver HTTP/HTTPS):** execute `web_security_audit` na URL para avaliar HSTS, CSP, CORS e cookies.
3. **Código Local (quando houver repositório):** execute `repo_knowledge_graph` seguido de `code_security_audit` para mapear módulos e detectar segredos ou riscos estáticos.
4. **Síntese:** apresente os achados ordenados por severidade (CRÍTICO → ALTO → MÉDIO → BAIXO) com correções objetivas.

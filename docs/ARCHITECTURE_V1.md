\# ORÁCULO ARCHITECTURE V1



\## Objetivo



O ORÁCULO é o cérebro principal do sistema.



O Hermes é o executor principal do sistema.



\---



\## Responsabilidades do ORÁCULO



\* Memória

\* Intent Engine

\* Router

\* Observabilidade

\* Dashboard

\* Contexto

\* Tomada de decisão



O ORÁCULO não executa comandos diretamente.



\---



\## Responsabilidades do Hermes



\* Terminal

\* Arquivos

\* WSL

\* Processos

\* Automação

\* Skills executáveis



O Hermes não toma decisões.



\---



\## Fluxo Oficial



Usuário

→ Intent Engine

→ Router

→ Memória / Plugins / Hermes

→ Resposta



\---



\## Regra de Ouro



Nunca duplicar funcionalidades.



Antes de criar um módulo novo:



1\. Verificar se já existe.

2\. Verificar se Hermes já faz isso.

3\. Verificar se a funcionalidade pertence ao ORÁCULO ou ao Hermes.



\---



\## Estado Congelado



Data: 2026



Arquitetura congelada para evitar duplicações e crescimento desorganizado.




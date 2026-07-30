from core.providers.hermes_provider import run


# =========================
# HERMES PLANNER
# =========================
def generate_plan(

        goal_title,

        description):

    prompt = f"""

Você faz parte do sistema ORÁCULO.

Objetivo:

{goal_title}

Descrição:

{description}

Divida esse objetivo em uma sequência lógica de subtarefas.

Regras:

- uma tarefa por linha;
- frases curtas;
- sem numeração;
- sem explicações extras.

"""

    response = run(

        prompt

    )

    return response

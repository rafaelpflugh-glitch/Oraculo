from memory.agent.skill_registry import register_skill


def bootstrap_skills():

    register_skill(
        name="terminal",
        description="Executa comandos locais no sistema",
        layer="skills",
        tags=["system", "cmd", "automation"]
    )

    register_skill(
        name="network",
        description="Executa comandos de rede como ping",
        layer="skills",
        tags=["network", "internet"]
    )

    register_skill(
        name="hermes",
        description="Executa tarefas avançadas via Hermes Agent",
        layer="ai",
        tags=["agent", "linux", "automation"]
    )

    register_skill(
        name="qwen_llm",
        description="Modelo principal de raciocínio do ORÁCULO",
        layer="ai",
        tags=["reasoning", "chat"]
    )

    print("✔ Skills registradas com sucesso")


if __name__ == "__main__":
    bootstrap_skills()

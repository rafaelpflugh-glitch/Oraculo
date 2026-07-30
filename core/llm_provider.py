from core.model_executor import execute_model


def run_llm(prompt: str, provider: str):

    return execute_model(provider, prompt)

from langchain_core.language_models import BaseChatModel


def get_llm(provider: str, model: str) -> BaseChatModel:
    """Renvoie le modèle choisi (LLM_PROVIDER et LLM_MODEL)"""

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=model or "claude-haiku-5-5", max_tokens=4096)
    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model=model or "qwen2.5-coder:7b", temperature=0)

    raise ValueError(f"LLM_PROVIDER inconnu : {provider!r} (attendu : anthropic ou ollama)")
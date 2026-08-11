import os
from typing import Dict, Any, Type
from langchain_core.language_models.chat_models import BaseChatModel

def get_groq() -> Type[BaseChatModel]:
    from langchain_groq import ChatGroq
    return ChatGroq

def get_openai() -> Type[BaseChatModel]:
    from langchain_openai import ChatOpenAI
    return ChatOpenAI

def get_ollama() -> Type[BaseChatModel]:
    from langchain_ollama import ChatOllama
    return ChatOllama

LLM_PROVIDERS = {
    "groq": {
        "models": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
        "rate_limit": 100000,
        "free_tier": True,
        "class_loader": get_groq,
        "env_key": "GROQ_API_KEY",
        "default_model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    },
    "openai": {
        "models": ["gpt-4", "gpt-3.5-turbo"],
        "rate_limit": 1000000,
        "free_tier": False,
        "class_loader": get_openai,
        "env_key": "OPENAI_API_KEY",
        "default_model": os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    },
    "ollama": {
        "models": ["llama2", "mistral", "phi"],
        "rate_limit": None,
        "free_tier": True,
        "local": True,
        "class_loader": get_ollama,
        "env_key": None,
        "default_model": os.getenv("OLLAMA_MODEL", "llama2")
    }
}

def get_llm(provider_name: str, **kwargs) -> BaseChatModel:
    if provider_name not in LLM_PROVIDERS:
        raise ValueError(f"Unknown provider: {provider_name}")
        
    provider_config = LLM_PROVIDERS[provider_name]
    model_class = provider_config["class_loader"]()
    model_name = kwargs.get("model_name", provider_config["default_model"])
    temperature = kwargs.get("temperature", 0)
    
    if provider_name == "groq":
        api_key = os.getenv(provider_config["env_key"], "dummy-key")
        return model_class(model_name=model_name, temperature=temperature, groq_api_key=api_key)
        
    elif provider_name == "openai":
        api_key = os.getenv(provider_config["env_key"], "dummy-key")
        return model_class(model_name=model_name, temperature=temperature, openai_api_key=api_key)
        
    elif provider_name == "ollama":
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        return model_class(model=model_name, temperature=temperature, base_url=base_url)
        
    raise ValueError(f"Unsupported provider instantiation: {provider_name}")

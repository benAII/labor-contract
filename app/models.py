from functools import lru_cache

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app import config


def require_api_key() -> str:
    if not config.DASHSCOPE_API_KEY:
        raise RuntimeError(
            "未配置 DASHSCOPE_API_KEY：请将 .env.example 复制为 .env，并填入阿里云百炼 API Key"
        )
    return config.DASHSCOPE_API_KEY


@lru_cache
def get_chat_model() -> ChatOpenAI:
    return ChatOpenAI(
        model=config.MODEL,
        base_url=config.BASE_URL,
        api_key=require_api_key(),
        temperature=0.1,
        streaming=True,
    )


@lru_cache
def get_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        model=config.EMBEDDING_MODEL,
        base_url=config.BASE_URL,
        api_key=require_api_key(),
        check_embedding_ctx_length=False,
        dimensions=1024,
        chunk_size=10,
    )

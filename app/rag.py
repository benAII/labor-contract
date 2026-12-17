import json
from functools import lru_cache

import numpy as np
from langchain_core.tools import tool

from app import config
from app.models import get_embeddings


@lru_cache
def _load_index() -> tuple[np.ndarray, list[dict]]:
    vectors = np.load(config.VECTORS_FILE)
    chunks = json.loads(config.CHUNKS_FILE.read_text(encoding="utf-8"))
    return vectors, chunks


def load_index() -> tuple[np.ndarray, list[dict]] | None:
    if not (config.VECTORS_FILE.exists() and config.CHUNKS_FILE.exists()):
        return None
    return _load_index()


@tool
def search_contract(query: str) -> str:
    """检索本地劳动合同知识库，返回合同原文片段。

    用户询问合同条款、试用期、薪资、工作地点、工作时间、解除条件、
    保密、竞业限制、违约责任等问题时必须调用。query 使用简洁的中文
    关键词或问题，例如「试用期时长」「甲方解除合同的条件」。
    """
    index = load_index()
    if index is None:
        return "知识库尚未构建，请先运行 .venv\\Scripts\\python.exe -m app.ingest"

    vectors, chunks = index
    query_vector = np.array(get_embeddings().embed_query(query), dtype=np.float32)
    query_vector /= np.linalg.norm(query_vector) + 1e-10
    scores = vectors @ query_vector
    top_indices = np.argsort(scores)[::-1][: config.TOP_K]

    blocks = []
    for index_position in top_indices:
        chunk = chunks[int(index_position)]
        blocks.append(
            f"《{chunk['source']}》第{chunk['page']}页：\n{chunk['text'].strip()}"
        )
    return "\n\n---\n\n".join(blocks)

"""PDF 解析并构建本地向量索引。

用法：
    .venv\\Scripts\\python -m app.ingest
"""

import json

import numpy as np
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from app import config
from app.models import get_embeddings


def load_pdf_documents() -> list[Document]:
    pdf_files = sorted(config.DOCS_DIR.glob("*.pdf"))
    if not pdf_files:
        raise RuntimeError(f"docs 目录下没有 PDF 文件：{config.DOCS_DIR}")

    documents: list[Document] = []
    for pdf_path in pdf_files:
        reader = PdfReader(str(pdf_path))
        for page_index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if not text:
                continue
            documents.append(
                Document(
                    page_content=text,
                    metadata={"source": pdf_path.name, "page": page_index},
                )
            )
        print(f"已读取：{pdf_path.name}（{len(reader.pages)} 页）")
    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
        separators=["\n\n", "\n", "。", "；", ";", "，", " "],
    )
    chunks = splitter.split_documents(documents)
    return [chunk for chunk in chunks if chunk.page_content.strip()]


def build_index() -> None:
    documents = load_pdf_documents()
    chunks = split_documents(documents)
    if not chunks:
        raise RuntimeError("PDF 中没有解析出可用的文本内容")

    texts = [chunk.page_content for chunk in chunks]
    vectors = np.array(get_embeddings().embed_documents(texts), dtype=np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-10

    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    np.save(config.VECTORS_FILE, vectors)
    payload = [
        {
            "text": chunk.page_content,
            "source": chunk.metadata["source"],
            "page": chunk.metadata["page"],
        }
        for chunk in chunks
    ]
    config.CHUNKS_FILE.write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )
    print(f"已写入 {len(chunks)} 个文档块 → {config.INDEX_DIR}")


if __name__ == "__main__":
    build_index()

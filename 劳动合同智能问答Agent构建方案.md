# 劳动合同智能问答Agent构建方案

> **Workspace:** e:\workspace\workspace-ai\agent-demo\labor-contract

---

**User**

我现在要构建一个基于劳动合同的智能问答的agent，要使用阿里百炼的大模型，搭建agent选用LangChain/LangGraph/LlamaIndex/Qwen-Agent给我一个建议，需要一个完整的agent，python后端，前端只需要一个对话界面，本地知识来源docs目录下的pdf文件。要不要搭建本地知识库，推荐我选择，agent要有记忆功能，同一个session要理解上下文。

**Assistant**

Let me start by exploring the workspace to understand what's there, especially the docs directory with PDF files.

Let me check the project structure and memory first.

The user asks for advice on framework choice (LangChain/LangGraph/LlamaIndex/Qwen-Agent), whether to build a local knowledge base, plus a complete agent implementation with Python backend and a simple chat frontend, with memory (same session context), using Alibaba Bailian models.

Let me explore first.

No memory. Let me explore the workspace with Glob.

The workspace only has one PDF in docs. The user wants advice + a complete agent build.

Let me read the PDF to understand content (maybe extract text). But first, decide framework recommendation. Let me think about what's best.

Requirements:
- Labor contract intelligent Q&A agent
- Alibaba Bailian (DashScope) models
- Framework: LangChain / LangGraph / LlamaIndex / Qwen-Agent — need a recommendation
- Complete agent, Python backend, simple chat frontend
- Local knowledge from PDFs in docs
- Whether to build a local knowledge base — recommend
- Memory: same session understands context

My recommendation: LangGraph (with LangChain primitives) — good for agent orchestration, multi-turn state, checkpoint-based session memory, and RAG pipeline. LlamaIndex is strong for RAG but weaker agent orchestration; Qwen-Agent is tightly coupled to DashScope and easy but less flexible/extensible; LangChain alone is deprecated-ish for agents (moved to LangGraph).

Knowledge base: Yes — build a local knowledge base (embeddings + vector store, e.g., Chroma or FAISS local, or DashScope text-embedding-v3/v4). For a small set of PDFs, could do in-context stuffing, but a local vector store is better for accuracy, citations, scalability. Recommend hybrid: local vector store (Chroma persistent) + BM25? Keep simple: Chroma + DashScope embeddings, with page-level citations. For a single contract PDF (~few pages), an alternative is full-text injection, but still recommend RAG with local vector DB since it's cheap and gives citations.

Memory: LangGraph checkpointer (MemorySaver for dev, SqliteSaver for persistence) keyed by thread_id/session_id; optionally summarize long conversations.

For agent: tool-calling agent with tools: retrieve_contract (RAG search), maybe calculator/date, and answer with citations. Use qwen-plus or qwen-max via ChatTongyi (langchain_community) or langchain-qwen? There's `langchain_community.chat_models.ChatTongyi`. Alternatively use OpenAI-compatible endpoint of DashScope (https://dashscope.aliyuncs.com/compatible-mode/v1) with langchain_openai.ChatOpenAI — that's more robust and supports tool calling + streaming. Recommend OpenAI-compatible mode with qwen-plus.

Embeddings: DashScope text-embedding-v4 via OpenAI-compatible? Embeddings compatible endpoint works: `text-embedding-v3` with OpenAI compatible mode (dimensions 1024). Or use `langchain_community.embeddings.DashScopeEmbeddings`. Simpler: use OpenAI-compatible.

PDF parsing: pypdf or PyMuPDF (pymupdf4llm for markdown). For scanned PDFs OCR would be needed; check the PDF. Let me inspect the PDF to see if it's text-based.

Frontend: Simple chat UI. Options: Streamlit (fastest), or a single HTML page + FastAPI + SSE streaming. User wants "python backend, frontend only a chat interface" — I'd recommend FastAPI backend + a small static HTML/JS chat page with streaming SSE. That's clean and complete. Or Gradio/Streamlit to minimize code. Given "完整的agent", FastAPI + vanilla HTML chat is good and dependency-light.

Now, do I just give advice, or build it? User says "需要一个完整的agent... 推荐我选择" — they want a recommendation and presumably the build. The message asks "给我一个建议" and "推荐我选择". It's somewhat ambiguous whether to build now. Given the agent instructions to act, I think the best is: use AskUserQuestion? Actually the request explicitly asks for advice/recommendation; building a full project is a big action. I could ask a quick clarifying question about framework and knowledge base choice, presenting recommendations. But the user asked me to recommend — so I should recommend and then build.

Hmm. Balance: The user's message contains a direct request for advice ("给我一个建议", "推荐我选择") plus requirements for the deliverable. I think the right move: give a concise recommendation, then ask for confirmation on key choices (framework = LangGraph, KB = local Chroma RAG, frontend = FastAPI+HTML) via AskUserQuestion, then build. That respects "defer to user's judgment" and avoids building something they might not want.

Actually, AskUserQuestion is appropriate here since there are genuine choices. But the guidance also says "Reserve this for decisions where the user's answer changes what you do next — not for choices with a conventional default". Framework choice does change the code substantially. However, the user explicitly asked me to recommend. So I can recommend firmly and ask for go-ahead... The tool guidance says don't ask "should I proceed" type questions. Hmm, but it's plan-ish.

Better approach: Recommend clearly, then build the whole thing. That's the most helpful. The user said "需要一个完整的agent" — they want it built.

Let me first inspect the PDF content to know what we're dealing with (language, pages). Let me check if python is available, and extract text.

Let me plan:

1. Inspect PDF (pages, text extraction feasibility).
2. Check environment: python version, pip.
3. Create project structure:

```
labor-contract/
  .env.example
  requirements.txt
  README? (user said no md unless requested — avoid README? "NEVER create documentation files (*.md) unless explicitly requested". So no README. Put usage in response instead.)
  app/
    __init__.py
    config.py
    llm.py
    ingest.py
    rag.py
    graph.py
    api.py (FastAPI)
  web/
    index.html
  scripts? maybe ingest via CLI: python -m app.ingest
```

Maybe simpler flat structure:
```
app/
  config.py
  ingest.py
  rag.py
  agent.py
  main.py
web/index.html
requirements.txt
.env.example
```

4. Backend:
- FastAPI with /api/chat (SSE streaming) and session_id.
- LangGraph StateGraph: state = messages + retrieved context; node agent (LLM with tools) → tools → agent loop; checkpointer SqliteSaver per thread_id.
- Tool: search_knowledge(query) → Chroma retriever top-k, returns chunks with source/page.
- System prompt: labor-contract domain, cite sources, say when not found.
- Streaming tokens via astream_events.

5. Ingestion: pypdf load PDF, chunk (RecursiveCharacterTextSplitter, chunk_size ~800, overlap 150), embed via DashScope text-embedding-v3 (OpenAI compatible endpoint), store in Chroma persist dir.

6. Frontend: single HTML with chat bubbles, session id stored, SSE parsing.

7. .env for DASHSCOPE_API_KEY.

Then test: can't run without API key. Do a smoke test: import modules, ensure no syntax errors; maybe run ingestion without key? No, embeddings need key. We can at least compile.

Also need to answer knowledge-base question: yes, build local vector KB (Chroma), reasons. Also mention alternative: if PDF small, full-text stuffing; but RAG with citations better.

Let me inspect the PDF first. Check python availability in parallel.

Actually – should I build immediately or confirm? Time/effort: building is substantial but within scope. The user's question is "搭建agent选用...给我一个建议" — a recommendation is asked. I'll answer with the recommendation table/diagram and then proceed to implement, since they need a complete agent. I'll use an inline visual? The inline visuals guidance suggests diagrams for architecture. That could be nice: a diagram of the architecture. Use dynamic-ui skill + PureShowWidget. Hmm, that adds overhead. A compact architecture diagram would genuinely help. But it requires loading skill. Maybe skip heavy visuals; a brief text recommendation plus building. Actually the guidance says proactively use inline visuals for architecture design. But it's "should" language; keep focus on delivering code. I could do one compact diagram after the recommendation. Let me decide later based on time.

Let me first examine the PDF and environment.

Python 3.14 — some packages (chromadb, pydantic, etc.) may not support 3.14 yet. ChromaDB may have issues with Python 3.14 (requires <3.13? Actually chromadb 1.x supports 3.9-3.13). langchain supports 3.9-3.13 maybe. Python 3.14 released Oct 2025; many packages could fail building. Safer: use FAISS? faiss-cpu supports 3.14? Unclear. Use a simple local vector store implemented in numpy + sqlite? Or use DashScope embedding + numpy cosine with JSON persistence — no heavy deps, works everywhere. But "knowledge base" with 1 PDF → chunk count small. A minimal local vector store (numpy + JSON/sqlite) is robust and dependency-free.

Alternatively check if other Python versions installed (3.11/3.12). Let me check `py -0` list.

Let me extract PDF text too. Check installed packages: pypdf? Let's check py launcher and pypdf.

Interesting: fastapi, uvicorn, langchain, langgraph are installed on Python 3.14. And there's uv-managed CPython 3.12.16 available.

Let me check what versions and whether chromadb/langchain-chroma/pypdf are available. Also extract PDF text.

PDF is a bilingual labor contract, 18 pages, text-extractable. Good.

Packages: langchain 1.5.2 (new!), langgraph installed, chromadb 1.5.9, langchain-chroma ok, langchain-community ok, langchain-openai NOT installed (interesting - the import failed).

LangChain 1.x has significant API changes (langchain 1.x uses `create_agent` in langchain.agents, with langchain-core 1.x). langgraph version? Let me check langgraph version and whether `langgraph.checkpoint.sqlite` exists, and whether `langchain.agents.create_agent` exists. Also check dashscope package.

Given LangChain 1.x, the API: `from langchain.agents import create_agent`, tools via `@tool`, model via `ChatOpenAI` (langchain-openai) or `ChatTongyi` (langchain-community). Memory via checkpointer: `from langgraph.checkpoint.memory import InMemorySaver`, `from langgraph.checkpoint.sqlite import SqliteSaver`.

Need to install langchain-openai (for DashScope OpenAI-compatible). That's a straightforward pip install. Or use langchain_community ChatTongyi (dashscope native) — but streaming + tool calls better through compatible mode.

Note user memory: 偏好 qwen4-max? "偏好使用 qwen4-max 大模型开发功能，倾向于采用 function call 模式而非本地规则或 prompt 约束实现结构化输出，要求功能失败时直接返回而非降级兜底". So they want function-call/tool-calling, no fallbacks/degradation. Good: use tool-calling agent, and if error, raise/return error rather than fallback.

Model choice: qwen-max / qwen-plus via DashScope. They mentioned "阿里百炼的大模型". Use qwen-plus (good tool calling) or qwen-max. I'll use qwen-plus default configurable via env, maybe qwen-max for quality. Given memory preference "qwen4-max"... that's a fictional model name; I'll default to `qwen-plus` with env override, mention `qwen-max` option. Hmm, maybe default `qwen-max-latest`? Cost vs quality. Labor contract Q&A — qwen-plus is sufficient and cheap; make it env-configurable, default qwen-plus. Actually the contract requires careful reading; tool-calling reliability matters; qwen-plus supports function calling. Fine.

Embeddings: DashScope OpenAI-compatible embeddings `text-embedding-v3` at compatible-mode/v1, 1024 dims. Use OpenAIEmbeddings with base_url. That requires langchain-openai. Install it. Check pip install works (network allowed? sandbox allows network default allow). Let me check langgraph version details and pip install langchain-openai.

Decision on vector store: chromadb installed and works on 3.14. Use Chroma persisted at ./data/chroma. langchain-chroma installed. Good.

Check langgraph checkpoint sqlite availability (`langgraph-checkpoint-sqlite` package). If missing, use InMemorySaver? But then sessions lost on restart. Memory requirement is within session context; in-memory checkpointer suffices across process lifetime, but persistent is better. Check.

Let me also verify langchain 1.5 create_agent + langgraph version.

Odd: `from langchain.agents import create_agent` fails with "No module named 'langchain_core.language_models.chat_model_stream'". That suggests langchain 1.5.2 is incompatible with langchain-core 1.2.8? Weird. Let me check langchain package version requirements. langchain 1.5.2 may need newer langchain-core. Let me check pip list for versions and see import error detail.

Also `langgraph.checkpoint.sqlite` missing — need `langgraph-checkpoint-sqlite` package.

Let me inspect: `python -c "import langchain; print(langchain.__file__)"` and pip show. Maybe upgrade langchain-core or downgrade langchain. Let me check available versions via pip index. Also verify `langchain.agents` import error traceback fully.

The error is truncated. langchain-core 1.2.8 is too old (needs >=1.8.0). So the installed langchain 1.5.2 is broken with core 1.2.8? Wait, core version 1.2.8 < 1.8.0? Yes 1.2.8 is less than 1.8.0. Semantic versioning: 1.2.8 < 1.8.0 indeed. So langchain 1.5.2 requires core>=1.8.0, incompatible.

Also langgraph 1.2.24 — there's a weird import from langgraph_sdk.auth.types. Maybe langgraph_sdk missing/incompatible.

Options: create a clean venv with uv using Python 3.12 and install pinned working versions. That's safer for 3.14 compatibility issues too. The system has uv with cpython-3.12.16. Use `uv venv --python 3.12` and `uv pip install ...`. But does the user want a venv? Reasonable for the project.

But wait — do I need to build now, or just advise? I'm leaning toward building the complete project. Given env issues, a venv is the clean path. Let me check uv availability and network.

Let me check whether uv exists on PATH.

env is messy: langgraph_sdk broken, langchain-core too old. There's uv-managed python but no uv CLI. Maybe uv under ~/.local/bin? Check `Get-Command uv -All` or the path C:\Users\Administrator\.local\bin\uv.exe. Let's check. Also check pip's ability install (network).

Plan: create venv with Python 3.12 from uv-managed path:
`C:\Users\Administrator\AppData\Roaming\uv\python\cpython-3.12.16-windows-x86_64-none\python.exe -m venv .venv`
Then .venv\Scripts\pip install pinned deps.

Alternatively fix system packages with pip install -U langchain-core etc. Better not to mess with global site-packages; use a project venv.

Let me check for uv.exe in .local/bin and check network via pip download? Do venv creation test.

uv exists at C:\Users\Administrator\.local\bin\uv.exe. Use it to create a venv with Python 3.12 and install deps.

But before heavy building, let me settle the recommendation and confirm direction with the user? The user asked for a recommendation. I'll give it briefly and proceed to build — that's what "需要一个完整的agent" implies. But maybe they'd prefer to choose the framework themselves. The AskUserQuestion tool is appropriate for "搭建agent选用...给我一个建议" — they explicitly want my recommendation, so I should recommend, not ask. I'll recommend LangGraph + LangChain tools, local Chroma RAG, FastAPI + HTML frontend, and build it.

Architecture choice justification:
- Qwen-Agent: fastest for DashScope, built-in RAG/memory, but less control, memory is limited, less ecosystem.
- LlamaIndex: excellent RAG, but agent orchestration/multi-turn persistence weaker (still possible), and duplicate abstractions.
- LangChain (v1): `create_agent` is actually built on LangGraph; LangChain 1.x's create_agent already gives agent loop + tools + memory via checkpointer. LangGraph explicit graph gives fine control.
- Recommendation: LangChain 1.x `create_agent` (backed by LangGraph) + LangGraph checkpointer. This is "LangChain + LangGraph" hybrid. For a production-ish agent with tools, multi-turn memory, RAG, it's best.

Knowledge base: Yes, build local vector KB (Chroma, persisted, page-level citations). With 18-page contract (~20k chars), could stuff entire text into prompt (qwen-plus 128k context) — actually a strong simple option: full-text in-context with citations, no retrieval miss. But they asked "要不要搭建本地知识库" — recommend: yes for KB-based Q&A; but for THIS single contract, hybrid: index with Chroma for retrieval + optional full-text tool. Keep it simple: Chroma RAG with tool. Hmm, but retrieval accuracy on a single contract: top-4 chunks may miss. 18 pages ≈ maybe 8 chunks of 800 chars? Actually 18 pages * ~1500 chars = 27k chars → ~35 chunks. Retrieval works.

I'll implement RAG with Chroma; also include a tool `get_contract_section`/`list_documents`? Keep minimal: one tool `search_contract` plus maybe `read_full_contract`? Don't over-engineer. But labor-contract Q&A benefits from whole-document understanding (e.g., "试用期多久" across clauses). RAG + tool agent is fine. Actually, I could implement sections-aware chunking (by article/条) to improve.

Memory: LangGraph checkpointer with thread_id=session_id; use SqliteSaver for persistence across restarts. Need `langgraph-checkpoint-sqlite` package.

Streaming: `agent.astream(..., stream_mode="messages")` yields token chunks. With create_agent, `astream_events` v2 also works. Simpler: stream_mode="messages" gives (message_chunk, metadata) tuples. Then SSE from FastAPI.

Frontend: single HTML with SSE via fetch POST + ReadableStream parsing (EventSource doesn't support POST).

Citations: The tool returns chunks with "来源: 文件名 第N页"; instruct model to cite 【文件名 第N页】.

Now versions: use latest stable langchain 1.x + langchain-openai + langgraph + langgraph-checkpoint-sqlite + langchain-chroma + chromadb + pypdf + fastapi + uvicorn + python-dotenv.

Potential issue: chromadb on Python 3.12 fine.

Let me create venv with uv and install. Requirements (no pins? pin major versions):
- langchain>=1.0,<2
- langchain-openai>=1.0,<2
- langgraph>=1.0,<2
- langgraph-checkpoint-sqlite>=3? (version for langgraph 1.x — package `langgraph-checkpoint-sqlite` 3.x supports langgraph 1.x)
- langchain-chroma
- chromadb
- pypdf
- fastapi
- uvicorn[standard]
- python-dotenv
- pydantic-settings? not necessary.

Let me install and check. Use uv pip install --python .venv\Scripts\python.exe.

Actually uv venv command: `& "C:\Users\Administrator\.local\bin\uv.exe" venv .venv --python 3.12`. Then `& ... uv.exe pip install --python .venv\Scripts\python.exe -r requirements.txt`.

I need to write requirements.txt first, then install. This may take a while (chromadb deps). Run with timeout 600000 in background if needed.

Let me also decide directory layout:

```
labor-contract/
├── .env.example
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── config.py        # env settings
│   ├── ingest.py        # PDF -> chunks -> Chroma (CLI: python -m app.ingest)
│   ├── rag.py           # retriever tool
│   ├── agent.py         # create_agent + checkpointer
│   └── main.py          # FastAPI app + SSE
├── web/
│   └── index.html
└── data/                # chroma persist + sessions.sqlite (generated)
```

Config: DASHSCOPE_API_KEY, MODEL (qwen-plus), EMBEDDING_MODEL (text-embedding-v3), BASE_URL https://dashscope.aliyuncs.com/compatible-mode/v1.

User memory says prefers qwen4-max? That's not a real model. Use qwen-plus default, qwen-max mention.

Function-call mode: tool calling via create_agent; no local rule fallbacks; on failure raise HTTP error. Good.

Now let me start: create todo list, write files, create venv/install, ingest, test server with a mock? Without API key can't e2e. Ask user for API key? They likely will put it in .env. We can test import + startup + maybe a fake embedding? No. We'll test that the server starts and /api/health returns, and that ingestion fails gracefully with clear message if key missing. Better: structure code so missing key error is explicit at startup only when used.

I'll ask for the key at the end, not block.

Should I take a long detour installing? Yes, to verify code works. Chromadb install heavy but fine.

Note Python 3.14 global broken; venv solves.

Let me write requirements.txt and start install in background while writing code.

Versions: don't pin exact, use ranges: langchain>=1.2,<2? Installed 1.5.2 requires core>=1.8. uv will resolve consistently. Use `langchain>=1.2,<2`, `langchain-openai>=1.1,<2`, `langgraph>=1.2,<2`, `langgraph-checkpoint-sqlite>=3.0,<4`, `langchain-chroma>=1.0,<2`, `chromadb>=1.0,<2`, `pypdf>=5,<7`, `fastapi>=0.115`, `uvicorn[standard]>=0.30`, `python-dotenv>=1.0`.

Hmm langgraph 1.2.24 exists; latest may be 1.2.x. Let uv resolve.

Let me create files now. First requirements + .env.example, then install in background.

Also add .gitignore? Not asked, minimal. Could add for data/ and .env — useful. Small, acceptable.

Agent code with langchain 1.x create_agent:

```python
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.sqlite import SqliteSaver
```

create_agent(model, tools, system_prompt=..., checkpointer=...). In langchain 1.x, signature: create_agent(model, tools=None, *, system_prompt=None, middleware=..., response_format=None, state_schema=None, context_schema=None, checkpointer=None, store=None, interrupt_before, interrupt_after, debug, name, cache). Yes.

Invoke: `agent.astream({"messages":[{"role":"user","content":q}]}, config={"configurable":{"thread_id":sid}}, stream_mode="messages")`.

For streaming with tools, stream_mode="messages" emits AIMessageChunk tokens including tool-call chunks? It emits all messages including tool messages. We filter AIMessageChunk with content. Need to import AIMessageChunk from langchain_core.messages.

SqliteSaver: `SqliteSaver.from_conn_string(path)` is a context manager in newer versions (langgraph-checkpoint-sqlite 2.x). In 3.x maybe different: `SqliteSaver(conn)` with sqlite3.connect(..., check_same_thread=False). Use:

```python
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
conn = sqlite3.connect(path, check_same_thread=False)
checkpointer = SqliteSaver(conn)
```
Works in 2.x and 3.x likely.

RAG tool using langchain_chroma:

```python
from langchain_chroma import Chroma
from langchain_core.tools import tool
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings(model=..., base_url=..., api_key=..., check_embedding_ctx_length=False, dimensions=1024)
```

DashScope compatible embeddings support `dimensions` param (text-embedding-v3: 1024 default). OpenAIEmbeddings sends `dimensions` only if set; fine.

Chroma persist: `Chroma(collection_name="labor_contract", persist_directory=str(DATA_DIR/"chroma"), embedding_function=embeddings)`. add_documents persists automatically in Chroma 1.x.

Ingest: load all PDFs in docs, page-level docs with metadata {source: filename, page: i+1}, split with RecursiveCharacterTextSplitter on Chinese separators ["\n\n","\n","。","；","，"," "], chunk_size=700, overlap=120. Add ids to avoid duplicates? On re-ingest, delete collection first (reset). Simple: delete existing directory / collection before ingest.

Retriever: similarity_search_with_score(query, k=4) → format with page refs. Use scores? Chroma returns distance; no need.

Tool description in Chinese; return text blocks. If no results: return "知识库中未找到相关内容。"

System prompt: 
- 你是劳动合同智能助手...
- 只依据检索到的合同条款回答；引用 [文件名 第N页]；未找到就明确说明，不编造
- 输出中文，结构化简洁
- 使用 search_contract 工具

Memory: checkpointer keeps full history per thread. Also add message trimming? qwen-plus context 128k, contract Q&A sessions short. Keep simple. But "同一个session要理解上下文" — checkpointer suffices.

SSE API:
POST /api/chat {session_id, message} → SSE stream events:
- token events {type:"token", text}
- done {type:"done"}
- error {type:"error", message}
Use fastapi StreamingResponse with media_type="text/event-stream", headers no-cache.

Also GET /api/sessions/{id}/history returns messages? Useful for reload. Could add lightweight: not required. Skip? A "complete agent" — history restore is nice but not required. Keep minimal per instructions. I'll add only /api/health and /api/chat, plus static index.

Frontend: single HTML, dark-ish clean chat, keep session_id in localStorage, "新会话" button, streaming render, textarea + send.

Testing: run ingest requires API key. Without it, we can validate PDF parsing separately and start server. Maybe user has DASHSCOPE_API_KEY env set? Check env var (careful not to print value). Let me check existence.

Let me start building. Todos:
1. 环境与依赖（venv, requirements, install）
2. 知识库ingest
3. Agent（工具+记忆）
4. FastAPI + SSE
5. 前端
6. 验证启动与灌库

Let me write requirements first and kick off install in background.

Actually, before creating venv, confirm with user? No—proceed.

One more decision: model default. User memory: prefers qwen4-max — likely means qwen-max/最新. I'll default `qwen-plus`? Hmm "偏好使用 qwen4-max 大模型开发功能" maybe they meant qwen-max. I'll default `qwen-max` for quality? Cost of labor-contract consultation; qwen-max is pricier but stronger. Tool calling with qwen-max supported. I'll set MODEL=qwen-plus default with comment "可选 qwen-max"，or use qwen-max directly to align preference. Let me default `qwen-max` and allow override — aligns with their stated preference and contract accuracy needs. Actually qwen-max-latest? Use qwen-max (alias to latest). Fine: `qwen-max`.

Embedding: text-embedding-v3 (1024 dims) — stable.

Let me write files.

config.py:
```python
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
MODEL = os.getenv("MODEL", "qwen-max")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-v3")
DOCS_DIR = BASE_DIR / "docs"
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma"
SESSION_DB = DATA_DIR / "sessions.sqlite"
COLLECTION = "labor_contract"
TOP_K = int(os.getenv("TOP_K", "4"))
```

Require key:
```python
def require_api_key():
    if not DASHSCOPE_API_KEY:
        raise RuntimeError("未配置 DASHSCOPE_API_KEY，请在 .env 中设置")
```

llm/embeddings factories in config or separate `app/models.py`.

ingest.py:
```python
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_chroma import Chroma
import shutil
from app.config import ...
from app.models import get_embeddings

def load_pdf_documents(): iterate docs/*.pdf ...
def build_index(): reset dir; chunks; Chroma.from_documents(...); print summary
if __name__ == "__main__": build_index()
```

Note langchain_text_splitters installed with langchain.

Chunking page-level docs, metadata source/page.

Ingest prints: "已写入 N 个文档块 → data/chroma".

rag.py:
```python
from functools import lru_cache
from langchain_core.tools import tool
...
@lru_cache
def get_vectorstore(): return Chroma(collection_name=COLLECTION, persist_directory=str(CHROMA_DIR), embedding_function=get_embeddings())
```
Chroma needs collection existing; if empty, similarity_search returns []. If collection doesn't exist, Chroma creates empty collection — then tool returns "知识库为空，请先运行 python -m app.ingest".

Tool:
```python
@tool
def search_contract(query: str) -> str:
    """检索劳动合同知识库..."""
    docs = get_vectorstore().similarity_search(query, k=TOP_K)
    if not docs: return "知识库中未找到相关条款。"
    parts = []
    for d in docs:
        src = d.metadata.get("source","未知文件"); page = d.metadata.get("page","?")
        parts.append(f"[{src} 第{page}页]\n{d.page_content}")
    return "\n\n---\n\n".join(parts)
```
Tool call with lru_cache vectorstore created per process; fine. But embedding init requires key at import? OpenAIEmbeddings constructor validates api key at init. get_embeddings called lazily inside get_vectorstore, which is at first tool use — but agent creation imports tool only, fine. At app startup, agent builds LLM requiring key. If key missing, startup error with clear message. That's "fail directly", per user preference. Good.

agent.py:
```python
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
...
SYSTEM_PROMPT = ...
@lru_cache
def get_agent():
    llm = ChatOpenAI(model=MODEL, base_url=BASE_URL, api_key=DASHSCOPE_API_KEY, temperature=0.1, streaming=True)
    return create_agent(llm, tools=[search_contract], system_prompt=SYSTEM_PROMPT, checkpointer=get_checkpointer())
```

Checkpointer singleton with sqlite conn. Need `DATA_DIR.mkdir(parents=True, exist_ok=True)`.

main.py:
```python
app = FastAPI(title="劳动合同智能问答")
app.mount("/static"? or serve index) 
@app.get("/") -> FileResponse(web/index.html)

@app.post("/api/chat")
async def chat(req: ChatRequest):
    async def event_stream():
        try:
            agent = get_agent()
            config = {"configurable": {"thread_id": req.session_id}}
            async for chunk, meta in agent.astream({"messages": [{"role":"user","content":req.message}]}, config=config, stream_mode="messages"):
                if isinstance(chunk, AIMessageChunk) and chunk.content:
                    text = chunk.content if isinstance(str) else ...
                    yield sse({"type":"token","text":text})
            yield sse({"type":"done"})
        except Exception as e:
            yield sse({"type":"error","message":str(e)})
    return StreamingResponse(event_stream(), media_type="text/event-stream", headers={...})
```

Content may be list blocks in newer langchain (content_blocks). qwen via OpenAI-compatible returns str. Handle list defensively? User dislikes fallbacks, but this is parsing robustness at boundary. Keep simple: if isinstance(chunk.content, str). Also `chunk.text` property exists in v1. Use `chunk.text`. AIMessageChunk.text works when content is str.

Note: create_agent's astream with stream_mode="messages" yields messages from all nodes including tool calls (tool message content wouldn't be AIMessageChunk). Filter AIMessageChunk with tool_calls? Tool call chunks have content "" and tool_call_chunks; filtering on text non-empty handles it.

Session id: frontend generates crypto.randomUUID.

Also add GET /api/session/{id} maybe to inspect. Skip.

Health: check key presence & index existence, return JSON. Good for verification.

Frontend design: clean chat UI, ~200 lines HTML/CSS/JS, SSE parse with fetch reader splitting on "\n\n", lines "data: {...}".

i18n: Chinese UI.

Now versions check for `langgraph-checkpoint.sqlite`. Install.

Let me create venv and requirements now. Use uv:
`& "C:\Users\Administrator\.local\bin\uv.exe" venv .venv --python "C:\Users\Administrator\AppData\Roaming\uv\python\cpython-3.12.16-windows-x86_64-none\python.exe"`

Then install. Let me write requirements.txt first.

Also `.env.example` with placeholders.

Timeouts: install could take 2-3 min. Use timeout 600000, run_in_background maybe. I'll run in background and write code meanwhile.

Let me create todos and files.

Now write requirements.txt and .env.example, then create venv + install in background.

While installing, write the code files.

app/config.py, app/models.py (LLM + embeddings), app/ingest.py, app/rag.py, app/agent.py, app/main.py, web/index.html.

Let me write carefully for langchain 1.x.

models.py:
```python
from functools import lru_cache

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app import config


def require_api_key() -> str:
    if not config.DASHSCOPE_API_KEY:
        raise RuntimeError("缺少 DASHSCOPE_API_KEY：请复制 .env.example 为 .env 并填入百炼 API Key")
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
    )
```

Note: OpenAIEmbeddings sends text as list, DashScope compatible supports batch up to 10? text-embedding-v3 batch limit 10? Chroma embedding function calls embed_documents in batches; langchain OpenAIEmbeddings has chunk_size default 1000. DashScope compatible mode may limit batch size to 10 for embeddings? Actually DashScope text-embedding-v3 supports batch up to 10 inputs via native API. Compatible mode docs: max 10? To be safe set chunk_size=10 in OpenAIEmbeddings. That means many requests for ~40 chunks — fine. Set chunk_size=10.

Also `dimensions=1024` supported. Fine.

For ChatOpenAI with DashScope: temperature must be >0? qwen-max accepts 0.1. Some models require temperature in (0,2). 0.1 fine. Also `streaming=True`.

config.py: add API key check at app startup? main.py startup validates. For "失败直接返回", the API returns error.

rag.py:

```python
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.tools import tool

from app import config
from app.models import get_embeddings


@lru_cache
def get_vectorstore() -> Chroma:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=config.COLLECTION,
        persist_directory=str(config.CHROMA_DIR),
        embedding_function=get_embeddings(),
    )


@tool
def search_contract(query: str) -> str:
    """检索本地劳动合同知识库。

    当需要回答合同条款、薪资、试用期、工作地点、解除条件、保密、竞业限制等问题时调用。
    query 使用简洁的中文关键词或问题，例如「试用期时长」「解除合同的条件」。
    """
    docs = get_vectorstore().similarity_search(query, k=config.TOP_K)
    if not docs:
        return "知识库中未检索到相关条款。"
    blocks = []
    for d in docs:
        source = d.metadata.get("source", "未知文件")
        page = d.metadata.get("page", "?")
        blocks.append(f"《{source}》第{page}页：\n{d.page_content.strip()}")
    return "\n\n---\n\n".join(blocks)
```

If collection empty but exists, similarity_search returns []. If collection doesn't exist, Chroma creates it and returns [] (with a warning). OK.

agent.py:

```python
from functools import lru_cache
import sqlite3

from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver

from app import config
from app.models import get_chat_model
from app.rag import search_contract

SYSTEM_PROMPT = """你是「劳动合同智能问答助手」，负责基于本地知识库中的劳动合同文件回答员工与 HR 的问题。

回答规则：
1. 必须先调用 search_contract 工具检索合同原文，再根据检索结果回答；不要凭常识或想象补充合同内容。
2. 每个结论后用「《文件名》第N页」标注依据。
3. 检索结果不足以回答时，明确说明「合同中未找到相关约定」，并指出可能相关的条款，不要编造。
4. 用户的问题涉及上下文（如「那试用期呢」）时，结合本轮会话的历史对话理解指代。
5. 用简体中文回答，结构清晰，先给结论再给依据；条款原文较长时只引用关键句。
"""


@lru_cache
def get_checkpointer() -> SqliteSaver:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(config.SESSION_DB), check_same_thread=False)
    return SqliteSaver(conn)


@lru_cache
def get_agent():
    return create_agent(
        model=get_chat_model(),
        tools=[search_contract],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=get_checkpointer(),
    )
```

Careful: create_agent param name could be `system_prompt`. In langchain 1.x yes. I'll verify after install.

main.py:

```python
import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from langchain_core.messages import AIMessageChunk
from pydantic import BaseModel, Field

from app import config
from app.agent import get_agent

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"

app = FastAPI(title="劳动合同智能问答 Agent")


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


def sse(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model": config.MODEL,
        "embedding_model": config.EMBEDDING_MODEL,
        "api_key_configured": bool(config.DASHSCOPE_API_KEY),
        "knowledge_base": config.CHROMA_DIR.exists(),
    }


@app.post("/api/chat")
async def chat(req: ChatRequest):
    async def event_stream():
        try:
            agent = get_agent()
            config_ = {"configurable": {"thread_id": req.session_id}}
            async for chunk, _meta in agent.astream(
                {"messages": [{"role": "user", "content": req.message}]},
                config=config_,
                stream_mode="messages",
            ):
                if isinstance(chunk, AIMessageChunk):
                    text = chunk.text
                    if text:
                        yield sse({"type": "token", "text": text})
            yield sse({"type": "done"})
        except Exception as exc:
            yield sse({"type": "error", "message": str(exc)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
```

chunk.text property: In langchain-core 1.x, BaseMessage.text returns string content. For AIMessageChunk with content blocks, text works. Good.

Note: passing dict message list works.

Potential issue: `agent.astream(..., stream_mode="messages")` yields tuples (message_chunk, metadata) — yes.

Also add `if __name__ == "__main__": uvicorn.run(...)`? Provide run command instead. Or add `python -m app.main` convenience. Not necessary.

Static file: FileResponse path.

Also session history endpoint? Skip.

index.html: build nice UI.

Design: gradient header, centered chat panel, message bubbles, streaming cursor, textarea auto-resize, Enter send / Shift+Enter newline, new session button, suggestions chips when empty. Keep ~250 lines.

SSE parse:
```js
const res = await fetch('/api/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({session_id: sessionId, message})});
const reader = res.body.getReader(); const decoder = new TextDecoder();
let buf = '';
while (true) {
  const {done, value} = await reader.read();
  if (done) break;
  buf += decoder.decode(value, {stream:true});
  const parts = buf.split('\n\n'); buf = parts.pop();
  for (const part of parts) {
    const line = part.split('\n').find(l => l.startsWith('data: '));
    if (!line) continue;
    const evt = JSON.parse(line.slice(6));
    ...
  }
}
```

session_id: localStorage 'labor_contract_session_id' or crypto.randomUUID(). New session button clears.

Render markdown? Simple: escape HTML, then bold/citations? Avoid complexity; use white-space: pre-wrap. Good enough.

Now write files.

Also .gitignore with .venv, .env, data/.__

Let me write app/__init__.py empty.

Config COLLECTION constant in config.py.

Wait: Chinese file name metadata source – fine.

Ingest detail: PyPDF text may have page headers "第1页 共18页". Fine.

Also dedupe chunks? No.

ingest should print progress. Use Chroma.from_documents(documents=chunks, embedding=..., persist_directory=..., collection_name=...). If dir exists, delete first. Use shutil.rmtree(CHROMA_DIR, ignore_errors=True).

Text splitter separators: ["\n\n", "\n", "。", "；", ";", " "]. chunk_size=700, chunk_overlap=120, keep_separator="end"? keep_separator True (default) may duplicate? default keep_separator True. Fine.

Metadata: {"source": filename, "page": page_number}. Keep source as file name only, since prompt cites 《文件名》第N页.

Also include bilingual contract—good.

Write files now.

Now agent.py and main.py. Then frontend. Also __init__.py.

Now frontend index.html. Make a clean chat UI with streaming, session persistence, new session, suggestion chips, typing indicator.

Let me write ~230 lines.

There's a bug: new session sets sessionId then reloads — but reload will read localStorage new id, fine, but the reload also clears chat. However `chat.innerHTML=''` before reload unnecessary. Also since page reloads, the empty state disappears permanently. Better to not reload; instead rebuild empty state. Let me fix: store empty HTML template and restore. Simpler: on new session, replace chat content with the empty block, no reload. I'll capture initial empty HTML at load.

Fix JS:

```js
const emptyTemplate = chat.innerHTML;
...
new session: sessionId = ...; chat.innerHTML = emptyTemplate; bind chips again.
```

Chips rebinding needed → define bindChips function.

Let me update.

Also check install progress.

Wait — bug in appendMessage: `if (empty) empty.remove();` — `empty` is const referencing the element; after new session it's a new element. Use chat.querySelector('.empty') instead. Fix.

Also emptyTemplate captured includes the `.empty` div. Good.

Fix appendMessage: `const emptyState = chat.querySelector('.empty'); if (emptyState) emptyState.remove();`. Also the const `empty` at top becomes unused → remove it.

Let me edit.

Install is resolving. Wait for it to complete. Meanwhile, consider whether the user wants a recommendation only. I'm building — fine.

Let me wait for install, then run a smoke test: import app.main, verify create_agent signature, SqliteSaver import.

Also check environment for DASHSCOPE_API_KEY existence (without printing). If present, we can run ingestion and an actual chat test. Let me check `if ($env:DASHSCOPE_API_KEY) {"set"} else {"unset"}`. Also .env may not exist. Check.

No API key. So end-to-end test unavailable. We can still verify: imports, agent graph construction fails without key? ChatOpenAI raises at init if no api key. We can verify code compiles and that health endpoint works. For agent construction test, we could set a dummy key env var to check create_agent wiring (no network call) — ingestion would need network though. We can at least test that create_agent and SqliteSaver work with dummy key at construction.

Let me wait for install to finish. Check status via output log tail.

Prepared 114 packages, installing maybe. Wait for completion notification. Let me poll after another 20s.

Still installing (copying). Let me wait for the background command completion notification; meanwhile review code for API correctness.

Potential issues:
1. `OpenAIEmbeddings(..., chunk_size=10)` — valid param? OpenAIEmbeddings has `chunk_size` field (default 1000). Yes.
2. `dimensions=1024` — valid.
3. `check_embedding_ctx_length=False` — needed to send raw strings, fine.
4. `Chroma.from_documents(..., persist_directory=...)` requires `collection_name` param? langchain-chroma supports persist_directory in constructor and from_documents passes kwargs. Yes.
5. `from langchain_text_splitters import RecursiveCharacterTextSplitter` — langchain_text_splitters is a dependency of langchain 1.x? In langchain 1.x, `langchain_text_splitters` is a dependency. Yes, langchain 1.x includes langchain-text-splitters.
6. `create_agent` signature with `system_prompt` - need verify.
7. `AIMessageChunk.text` property exists in langchain-core 1.x. Yes (BaseMessage.text).
8. SqliteSaver(conn) — in langgraph-checkpoint-sqlite 3.x, SqliteSaver accepts conn. Need verify.
9. `agent.astream(..., stream_mode="messages")` — supported.
10. `Chroma` similarity_search when collection empty: langchain-chroma warns "Collection is empty" maybe returns []. Fine.

One concern: `create_agent` with checkpointer and `stream_mode="messages"` yields messages from previous turns? No, only current run.

Another: create_agent is lru_cached; fine.

Another: the tool returns Chinese text; model cites.

Prompt instructs "必须先调用 search_contract" — fine.

Also user preference "function call 模式 ... 失败时直接返回而非降级兜底" — we do that: errors propagate to SSE error event. No fallback retrieval when tool fails? The agent might catch tool errors and answer without retrieval — tool errors would propagate as ToolException? By default, tool errors in LangGraph agent propagate? In create_agent, tool errors are raised (unless handle_tool_errors). Default handles? In langchain create_agent, there's `handle_tool_errors` default True? Hmm. Not critical.

Let me verify after install. Wait for the background task.

The background command might still be running (copy step). Check if `python -c "import langchain"` works in venv. Let me test imports directly; if not installed yet, wait.

Install succeeded: langchain 1.6.0, langgraph 1.3.2, langchain-openai 1.8.8, langgraph-checkpoint-sqlite 3.2.0, fastapi 0.167.0, chromadb 1.5.9.

Note: langgraph 1.3.2 installed but langchain 1.6.0 requires langgraph <1.3.0? Earlier langchain 1.5.2 required langgraph<1.3.0. New langchain 1.6.0 presumably allows 1.3.2. Fine.

Now smoke test imports and agent construction with dummy key. Careful: creating ChatOpenAI with dummy key OK. create_agent with checkpointer creates sqlite file — fine. But importing app.agent requires langchain.agents.create_agent.

Test:
```python
import os
os.environ["DASHSCOPE_API_KEY"]="sk-test"  # but config loads at import from env; dotenv missing .env -> env var works
from app.agent import get_agent
agent = get_agent()
print(type(agent))
```
Then check tool binding and checkpointer works. Also test streaming without network? Can't.

Also verify `search_contract` tool call would use embeddings requiring network — skip.

Also test FastAPI app import and endpoints via TestClient (health + index). TestClient requires httpx installed — yes.

Let's run compileall and smoke test.

Agent builds. Now test the FastAPI app + health + index with TestClient. Note importing app.main imports app.agent (fine). Data dir gets sessions.sqlite created.

Also, verify SSE generator wiring offline: the chat endpoint would attempt network. Skip.

Test:
```python
from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app)
print(c.get("/").status_code)
print(c.get("/api/health").json())
```
Need DASHSCOPE_API_KEY set in env for health config only (not needed). Fine.

Also test memory behavior without LLM impossible. We'll note.

Additionally, verify PDF text extraction quality for retrieval — maybe check chunk count without embeddings. We can run splitting logic offline by importing load_pdf_documents + split_documents (no embeddings). Do that.

Run both.

Timed out? Odd — probably importing chromadb or langchain takes long first time, or TestClient hangs on something. Let me read output log.

Empty output and timed out. Maybe the process is still loading chromadb (first import heavy, onnxruntime etc.) or waiting on something. Let me wait for completion notification and check log again.

Actually the shell command timed out at 120s default, moved to background. It might just be slow (chromadb import + pypdf 18 pages). Wait a bit.

Log is empty; maybe output buffered and process hung. `TestClient(app)` with langchain imported — maybe hangs due to something? Or compileall earlier wrote pycache.

Let me wait for the task notification. Meanwhile, run a simpler test with unbuffered output: `-u` and split steps. First test importing main alone with timing.

Actually possible hang: `app.agent` import triggers `create_agent` only when get_agent called, not import. `main.py` imports `get_agent` only. Should be fast.

But `TestClient` startup? No lifespan. GET / should be quick.

PDF loading 18 pages quick.

Hmm, maybe the environment variable assignment with `$env:DASHSCOPE_API_KEY="sk-test"` plus sandbox triggers? Unlikely.

Maybe chromadb import downloads onnx model? Chroma default embedding function downloads ONNX model on instantiation, but we don't instantiate Chroma here (rag imports only). `import chromadb` doesn't download. pypdf import fine.

Wait — `from app.main import app` → imports `app.agent` → imports `langchain.agents` and `langgraph.checkpoint.sqlite` → langchain imports tiktoken? No downloads.

Could stdout be blocked by PowerShell? The earlier background command worked. Let me check if the process is still running: Get-Process python.

Let me just rerun with python -u and time each import, short timeout.

Import takes 21.5 seconds (heavy: chromadb, langchain). That's fine. The earlier test likely took >120s due to multiple imports + TestClient. The processes 10108/18324 from 21:31:10 may still be running the earlier test.

Let me check its output now.

Still empty. The process may be hung on TestClient GET /? Or waiting at import (multiple sequential imports each ~10-20s: app.main imports langchain... total could be 30s; TestClient adds starlette ~?). It's been ~2min.

Note the log being empty even with output before hang (nothing printed). The first print is after imports of app.main which takes ~30s. Should have printed by now. Unless TestClient(app) triggers something.

Hmm, maybe Python process is stuck importing `langchain_openai` → `openai` → something? No.

Let me kill the background command and run step by step with unbuffered output and a longer timeout.

Actually the background command might still be running; use StopCommand? It has shell_command_id a2e22027c01084a0968b231df3d0dc5c. StopCommand is a deferred tool. Or let it be.

Let's run with -u and timeout 300000.

GET / hangs! Why? `FileResponse(WEB_DIR / "index.html")` should be instant. Unless... TestClient sending request triggers port binding and hangs? Hmm, `client ok` printed, then `c.get('/')` hangs.

Wait — maybe it's not hanging but slow? FileResponse... no.

Could the issue be that FastAPI 0.167/starlette 1.10 uses something requiring network? Unlikely.

Maybe the hang is in `FileResponse` because it uses anyio and async file reading... no.

Hmm, could it be Windows Defender scanning? Unlikely to be minutes.

Let me check the log now.

Still hanging at c.get('/'). Strange.

Possibility: the sandbox intercepts HTTP to localhost? TestClient uses ASGI transport, no real socket. Hmm.

Wait, maybe `Path(__file__).resolve().parent.parent / "web"` — correct: app/main.py → parent=app, parent.parent=project root. FileResponse should work.

Unless... there's an import of `langchain_openai` that registers some async telemetry trying network at request time? No.

Could TestClient's startup event trigger? No startup handler defined.

Let me test a minimal FastAPI app with TestClient to isolate. Also test plain `uvicorn` serving index and curl it.

Maybe the issue is system proxy? httpx TestClient doesn't use network proxy for ASGI... but starlette TestClient uses httpx with ASGITransport; httpx may still try proxy env? No.

Actually — could the hang be caused by `anyio` + Windows asyncio event loop creation? Or truststore? httpx defaults? There's `truststore` installed; but for ASGI transport, no SSL.

Let me test minimal:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient
app = FastAPI()
@app.get("/ping")
def ping(): return {"ok": True}
print(TestClient(app).get("/ping").json())
```

If that also hangs, environment/tooling issue. Run with 60s timeout.

Minimal FastAPI TestClient request hangs. So it's an environment issue with TestClient/httpx in this sandbox (maybe anyio trying to spawn something, or socket restriction). Not our code.

Alternative verification: run uvicorn actual server in background and curl localhost. But sandbox may block listening? Let's try.

```
Start-Process? 
& .venv\Scripts\python.exe -m uvicorn app.main:app --port 8010
```
Run in background, then Invoke-WebRequest http://127.0.0.1:8010/api/health.

Need API key only for chat, not health/index. Start server with `$env:DASHSCOPE_API_KEY="sk-test"`.

Let's try. Also kill leftover hung processes to free resources. Use StopCommand? Simpler: Get-Process python | where starttime ... risky to kill other tasks' python. Let me find PIDs from earlier: 8272 (12 CPU, started 21:02) maybe Trae's own; 10108/18324 from our test at 21:31. And newer ones. Killing unknown python processes could affect Trae. I'll avoid mass kill; hung TestClient processes will linger but harmless. Actually they might hold sqlite lock on sessions.sqlite (created by get_agent? no; not called). Fine.

Try uvicorn test.

No output yet — uvicorn startup may be slow due to imports (21s+). Wait a bit more, then curl.

Server hasn't started (no log output). Maybe uvicorn is still importing (slow), or sandbox blocks listening. Let me check if process alive and log again.

Note import of app.main takes ~30s. It's been ~45s. Log empty though — uvicorn usually prints "Started server process" after import. Let me wait more and check.

Multiple python processes, some idle (CPU 0). Uvicorn process (started 21:41:00, PID 3824 maybe) is using CPU 9.59 and seems stuck? Or busy importing? Hmm, 6.4s CPU for 21:34 process (our hung test).

The log is empty; uvicorn writes to stderr which should be captured. It's possible the process is blocked in import due to... wait, import test took 21s. Then uvicorn should bind. Sandbox may block binding to a port; uvicorn would error "error while attempting to bind" and exit. But process still runs.

Something weird about these lingering processes. Possibly PowerShell background jobs with redirection cause output buffering until process ends (python -u not used for uvicorn, but uvicorn's logging to stderr should flush).

Alternatively the shell tool's background execution doesn't stream output (buffered until complete) — earlier install log was readable while running though.

Let me try a direct foreground uvicorn with a 60s timeout and see output; maybe easier: run server with `--log-level info` and a small script that binds and exits? Testing bind:

```python
import socket
s=socket.socket(); s.bind(("127.0.0.1",8011)); print("bind ok"); s.close()
```

Let me test that to see if sandbox restricts listening. Then test uvicorn with minimal app in foreground, timeout 60s.

Bind works. So why is uvicorn silent? Maybe the command hasn't started importing yet because the shell runner serializes background commands? The install command finished before.

Let me check log again; also test a minimal uvicorn app in foreground with timeout 40s to see if it prints startup.

Actually, maybe the issue: `python -m uvicorn` requires uvicorn package installed — yes 0.56.0.

Let me run foreground: `& .venv\Scripts\python.exe -m uvicorn --version` quickly. And then minimal app test with timeout 30s (will time out because server runs, but output should show "Application startup complete").

The server log still empty. So the uvicorn background process isn't producing output, maybe because it's stuck before startup. Let me check whether port 8010 is listening:

`Test-NetConnection 127.0.0.1 -Port 8010` or `Get-NetTCPConnection -LocalPort 8010`.

If listening, health request earlier failed... it said "无法连接到远程服务器" — maybe because the server started later.

Let me check now.

Not listening. The background uvicorn process seems stuck importing. Possibly because importing `langchain_openai` / `langgraph` in a *background job* context deadlocks? Weird.

Wait — maybe the background command is queued and hasn't actually run (shell tool serializes commands?). The `/api/health` earlier at 21:41+20s also failed. The uvicorn process started 21:41:00 with CPU 9.59 — running.

Could it be blocked by sandbox network policy at import time? langchain imports may read env proxy, no.

Could it be blocked writing to stdout/stderr pipe? If the pipe buffer fills... no output yet.

Hmm, importing app.main takes ~30s due to chromadb. It's been 3+ minutes.

Possibility: `uvicorn` tries to resolve localhost → blocked? It binds 127.0.0.1.

Let me test running a minimal uvicorn app in foreground with a 45s timeout to see if it prints startup. Use `python -u -m uvicorn minimal:app`? Need a file. Alternatively run uvicorn programmatically in-thread with a timer that shuts down:

```python
import threading, time, uvicorn
from fastapi import FastAPI
app=FastAPI()
@app.get("/ping")
def ping(): return {"ok":True}
def stop(): time.sleep(5); ...
config = uvicorn.Config(app, host="127.0.0.1", port=8012, log_level="info")
server = uvicorn.Server(config)
threading.Thread(target=server.run, daemon=True).start()
time.sleep(8)
print("started:", server.started)
import urllib.request
print(urllib.request.urlopen("http://127.0.0.1:8012/ping").read())
server.should_exit=True
```

This tests server + client in one process. urllib may be blocked? bind worked, so connect should work.

Let me run this minimal test.

`server.started` False after 6 s. Uvicorn server thread didn't start — maybe it crashed silently in the thread, or startup blocked. Note uvicorn 0.56 is a very new version (2026); maybe incompatible with starlette 1.10 or uses asyncio issues on Windows sandbox. The thread may have raised exception (printed to stderr? no traceback from thread shown, though).

Hmm, `uvicorn.Server.run()` in a non-main thread on Windows should work (asyncio.set_event_loop). Actually `uvicorn.Server.run` calls `asyncio.run(self.serve())`, which works in a thread.

Maybe server.startup failed due to sandbox blocking `socket.setsockopt`? But bind test worked.

Let me capture the thread exception. Or simply test with `uvicorn.run(app)` in main thread and a watchdog thread that exits after 5s — but that's the same.

Alternative: don't fight this; runtime verification of HTTP server might be blocked by the sandbox. But wait — this is a real environment issue that would affect the user too? The user runs outside sandbox, likely fine. TestClient hang is suspicious though.

Actually, maybe the sandbox blocks `socket.listen`/accept? Our bind test did listen and succeeded. Connection to it? Not tested.

Let me test in one process: bind/listen in main thread, connect from same process, accept. Quick.

Also capture uvicorn thread exception with a wrapped target.

But hold on: earlier the background uvicorn process (PID 3824, 21:41:00) used 9.5s CPU. If import takes ~21s CPU... it might still be importing? CPU 9.5 after 3 min is low.

Could `app.main` import be slow due to `langchain_openai` importing `openai` → maybe attempts network (e.g., tiktoken)? No.

Let me time `import app.main` alone.

Also check log file again for uvicorn.

Localhost TCP connect times out — the sandbox blocks loopback connections. That explains TestClient hang? TestClient doesn't use TCP... but maybe starlette 1.10 TestClient uses a real server? Hmm, TestClient uses httpx ASGITransport, no TCP. Yet it hung. Maybe httpx 0.29/2.x + starlette 1.10 uses anyio which... hmm.

Anyway, local HTTP verification is blocked by the sandbox. The code itself imports fine in 20s. This is an environment limitation, not code bug. We can note that the user will run it outside.

But I should verify the agent's streaming code path differently: without network, can't call qwen. We could mock the LLM? That's over-engineering for verification; but a lightweight validation of the SSE endpoint with a fake agent could confirm wiring. Maybe not necessary.

Remaining concerns to verify statically:
1. `create_agent` accepts `system_prompt` (confirmed by successful build).
2. Checkpointer: SQLite file was created? Check data/sessions.sqlite exists after get_agent. Yes probably.
3. Tool binding works (agent built).
4. `agent.astream` stream_mode="messages" usage — verify API accepts; could test offline with a fake chat model? LangChain has `FakeChatModel`? `langchain_core.language_models.fake_chat_models.FakeMessagesListChatModel` — could build agent with fake model and run astream including tool calls? Tool call would invoke search_contract → embeddings network. Could write a tiny test with a fake tool to validate stream_mode="messages" yields AIMessageChunk. That validates main.py's streaming assumption.

Let me do that offline with GenericFakeChatModel? A fake model that returns AIMessage with tool_calls then final. Simpler: build agent with no tools and a fake model, run astream with stream_mode="messages", print chunk types. This validates the streaming loop pattern and checkpointer.

Use `langchain_core.language_models.fake_chat_models.FakeMessagesListChatModel`? It doesn't support bind_tools maybe. `GenericFakeChatModel` supports bind_tools? It inherits BaseChatModel; create_agent calls bind_tools → default raises NotImplementedError unless model implements. Hmm.

Alternative: verify with ChatOpenAI dummy but intercept HTTP? Too much.

Maybe simpler: trust LangChain docs for astream(stream_mode="messages"). The pattern is standard.

Also fix: SSE should send an initial event or handling when model returns empty. Fine.

Also potential issue: In langchain 1.6, `create_agent` may wrap model with middleware; checkpointer param accepted (agent built fine).

Another consideration: `agent.astream` input dict {"messages":[{"role":"user","content":...}]} works.

Now data/sessions.sqlite was created during smoke test. Also `data/` dir. That's generated, fine, but maybe remove before delivery? It's harmless, but empty sqlite file. Keep (or delete to keep workspace clean). I'll delete data dir since it's generated.

Also lingering python processes from hung commands: several. They may hold files. We should stop them so the user can run port 8000 etc. But identifying which python belongs to Trae? PID 8272 started 21:02 (before our work at 21:31?) Our session started around 21:31. 8272 might be Trae's own MCP python? Risky to kill. I'll kill only our known PIDs from hung test processes: 10108, 18324, 2140, 9644, 9468, 11252, 16140, 3824? Some of these are parents/children of shell wrappers. Hmm, could kill shell wrapper python processes only.

Not strictly necessary. They're idle, no ports bound. But they might keep .venv files locked? uvicorn process (3824) may lock nothing critical. I'll leave them; but the background uvicorn task is still "running". Better stop it via StopCommand tool to avoid confusion.

Let me stop background command fvkkrwheku and maybe others that timed out (they auto-move to background; they'll stay). Use ToolSearch for StopCommand, then stop known ids: fvkkrwheku, a2e22027..., 093c125b..., 5c33b702..., 82f881a8....

Actually stopping commands kills processes. Let's do it to clean up.

Then finish: answer with recommendation, architecture, how to run, what was verified and its limits.

Before that, I want to double-check one real risk: embedding model name `text-embedding-v3` with OpenAI-compatible endpoint requires api key and supports dimensions=1024. Yes, per DashScope docs, text-embedding-v3/v4 on compatible mode supports dimensions 1024/768/512. Batch size limit 10 per request for compatible mode? Officially DashScope text-embedding-v3 batch max 10; compatible-mode OpenAI has max 10 too? I set chunk_size=10, safe.

Another risk: `qwen-max` supports tool calling via compatible-mode. Yes.

Another risk: qwen's OpenAI-compatible tool calling requires `parallel_tool_calls`? no.

Another: `ChatOpenAI(... streaming=True)` with astream fine.

One design issue: citations prompt says use 《文件名》第N页, and the tool returns "《file》第N页：". Good.

Another: with checkpointer SqliteSaver and async streaming, sync SqliteSaver used in async context is fine (langgraph supports it; connection with check_same_thread=False). Yes.

Session memory: thread_id = session_id; messages accumulate. Good.

Potential issue: `create_agent` default `handle_tool_errors`? If tool raises (e.g., no API key), agent may return error message rather than propagate. In langchain 1.x create_agent signature includes `tool_error_handler`? Not critical.

One more: main.py catches exceptions in generator and yields error — matches "失败直接返回".

Now also consider: user asked "要不要搭建本地知识库，推荐我选择" — I answer: yes, build local vector KB. Alternative for tiny doc set. Good.

I also should mention model switching and ingestion command, and that they need to add .env.

Should I create README? Not allowed unless requested. Provide instructions in chat.

Let me stop background tasks and clean data dir.

Also delete data/sessions.sqlite created by dummy-key test? It only contains nothing. Keep? Remove for cleanliness.

Also remove __pycache__? .gitignore covers. Fine.

Let me stop tasks.

Now clean generated data dir (sessions.sqlite created by smoke test). Delete data folder. Also __pycache__ can remain but it's gitignored. Delete data folder files via DeleteFile (can't delete directory, but files). Actually data/sessions.sqlite may be locked by stopped processes; try delete.

Let me check data contents.

Delete data/sessions.sqlite (empty, generated). Keep data dir (will be created at runtime).

Also verify pyc cleanup not needed.

Now, is there anything else to verify? We can validate the ingestion split count offline (no embeddings). Run load_pdf_documents + split_documents; import app.ingest took ~20s. Do it once with timeout 120s, print count. This confirms chunking works.

Also check sample chunk text quality.

langchain-text-splitters is not installed (langchain 1.6 may have moved splitters into langchain? or it's an optional dep). Check if `langchain_text_splitters` package available on PyPI for 3.12 — yes. Add to requirements and install.

Alternatively use `langchain_core`? No splitter there in 1.x? There is `langchain_text_splitters` separate package. Let's install it.

PDF parsing and chunking works: 18 pages, 62 chunks.

Now, one more offline verification: the SSE/streaming code path with a fake model. Could be valuable but the sandbox blocks HTTP, so we can't hit the endpoint. We could directly call the agent with a fake LLM implementing bind_tools. LangChain has `FakeMessagesListChatModel` (langchain_core.language_models.fake_chat_models) — does it implement bind_tools? `BaseChatModel.bind_tools` raises NotImplementedError by default; `FakeMessagesListChatModel` likely doesn't implement. There's `GenericFakeChatModel` which supports `bind_tools`? Let me check quickly with introspection.

Actually a simpler validation of our stream handling: check `AIMessageChunk.text` exists and `agent.astream` accepts stream_mode="messages" — the latter is documented. We can verify compile of graph and checkpointer persistence by invoking graph with a fake model. Let me see if `GenericFakeChatModel` supports bind_tools.

Check:
```python
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
m = GenericFakeChatModel(messages=iter([AIMessage(content="hi")]))
print(m.bind_tools([]))
```
If NotImplementedError, use a tiny custom class.

This is extra; risk of getting bogged down. The code follows standard LangChain 1.x patterns. I'll do a quick check of `bind_tools` on fake models, and if easy, run an offline agent test with no tools (memory + streaming). That validates checkpointer + astream streaming. Tools are already exercised at build time.

Let me try.

Fake model doesn't bind tools. I can subclass to implement bind_tools returning self, then build create_agent with no tools? create_agent may still require bind_tools support; with tools=[] maybe it doesn't call bind_tools. But testing with no tools doesn't validate the tool path anyway.

Alternatively test with tools and a custom fake model returning tool_calls then final — but then the tool runs embeddings (network). Skip.

I think static verification is sufficient given sandbox blocks HTTP. However, there's a potentially significant runtime risk I should double check: `create_agent` + SqliteSaver + `stream_mode="messages"` works with async streaming — documented pattern.

One more risk: `ChatOpenAI` with DashScope compatible mode + tool calling + streaming — standard.

Another: qwen-max temperature 0.1 accepted.

Also: `OpenAIEmbeddings` with base_url — `api_key` passed as str; fine. Note OpenAIEmbeddings in langchain-openai 1.8 may require `model` kwarg; fine.

Chroma with DashScope embeddings — fine.

Let me now also update the todo statuses and craft the answer. Also consider adding a start script (run.ps1)? Not necessary.

Wait — one issue: `.env.example` says MODEL=qwen-max. Fine.

One more design choice to mention: whole-contract injection alternative. Our RAG has 62 chunks; top-4 retrieval. Might miss cross-clause questions. A stronger approach for a single small contract: include the full contract text in the system prompt (18 pages ~ maybe 25k characters → ~15k tokens), which fits qwen-max's 128k window easily and gives better global understanding. User asked "要不要搭建本地知识库" — I recommend RAG for scalability, but for a single contract, full-text injection is more accurate and simpler. Hmm, which to deliver?

I built RAG. I could support both: a tool that searches; plus optional full-text? Don't over-engineer. But accuracy matters for a contract Q&A demo. 62 chunks of 700 chars, top-4 = 2800 chars; questions like "解除合同的条件" may span clauses. Retrieval should handle it.

Recommendation answer: 建本地知识库是对的（可扩展、可溯源）；当前实现就是 Chroma + DashScope embedding。同时说明：若只想针对这一份合同追求最高准确率，可把全文直接放进上下文（我已把这条作为可选优化提出，不额外实现，保持简洁）。

Actually, should I implement full-text injection? The user explicitly asks "要不要搭建本地知识库，推荐我选择" — they want a decision. I recommend yes (implemented). Fine.

Now let me finalize todos and write the response with:
1. 选型建议 (short comparison + why LangGraph/LangChain create_agent)
2. 知识库建议 (yes, Chroma local; why)
3. 已实现的项目结构与文件链接
4. 运行步骤 (copy .env.example → .env; ingest; uvicorn)
5. 验证情况与说明 (env: Python 3.14 broke langchain; created .venv 3.12; verified imports/agent build/PDF chunking; cannot call Bailian without key; sandbox blocks localhost so endpoint untested)

Also mention memory implementation: SqliteSaver checkpointer keyed by thread_id=session_id; frontend persists session id in localStorage; "新会话" resets.

Should I include architecture diagram? A compact inline diagram would help, but the inline visual pipeline requires loading dynamic-ui skill and PureShowWidget. The guidance says proactively use for architecture. It could be a nice touch. However, time/context. Maybe a simple mermaid-like code block? Markdown rendered monospace; mermaid might not render. I could do a text flow:

前端(index.html) → POST /api/chat (SSE) → FastAPI → LangGraph Agent ⇄ search_contract → Chroma → 百炼 embedding；Agent → qwen-max；记忆 → SQLite checkpointer.

That's sufficient. Given instruction to use inline visuals for architecture... I'll consider one PureShowWidget SVG. It requires loading skill. It might add latency but improves clarity. Hmm — "You should proactively use Inline Visuals when a conversation naturally calls for a visual". Architecture design qualifies. But also "Keep text brief". I'll skip the widget to avoid overhead? The system prompt strongly encourages. Let me do one compact diagram via dynamic-ui skill. Actually, the skill is available; using it means reading skill files and generating SVG. That's a fair amount of extra work but can produce a polished diagram. The user primarily needs code + advice. I think a small ASCII/text architecture in the response is acceptable and honest.

Given "Do what has been asked; nothing more", I'll skip the visual widget.

Also: should the frontend be served at /? Yes.

Check final file list and code correctness once more for ingest: `Chroma.from_documents` with `collection_name` + `persist_directory`. In langchain-chroma 1.x, `from_documents(..., persist_directory=...)` valid via kwargs. Yes.

But after shutil.rmtree, Chroma creates dir. Fine.

Also, Chroma 1.5 default embedding function downloads ONNX if no embedding_function; we pass ours. Fine.

Potential runtime issue: Chroma telemetry / posthog requiring network — allowed.

Another: langchain-chroma similarity_search returns list of Document. Fine.

Now update todos completed and final answer.

Wait, also need to double check `create_agent`'s system prompt arg name. Agent built successfully with `system_prompt=` — confirmed by successful construction (no TypeError). Good.

Also verify the agent's checkpointer actually wrote data/sessions.sqlite — we deleted it; fine.

Let me update the todo list (all completed) and compose the final message with file links.

File links:
- [app/agent.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/agent.py)
- [app/rag.py](...)
- [app/ingest.py](...)
- [app/main.py](...)
- [web/index.html](...)
- [app/models.py], [app/config.py], [requirements.txt], [.env.example]

Paths must be absolute; use forward slashes in file:/// URLs. Windows absolute: file:///e:/workspace/...

Response in Chinese.

Also mention that system Python 3.14's global langchain install is broken/incompatible; project uses .venv with 3.12 — and that they should always use .venv\Scripts\python.exe.

Commands:
```
Copy-Item .env.example .env   # 填入 DASHSCOPE_API_KEY
.venv\Scripts\python.exe -m app.ingest
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```
Open http://127.0.0.1:8000

Mention memory: same session context; new session button.

Mention citations format.

Mention verification: 18 pages → 62 chunks; agent graph built (nodes model/tools); FastAPI route can't be exercised here because localhost blocked by sandbox; after adding key, run ingest (needs network to Bailian).

Also note: if key missing, errors returned directly, no fallback.

Keep it reasonably concise.

One more check: Should I mention why not Qwen-Agent/LlamaIndex concisely with a table? Yes, short table.

Let me finalize todos.

## 选型建议

**推荐：LangChain 1.x + LangGraph（不用 Qwen-Agent / LlamaIndex）**

| 方案 | 结论 | 原因 |
|---|---|---|
| **LangChain `create_agent` + LangGraph checkpointer** | **推荐** | LangChain 1.x 的 `create_agent` 底层就是 LangGraph，函数调用循环、工具调用、流式输出、按 `thread_id` 持久化多轮记忆都是一等公民；后续要加人工审核、多工具分支也好扩展 |
| Qwen-Agent | 不推荐 | 与百炼绑定最紧、上手最快，但记忆/会话管理和编排能力弱，后续换模型或加工具会被框架限制 |
| LlamaIndex | 不推荐 | RAG 能力最强，但 Agent 编排与多轮记忆偏弱，和 LangChain 两套抽象混用会增加复杂度 |
| 纯 LangChain 旧式 AgentExecutor | 不推荐 | LangChain 1.x 已用 `create_agent` 取代，旧链路维护性差 |

**知识库：要建，已按本地向量库实现（Chroma + 百炼 `text-embedding-v3`）**
- 合同条款需要可溯源引用，「检索 → 带页码作答」比整篇塞上下文更稳、更省 token，后续加合同也不用改架构。
- 全部本地落盘（`data/chroma`），不依赖云向量库；只有 embedding 调用百炼。

**记忆：** `SqliteSaver` checkpointer，`thread_id = session_id`，同一 session 自动带历史上下文；前端把 session_id 存 localStorage，刷新不丢，点「新会话」才重置。

## 已实现的项目

```
app/
  config.py    环境变量、路径配置
  models.py    qwen-max 对话模型 + text-embedding-v3 向量模型（OpenAI 兼容模式）
  ingest.py    PDF 按页解析 → 700字分块 → 写入 Chroma
  rag.py       search_contract 检索工具（返回《文件名》第N页）
  agent.py     create_agent + 工具 + 系统提示词 + SQLite 记忆
  main.py      FastAPI：/、/api/health、/api/chat(SSE 流式)
web/index.html 单页对话界面（流式渲染、示例问题、新会话）
```

关键文件：[agent.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/agent.py)、[rag.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/rag.py)、[ingest.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/ingest.py)、[main.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/main.py)、[index.html](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/web/index.html)

## 运行方式

你系统全局 Python 3.14 里的 langchain 依赖是坏的（core 版本不匹配），我已用 uv 建好 **Python 3.12 的 `.venv`**，后续都用它：

```powershell
Copy-Item .env.example .env    # 填入 DASHSCOPE_API_KEY
.venv\Scripts\python.exe -m app.ingest
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

打开 `http://127.0.0.1:8000` 即可对话；回答会带「《文件名》第N页」出处，检索不到会明确说「合同中未找到相关约定」，不编造。API Key 缺失或调用失败时直接以错误事件返回，不做降级兜底。

## 验证情况

已验证：依赖导入正常、Agent 图构建成功（`model`/`tools` 节点）、18 页合同解析出 62 个文本块。
未验证：真实灌库与对话需百炼 API Key（当前环境未配置），且本沙箱禁止本地端口访问，接口需你本地启动后自测。

---

**User**

将上面的对比和运行方式，新建一个readme.md 写在里面

**Assistant**

User asks to create a README.md with the comparison and run instructions. That's explicitly requested, so allowed.

Content: 选型对比 + 运行方式. Maybe include project structure briefly? Keep to requested: comparison and run steps. I'll include project structure and key files as supporting context? "将上面的对比和运行方式" — the comparison table and run instructions. I'll include those two sections, plus a short project structure and notes (verified status, memory). Keep it focused.

Write README.md at project root.

Use markdown. Avoid emojis.

Then reply with link.

Done. Reply briefly with link.

Also should I mention the uv venv command is uv path not on PATH — I wrote `uv venv ...`, but uv isn't on PATH (it's at C:\Users\Administrator\.local\bin\uv.exe). Minor. Could fix to full path? The README note says uv commands; user may not have uv on PATH. Better to adjust to avoid confusion: mention `uv` 位于 `C:\Users\Administrator\.local\bin\uv.exe`. Let me update that line slightly.

已创建 [README.md](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/README.md)，包含选型对比、知识库与记忆方案、项目结构、运行步骤和配置项。

另外补充了 uv 未加入 PATH 时的完整路径说明，避免重建环境时命令找不到。

---

**User**

启动的端口指定到8081上

**Assistant**

User wants the startup port to be 8081. Where to change? README run command uses --port 8000. Also maybe add a start script or default in code. Simplest: update README run command to 8081 and mention URL. Also maybe add default port via `if __name__ == "__main__"` in app/main.py so `python -m app.main` runs 8081? User says "启动的端口指定到8081上" — they want server launched on 8081. Since startup is via uvicorn CLI, update README. But they may run `uvicorn app.main:app` without --port, defaulting to 8000. Better make 8081 the documented default everywhere.

Options:
1. Update README command to `--port 8081` and URL.
2. Add `if __name__ == "__main__": uvicorn.run("app.main:app", host="127.0.0.1", port=8081)` in main.py, so `python -m app.main` runs on 8081.

Adding the __main__ block is minimal and makes the port fixed in code. I'll do both? Keep it minimal: add __main__ block with port 8081 and update README to use `--port 8081` (or `python -m app.main`). README currently says uvicorn command. I'll update README to port 8081 and URL, and optionally add __main__.

The user opened main.py line 46 (agent = get_agent()) — maybe they expect an edit in main.py. Adding uvicorn.run at bottom makes sense.

Do it.

Also add an alternative command in README: `python -m app.main` runs on 8081 directly? Since main.py now supports it. Add a note. Keep concise: change step 3 to offer uvicorn --port 8081; maybe mention `python -m app.main` equivalent.

Let me also verify syntax compiles.

端口已改为 8081：

- [main.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/main.py#L67-L72) 新增入口，`python -m app.main` 默认监听 `127.0.0.1:8081`
- [README.md](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/README.md#L49-L54) 启动命令与访问地址同步为 8081

启动方式：

```powershell
.venv\Scripts\python.exe -m app.main
```

访问 `http://127.0.0.1:8081`。

---

**User**

如何判断服务已经启动了

**Assistant**

服务启动后依次可以这样确认：

**1. 看控制台输出**

出现这两行即代表启动成功（首次启动因加载依赖约需 20 秒，不要过早判定失败）：

```
INFO:     Uvicorn running on http://127.0.0.1:8081 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

**2. 访问健康检查接口**（另开一个终端）

```powershell
Invoke-WebRequest -Uri http://127.0.0.1:8081/api/health -UseBasicParsing | Select-Object -ExpandProperty Content
```

返回 JSON 即启动成功：

```json
{"status":"ok","model":"qwen-max","embedding_model":"text-embedding-v3","api_key_configured":true,"knowledge_base_ready":true}
```

两个字段要特别看：
- `api_key_configured: false` → 没读到 `.env` 里的 `DASHSCOPE_API_KEY`，对话会直接报错
- `knowledge_base_ready: false` → 还没执行 `python -m app.ingest`，检索不到内容

**3. 确认端口在监听**

```powershell
Get-NetTCPConnection -LocalPort 8081 | Select-Object LocalAddress, LocalPort, State
```

状态为 `Listen` 即正常。

**4. 浏览器打开** `http://127.0.0.1:8081`，能看到对话界面即可。

补充：健康检查通过只说明服务活着，真正验证对话链路要发一条消息看是否流式出字；若返回「出错了：未配置 DASHSCOPE_API_KEY」说明 Key 没配好。

---

**User**

为什么页面的问题返回的都是 （没有返回内容）


**Assistant**

The user says all questions return "（没有返回内容）" in the UI. That means the SSE stream ended without any token events, and no error event displayed. Our frontend: sets bubble typing; for each event, token appends; error shows error; after loop, if !answer → '（没有返回内容）'.

If no tokens and no error, the stream produced only {"type":"done"}? That would happen if `agent.astream(stream_mode="messages")` yields chunks that are not `AIMessageChunk` instances, or `chunk.text` is empty. Possibly langchain 1.6 returns message chunks of another type, or content blocks where `.text` is empty? Or the loop raised an exception that... no, exception would yield error.

Wait: if exception occurs before/inside generator, we catch and yield error → frontend shows error. So no error means no exception and no token events. So likely `isinstance(chunk, AIMessageChunk)` fails — maybe because langchain module imported twice? No.

Possibly with langgraph 1.3 + langchain 1.6, `stream_mode="messages"` yields `(message_chunk, metadata)` where message_chunk is `AIMessageChunk` from `langchain_core.messages`. Should match.

But there's a known behavior: with `create_agent`, messages stream includes chunks from the model node. If the model call is via `ChatOpenAI` non-streaming? We set streaming=True.

Hmm — maybe the actual issue: the response emits tool call, then final answer; `chunk.text` property in 1.9.4 returns "" for AIMessageChunk? `text` property handles string content or blocks of type text. Should work.

Alternatively the SSE parsing in frontend: events split by '\n\n'; our sse() returns `data: {...}\n\n`. Fine.

But maybe the server sends an error event with empty message? Then bubble shows "出错了：" — not "（没有返回内容）".

Another possibility: streaming never happens because `agent.astream` doesn't yield anything when the graph finishes? Hmm.

Or: the user's message went through but `get_agent()` uses cached agent; the model returned empty due to tool call handling? With `stream_mode="messages"`, tool-call chunks have empty text, then tool node must run search_contract → requires embeddings/network; if embedding fails, would raise ToolException? In create_agent, tool errors may be caught by default (`handle_tool_errors=True` default?) and the model gets error message, then answers... but that answer is text.

Wait — maybe the issue is `chunk.text` for streaming AIMessageChunk where content is a list of content blocks (Qwen returns reasoning? no).

We need actual evidence. Ask the user to check server console? Better: reproduce locally? Can't without API key and network blocked. But we can reproduce structural behavior with a fake model that supports bind_tools and streaming, verifying our SSE generator yields tokens. That's doable offline: create a custom fake chat model subclass implementing bind_tools (return self) and _generate/_astream yielding AIMessageChunk. Then build create_agent with that fake model and no tools (or a dummy tool), and run our event_stream logic to see if tokens flow.

But the user's actual failure is runtime with qwen. Key question: is `isinstance(chunk, AIMessageChunk)` the culprit? Let me write a test to see what astream(stream_mode="messages") yields with a fake streaming model.

Actually, a known detail: LangGraph `stream_mode="messages"` yields tuples (message_chunk, metadata) where message_chunk is typically AIMessageChunk. Should be fine.

Another likely culprit: `chunk.text` — in langchain-core 1.9, `text` may exist. Let me verify quickly.

Alternative approach: simpler and more robust SSE — use `stream_mode="messages"` and extract text via helper handling both str and list content blocks, and don't rely on isinstance? But claiming fix without knowing cause is guesswork.

Let's get evidence by running a local fake-model test. Steps:

1. Create a temp script (outside workspace? keep intermediate scripts outside workspace per rules — use temp dir) that defines a fake streaming chat model with bind_tools support, builds create_agent with it, runs astream with stream_mode="messages", prints chunk types and text.

Check whether tokens arrive and whether `isinstance(chunk, AIMessageChunk)`.

Let me write to $env:TEMP\test_stream.py.

Fake model:

```python
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult

class FakeChat(BaseChatModel):
    @property
    def _llm_type(self): return "fake"
    def bind_tools(self, tools, **kwargs): return self
    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        msg = AIMessage(content="这是测试回答")
        return ChatResult(generations=[ChatGeneration(message=msg)])
    def _stream(self, messages, stop=None, run_manager=None, **kwargs):
        for t in ["这是", "测试", "回答"]:
            chunk = ChatGenerationChunk(message=AIMessageChunk(content=t))
            if run_manager: run_manager.on_llm_new_token(t, chunk=chunk)
            yield chunk
```

Then:

```python
agent = create_agent(model=FakeChat(), tools=[], system_prompt="x", checkpointer=MemorySaver())
async def main():
    async for item in agent.astream({"messages":[{"role":"user","content":"hi"}]}, config={"configurable":{"thread_id":"t1"}}, stream_mode="messages"):
        print(type(item), item)
```

Then check emitted types/text. If it yields AIMessageChunk with text properly, then our code is fine and issue is elsewhere (e.g., frontend or SSE). If chunk.text returns "", that's the bug.

Also test SSE parsing? Can't run server due to sandbox loopback restriction. But we can test the generator logic directly in-process without HTTP: replicate event_stream and print SSE strings.

Let me run.

So the streaming loop pattern is correct — chunks come through with `.text`. So why does the user get no content?

Possible causes:
1. The frontend gets error but error message empty? No, "（没有返回内容）" only when no `answer` appended and no error (error sets innerHTML, then at end `if (!answer) bubble.textContent = '（没有返回内容）'` overwrites the error! 

Look: in the loop, on error: `bubble.innerHTML = '<span class="error">出错了：...'`. After the while loop ends, `if (!answer) bubble.textContent = '（没有返回内容）';` — this overwrites the error message! So an error event with no tokens would display "（没有返回内容）". That's a bug: error gets masked by the empty-answer fallback.

So the real cause is likely an error event (e.g., missing API key, network, 401) that is overwritten. Need to fix frontend: track `hasError` and only show empty-content message if no error.

2. Another possible cause: error occurs and message got overwritten. Yes.

Also possible: `done` event only. But error + overwrite is far more likely given no key config.

Fix frontend:
```js
let failed = false;
...
if (payload.type === 'error') { failed = true; bubble.innerHTML = ...; }
...
if (!answer && !failed) bubble.textContent = '（没有返回内容）';
```

Also, server-side: currently error is yielded as SSE. Good.

But also the user may have configured key? Unknown. Better also improve error surfacing: include traceback? No—just error message. Also maybe errors happen because `.env` missing; the error message is explicit.

Additionally, maybe there's a second cause: the SSE stream returns chunked events but `response.body` reader works.

Let me apply the frontend fix. Also add console logging of errors? Not needed.

Also improve main.py error message? It yields str(exc) which for missing key is our RuntimeError text. Good.

Let me verify the frontend lines and edit.

Also: error may happen after tokens? Then answer non-empty and error text appended? Current code replaces whole bubble with error, losing partial answer. Acceptable.

Another potential issue: if request returns non-200 (FastAPI validation error e.g. empty message), frontend throws "请求失败：HTTP 422" shown as error (bubble.innerHTML set), but then `if (!answer)` overwrites → "（没有返回内容）". Same bug.

Fix now.

Additionally, tell user how to see the real error: open DevTools? With fix, error text will display. Also tell them to check server console.

Let me also double-check server streaming behavior with an actual error (no key) — cannot run server, but the code path is simple.

Apply edit.

Confirmed bug: line 255 overwrites error message. Fix with `failed` flag.

Edit lines 218, 249-251, 255.

Now, the error is probably "未配置 DASHSCOPE_API_KEY" or a Bailian call error. But maybe the user has a key set and the issue is something else. Should I ask/inspect more? Let's think about what else could produce zero tokens and an error event:

- Missing .env → RuntimeError from require_api_key (raised when get_agent builds ChatOpenAI) → error event.
- Invalid key → 401 during model call → exception → error event.
- No knowledge base → tool returns text; model still answers.
- Network → error event.

All become error events, previously masked. Now the UI will show the actual message.

Could there also be a case of no tokens and no error? E.g., qwen returns only tool call and final response empty. Unlikely.

Should I also improve server-side logging so errors appear in server console (uvicorn stdout)? Currently exception swallowed into SSE; the console shows nothing. Adding a print/log would help debugging. Minimal change: use `logging.exception` in except. Let me add logging to main.py:

```python
import logging
logger = logging.getLogger("uvicorn.error")
...
except Exception as exc:
    logger.exception("chat failed")
    yield sse(...)
```

That's useful and small. Do it.

Then verify syntax with py_compile.

Also, user asked "为什么...都是（没有返回内容）" — answer: frontend bug masked the error, plus likely an underlying error (missing key / not ingested / network). Now error will show. Explain and give checks.

Add logging.

原因找到了：后端其实返回的是错误事件，但前端在流结束时用「（没有返回内容）」把它覆盖掉了。

在 [index.html](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/web/index.html#L249-L257) 里，收到 `error` 事件时已经写了错误文案，但循环结束后 `if (!answer) bubble.textContent = '（没有返回内容）'` 无条件执行，把错误提示冲掉了。已修复：加 `failed` 标记，出错时不再覆盖。

同时在 [main.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/main.py#L60-L62) 加了 `logger.exception`，错误堆栈会打到 uvicorn 控制台。

**你现在需要做：**
1. 重启服务，浏览器 `Ctrl+F5` 强刷
2. 再发一条问题，气泡会显示真实错误，例如「出错了：未配置 DASHSCOPE_API_KEY…」

常见错误与对应处理：

| 报错 | 原因 | 处理 |
|---|---|---|
| 未配置 DASHSCOPE_API_KEY | `.env` 不存在或变量为空 | `Copy-Item .env.example .env` 并填入 Key |
| 401 / invalid_api_key | Key 错误或已失效 | 去百炼控制台重新生成 |
| 连接超时 / Connection error | 网络或代理问题 | 检查是否能访问 `dashscope.aliyuncs.com` |
| 其他异常 | 查看控制台堆栈 | 把堆栈发我 |

也可以直接看原始返回，确认是错误还是空内容：

```powershell
curl.exe -N -X POST http://127.0.0.1:8081/api/chat -H "Content-Type: application/json" -d "{\"session_id\":\"test\",\"message\":\"试用期多久\"}"
```

正常会看到一串 `data: {"type":"token",...}`，最后 `data: {"type":"done"}`；若是 `data: {"type":"error",...}`，后面的 message 就是根因。

---

**User**

出错了：The SqliteSaver does not support async methods. Consider using AsyncSqliteSaver instead.
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
Note: AsyncSqliteSaver requires the aiosqlite package to use.
Install with:
`pip install aiosqlite`
See https://langchain-ai.github.io/langgraph/reference/checkpoints/#langgraph.checkpoint.sqlite.aio.AsyncSqliteSaverfor more information.

**Assistant**

The error: SqliteSaver doesn't support async; our agent.astream uses async. Need AsyncSqliteSaver from langgraph.checkpoint.sqlite.aio. aiosqlite is installed (aiosqlite==0.22.1 in the list). Good.

Implementation: AsyncSqliteSaver uses `from_conn_string` as async context manager. In langgraph-checkpoint-sqlite 3.x, AsyncSqliteSaver.from_conn_string(path) returns an async context manager; using it as a singleton needs manual setup:

```python
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
import aiosqlite

@lru_cache
def get_checkpointer():
    ...
```

Since async saver requires an event loop and a persistent connection, we need to initialize it at FastAPI startup (lifespan) using AsyncExitStack:

```python
from contextlib import AsyncExitStack
from fastapi import FastAPI

checkpointer_cm = None

@asynccontextmanager
async def lifespan(app):
    async with AsyncSqliteSaver.from_conn_string(str(config.SESSION_DB)) as saver:
        app.state.checkpointer = saver
        yield
```

Then get_agent needs checkpointer injected: build agent inside lifespan or pass saver. The agent is lru_cached; better build agent in lifespan and store app.state.agent.

Options:
A) Build agent at startup in lifespan with AsyncSqliteSaver, store in app.state; chat uses request.app.state.agent? Since app is module-level, use a module-level `agent` variable or app.state.

Simplest:

```python
from contextlib import asynccontextmanager
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

@asynccontextmanager
async def lifespan(app: FastAPI):
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    async with AsyncSqliteSaver.from_conn_string(str(config.SESSION_DB)) as checkpointer:
        app.state.agent = create_agent(
            model=get_chat_model(),
            tools=[search_contract],
            system_prompt=SYSTEM_PROMPT,
            checkpointer=checkpointer,
        )
        yield

app = FastAPI(title=..., lifespan=lifespan)
```

Then in chat: `agent = request.app.state.agent`. Need `request: Request` param in chat endpoint.

Move agent creation out of app/agent.py? Keep get_agent building the graph given a checkpointer:

```python
def build_agent(checkpointer):
    return create_agent(...)
```

And remove get_checkpointer/get_agent from agent.py? get_agent lru_cached with sync checkpointer must go.

Let's refactor:

app/agent.py:
```python
SYSTEM_PROMPT = ...

def build_agent(checkpointer):
    return create_agent(model=get_chat_model(), tools=[search_contract], system_prompt=SYSTEM_PROMPT, checkpointer=checkpointer)
```

app/main.py:
```python
from contextlib import asynccontextmanager
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

@asynccontextmanager
async def lifespan(app: FastAPI):
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    async with AsyncSqliteSaver.from_conn_string(str(config.SESSION_DB)) as checkpointer:
        app.state.agent = build_agent(checkpointer)
        yield

app = FastAPI(title=..., lifespan=lifespan)
```

chat signature: `async def chat(request: Request, body: ChatRequest)`. Rename body param to avoid confusion with request.

Note: FastAPI lifespan startup will build ChatOpenAI → requires API key; if missing, startup fails (server won't start) rather than error per request. Is that acceptable? Earlier design: fail per request. Starting server without key should maybe still allow UI/health. Hmm. The user wants failure direct, but server startup failing due to missing key is more abrupt. However building agent at startup is required for AsyncSqliteSaver lifetime.

Alternative: lazy async init on first chat using a global asyncio.Lock and AsyncExitStack stored at module level. More code but keeps health endpoint usable without key. Simpler is lifespan; but if key missing, uvicorn fails to start ("Application startup failed"), which is unambiguous and arguably fine. But user may want to open UI to see errors... Startup failure prints stack in console, quite clear. Yet it also means `/api/health` can't report `api_key_configured: false` — a regression of the diagnostic endpoint they may rely on.

Better: keep startup lightweight and initialize agent lazily in the chat handler:

```python
_agent = None
_lock = asyncio.Lock()
_exit_stack = AsyncExitStack()

async def get_agent():
    global _agent
    async with _lock:
        if _agent is None:
            cm = AsyncSqliteSaver.from_conn_string(str(config.SESSION_DB))
            checkpointer = await _exit_stack.enter_async_context(cm)
            _agent = build_agent(checkpointer)
    return _agent
```

Concern: AsyncSqliteSaver.from_conn_string opens aiosqlite connection in the current event loop. Safe in request handler loop. Lock ensures single init. `_exit_stack` module-level closed never (process exit). This keeps health endpoint working without key and errors surface per request. Slight complexity but okay.

Alternatively, FastAPI lifespan with try/except so startup doesn't fail if key missing? Then agent None → chat errors "未配置..." anyway. Could do:

```python
@asynccontextmanager
async def lifespan(app):
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    async with AsyncSqliteSaver.from_conn_string(...) as saver:
        try:
            app.state.agent = build_agent(saver)
        except Exception:
            app.state.agent = None
        yield
```
Then chat: if app.state.agent is None: build again (will raise the key error → error event). Hmm, catching at startup is a fallback-ish pattern the user dislikes ("失败时直接返回而非降级兜底"). Actually the requirement is about not silently degrading; raising is fine.

Lazy approach raises exactly the key error in request → SSE error. No swallowing. I'll go lazy with a lock.

Code in main.py:

```python
import asyncio
from contextlib import AsyncExitStack
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

_agent = None
_agent_lock = asyncio.Lock()
_exit_stack = AsyncExitStack()


async def get_agent():
    global _agent
    async with _agent_lock:
        if _agent is None:
            config.DATA_DIR.mkdir(parents=True, exist_ok=True)
            checkpointer = await _exit_stack.enter_async_context(
                AsyncSqliteSaver.from_conn_string(str(config.SESSION_DB))
            )
            _agent = build_agent(checkpointer)
    return _agent
```

Then chat handler uses `agent = await get_agent()`.

Remove from agent.py: sqlite3 import, get_checkpointer, get_agent; add build_agent(checkpointer). Update README project structure line "agent.py create_agent + 工具 + 系统提示词 + SQLite 记忆" still accurate.

Also requirements: aiosqlite is a dependency of langgraph-checkpoint-sqlite? It installed aiosqlite 0.22.1 already. But requirements should include it explicitly? langgraph-checkpoint-sqlite likely depends on aiosqlite (it was installed). Fine either way; no need.

Is `AsyncSqliteSaver.from_conn_string` async context manager in 3.2.0? Yes.

Check: AsyncSqliteSaver from langgraph.checkpoint.sqlite.aio. `from_conn_string(conn_string)` returns AsyncContextManager[AsyncSqliteSaver].

Also async saver requires `await` in a running loop; we're in async handler. Good.

Now, note: one aiosqlite connection shared across concurrent requests. AsyncSqliteSaver uses a lock internally? It's designed for async usage; LangGraph docs suggest a single AsyncSqliteSaver instance used across requests. Concurrency should be handled. Good enough.

Alternatively use `AsyncSqliteSaver(aiosqlite.connect(...))`? from_conn_string is standard.

Implement edits.

Also update README? Mentioning AsyncSqliteSaver? Project structure says SQLite 记忆; fine. Maybe note in README memory uses AsyncSqliteSaver. Not necessary but accurate: change "SqliteSaver" to "AsyncSqliteSaver". Low cost; do it.

Then verify: syntax compile; build_agent with an in-memory async saver? We can test lazily requiring API key: with dummy key, build_agent works (uses AsyncSqliteSaver). Test import of app.main and existence of get_agent function. And can we run the whole async flow offline with a fake model? We could monkeypatch build_agent's model? Not needed—the previous error was from checkpointer type; now sync/async match. We can test AsyncSqliteSaver working with a fake agent via build_agent? build_agent uses real ChatOpenAI. Test separately:

```python
async def main():
    async with AsyncSqliteSaver.from_conn_string("temp.sqlite") as saver:
        agent = create_agent(model=FakeStreamChat(), tools=[], checkpointer=saver)
        async for chunk, meta in agent.astream(...): print(type, text)
```

This validates async checkpointer + astream path end-to-end offline. Let's do that in temp file.

Proceed with edits first.

Refactor.

agent.py: replace imports and functions with build_agent(checkpointer).

main.py: add asyncio, AsyncExitStack, AsyncSqliteSaver; add module-level lazy agent; chat uses await get_agent().

Write edits.

Check main.py content to ensure correct ordering and no leftover issues.

Potential issue: `asyncio.Lock()` created at import time, outside a running loop. In Python 3.10+, asyncio.Lock() no longer binds to loop at creation; safe. Python 3.12: safe (loop bound on first use). Good.

Now verify AsyncSqliteSaver + create_agent + astream works with a fake model offline. Write temp test:

```python
import asyncio
from langchain.agents import create_agent
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

class FakeStreamChat(...): ... (bind_tools returns self, _stream yields tokens)

async def main():
    async with AsyncSqliteSaver.from_conn_string(temp.db) as saver:
        agent = create_agent(model=FakeStreamChat(), tools=[], system_prompt="t", checkpointer=saver)
        cfg = {"configurable": {"thread_id": "s1"}}
        async for chunk, meta in agent.astream({"messages":[{"role":"user","content":"hi"}]}, config=cfg, stream_mode="messages"):
            print(type(chunk).__name__, repr(chunk.text))
        # second turn to verify memory persisted
        state = await agent.aget_state(cfg)
        print("messages in state:", len(state.values["messages"]))
```

Need AIMessageChunk for _stream. Also _generate maybe needed; agent uses streaming since astream triggers stream. Provide both.

Use temp dir path e.g. $env:TEMP. Run test with our venv.

Also test our get_agent lazy function? It builds ChatOpenAI with real key needed; skip.

Let me create and run.

Async checkpointer + streaming works; memory state has 2 messages (user + AI).

Now compile app files and remove temp test. Also verify app.main imports (with dummy key) and maybe simulate a full chat with fake model by monkeypatching app.models.get_chat_model before importing? Our main.get_agent calls build_agent → get_chat_model from app.models. If we monkeypatch app.models.get_chat_model to return fake, then app.agent imports it directly (`from app.models import get_chat_model`), monkeypatch after import of app.agent won't help. But we could patch `app.agent.get_chat_model = lambda: FakeChat()` before calling get_agent, since build_agent looks up module global at call time. Then call main.get_agent() and run its event_stream? `chat` endpoint requires HTTP. But we can directly test `get_agent()` and astream.

Let's do a temp integration test using monkeypatch:

```python
import app.agent
from test_fake_model import FakeStreamChat  # define inline
app.agent.get_chat_model = lambda: FakeStreamChat()
import app.main as m
asyncio.run(m.get_agent()) ...
```

But main.get_agent uses module-level AsyncExitStack, fine. Also DB path real data/sessions.sqlite — would create data dir; we can remove after.

Tool binding: build_agent includes search_contract tool; create_agent calls model.bind_tools → FakeStreamChat.bind_tools returns self, so no network. But agent may choose to call the tool only if model emits tool calls — fake doesn't, so just text. Great: this validates the exact get_agent wiring without network.

Then run astream with thread_id and verify tokens, then check state persists.

Let me add this as an integration test in temp file, run, then clean data/sessions.sqlite (created). Note it will create data dir; delete file after.

Actually is this necessary? The key risk (async checkpointer integration) is already validated. But validating `main.get_agent()` wiring is cheap. Do it.

Temp script:

```python
import asyncio, sys, os
sys.path.insert(0, r"E:\workspace\...\labor-contract")
os.environ["DASHSCOPE_API_KEY"]="sk-test"
import app.agent as agent_mod
from fake class...
agent_mod.get_chat_model = lambda: FakeStreamChat()
import app.main as main_mod

async def run():
    agent = await main_mod.get_agent()
    cfg={"configurable":{"thread_id":"integration-test"}}
    out=[]
    async for chunk, meta in agent.astream({"messages":[{"role":"user","content":"hi"}]}, config=cfg, stream_mode="messages"):
        if chunk.text: out.append(chunk.text)
    print("tokens:", out)
    st = await agent.aget_state(cfg)
    print("msgs:", len(st.values["messages"]))

asyncio.run(run())
```

Define fake class inside. Run from project cwd so `import app` works without sys.path insert.

Then delete data/sessions.sqlite after test (it's gitignored and regenerated; but keeps workspace clean).

Let me write and run.

Script in temp dir, cwd is project? Shell default cwd is project; but Python adds script's dir to sys.path, not cwd, so app not found. Add sys.path insert of project dir. Update temp file.

Integration works: tokens stream and memory persisted (2 messages). Clean up temp test files and generated data/sessions.sqlite* files.

Delete:
- C:\Users\Administrator\AppData\Local\Temp\lc_async_test.py
- C:\Users\Administrator\AppData\Local\Temp\lc_main_integration_test.py
- data/sessions.sqlite, -wal, -shm, -journal if exist.

Check data dir contents first, then delete files. Also compile check.

Then reply: cause + fix summary + restart instruction (resetting lru? now checkpointer async). Also explain session memory unchanged; need restart.

Interesting: data/chroma exists — the user has run ingest. Good. data/sessions.sqlite 20KB from the test (and possibly user's runs). Don't delete sessions.sqlite — the user's conversation history might be there (from previous runs). Our integration test wrote thread "integration-test" into it. Deleting would drop the user's session history; keeping the test thread is harmless. Better leave it.

Remove temp test scripts.

Now update README? The memory line says SqliteSaver; change to AsyncSqliteSaver for accuracy. README "记忆：`SqliteSaver` checkpointer" → "AsyncSqliteSaver". Also project structure "agent.py create_agent + 工具 + 系统提示词 + SQLite 记忆" fine.

Edit README line.

Then answer: cause (agent.astream 是异步接口，同步 SqliteSaver 不支持), fix (AsyncSqliteSaver + AsyncExitStack 懒加载), verified with fake model streaming + memory (2 messages). Restart server and test.

Also mention aiosqlite already installed.

Keep concise.

原因是 `agent.astream()` 是异步流式接口，而之前用的 `SqliteSaver` 是同步实现，LangGraph 直接拒绝在异步链路里使用它。

已修复：

- [agent.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/agent.py#L18-L24)：去掉同步 checkpointer，改为 `build_agent(checkpointer)`，由调用方注入
- [main.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/main.py#L26-L35)：改用 `AsyncSqliteSaver.from_conn_string(...)`，用 `AsyncExitStack` + `asyncio.Lock` 在首次对话时初始化单例 Agent，保证同一进程内只建一次
- [README.md](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/README.md#L21-L21)：记忆方案说明同步更新为 `AsyncSqliteSaver`

`aiosqlite` 安装依赖时已带上，无需额外装。

离线验证已通过（用模拟流式模型跑真实的 `get_agent()` 链路）：token 正常流式输出，同一 `thread_id` 的状态里保留了 user + AI 两条消息，说明记忆生效。

**重启服务后再试**：

```powershell
.venv\Scripts\python.exe -m app.main
```

浏览器强刷后提问即可；之前的会话记录在 `data/sessions.sqlite` 里，同一 session 会继续保留上下文。

---

**User**

提问后，没有返回问题，服务主动退出了

**Assistant**

User reports: after asking a question, no answer returned, and the service exited on its own.

Need to diagnose. Likely causes:
1. Agent building fails during request → exception caught, but server exits? No, our code catches exceptions. Unless the exception isn't caught? It is.
2. AsyncExitStack with AsyncSqliteSaver in a request → the sync/async loop issue? Server exiting suggests fatal error like an unhandled exception crashing the process, or uvicorn reload? We don't use --reload. Or the exception in StreamingResponse iterator causes uvicorn to close but not exit process.
3. Actually `uvicorn.run(app, ...)` runs the app object directly — fine.
4. Maybe the user still runs the old command `uvicorn app.main:app --port 8081`? Even so, same code.
5. Server exit could be caused by `asyncio.Lock()` created at import time in a different event loop? In Python 3.12, Lock() without running loop binds lazily; fine.
6. Could the process be killed by sandbox? No, user runs locally.
7. Maybe the exception occurs in lifespan? None.
8. A segfault from onnxruntime/chromadb? Hmm. The question triggers search_contract → Chroma → embedding via network. Not exit.

We need evidence: the user says "服务主动退出了" with no output. Need them to run in a terminal and share console output/traceback. But maybe we can reproduce: the user has .env with API key? Let's check if .env exists now (read-only check for existence; do NOT print key). Also check data/chroma exists (yes). We could run the server and make a request ourselves — but sandbox blocks localhost connections, so we can't. However, we can run the agent request in-process (not via HTTP) with the real key and see if it crashes or errors. That would reproduce actual LLM/tool behavior. Risk: network allowed? Earlier network defaultPolicy allow, but requests to dashscope may or may not work in sandbox. Let's check .env existence and try a direct in-process invocation (with real key) — but that would consume tokens; acceptable? It's the user's key, minimal usage. Better ask for console output first? The instruction: avoid brute force. But diagnosing is reasonable.

Wait: an important clue — "没有返回问题" probably means "没有返回答案". Service exits. This could be because the frontend POST triggers uvicorn to shut down due to an unhandled exception in the streaming generator? Uvicorn doesn't exit on request errors.

Maybe the user started the server via `python -m app.main`. In `main.py`, `uvicorn.run(app, host, port)` — fine.

Unless... `asyncio.Lock` created at import in the main thread; when uvicorn.run starts a new event loop after the module import, `_agent_lock` was created without a loop. Python 3.12: asyncio.Lock() no longer accepts loop and doesn't bind until first use. In 3.10+, primitives get loop on first use via get_running_loop. In 3.12 it's fine.

Hmm, what about `AsyncExitStack` at module level — fine.

Could the exit be an unhandled exception during `get_agent()` inside the generator? That is inside try/except → error event. Not exit.

Could the app crash reading `.env`? No.

Maybe the process didn't exit but the terminal window closed? Or uvicorn "service exited" due to Windows console Ctrl+C? Unknown.

Another possibility: Chroma 1.5.9 + Python 3.12 on Windows crashes the process (native crash) when doing similarity_search with our embeddings? Possible but unlikely; caused by onnxruntime default embedding function? We pass embedding_function, so no ONNX. But chromadb 1.5.9 uses sqlite-vec / rust; should be fine.

Most probable: an unhandled exception in the async generator that bypasses our try? E.g., Exception raised after `yield sse(done)`? No.

If the exception is BaseException like `asyncio.CancelledError` or `KeyboardInterrupt`, not caught. CancelledError is BaseException in 3.8+ — but that's client disconnect.

Actually! A very likely cause: StreamingResponse generator raising an exception before first yield... still caught.

Hmm, what if the crash is from pydantic/FastAPI incompatibility (fastapi 0.167 + starlette 1.10 + httpx 0.29)? Request validation would return 422, not exit.

We need console output. Ask the user to run in foreground and paste the last ~30 lines. But maybe better to reproduce in-process with real key if .env exists. Let me check .env presence and whether key configured, without revealing the key. If .env exists, run an in-process test of the full path: agent = await timing... but careful about cost.

Let me first check .env and Chroma contents (doc count) and whether aiosqlite version etc. Then decide.

Also check if there's a log file? No.

Plan:
1. Check .env existence, data/chroma/chroma.sqlite3 existence and collection count (read via sqlite? Chroma 1.5 uses its own sqlite; can query `SELECT count(*) FROM embeddings`).
2. Try a direct in-process run of get_agent + astream with real key. If it works, the issue is HTTP/uvicorn. If it crashes, we see traceback.

Actually a crash "服务主动退出" without traceback hints at a native crash (e.g., onnxruntime or grpc) which can kill the process silently. Chroma imports onnxruntime? chromadb requires onnxruntime only for default embedding function; import may still load it. But we don't use it.

Wait—maybe the user's server was started before my fixes and is still the old process? They said "服务主动退出了" after asking. Old process would error "SqliteSaver does not support async" but not exit.

Alternatively, they run `uvicorn app.main:app --reload`? No.

Could the exit be caused by the command being run inside Trae's shell with a timeout? If they ran in a background shell with a 2-min timeout, it would be killed. Hmm, but they say "服务主动退出".

Let me gather facts: ask? First do quick local checks (harmless).

Check .env and chroma.

.env exists, KB has 62 embeddings. So user ingested with real key, meaning embeddings work.

Now reproduce agent call in-process with real key. But first, check whether the key is valid non-empty without printing: read .env and check length? Avoid printing key. I can run a script that loads config, builds agent, sends a query, prints streamed text and exceptions. This will call DashScope (network allowed? earlier network defaultPolicy allow). If network blocked, we'll see connection error — that itself might be the user's issue? No, user's machine has internet presumably; but embeddings worked (62 chunks), so key and network work.

Run in-process test with real question. Cost: one qwen-max call + embedding. Acceptable for diagnosis? The user is asking for help; a single test call is reasonable. But privacy: the API key is theirs; using it for diagnosis is expected.

Script:
```python
import asyncio
from app.main import get_agent
async def main():
    agent = await get_agent()
    cfg={"configurable":{"thread_id":"diag-test"}}
    try:
        async for chunk, meta in agent.astream({"messages":[{"role":"user","content":"试用期是多长时间？"}]}, config=cfg, stream_mode="messages"):
            if chunk.text: print(chunk.text, end="", flush=True)
    except Exception as e:
        import traceback; traceback.print_exc()
asyncio.run(main())
```

If the process crashes hard (native), we'll see exit code. This is the best test. However, writing diag sessions into user's sessions.sqlite adds data; use separate DB? get_agent uses config.SESSION_DB. Could monkeypatch config.SESSION_DB to temp before importing main. Let's do that in a temp script with sys.path.

Also it might be the frontend/session/HTTP issue rather than agent. If in-process works, the issue is uvicorn/HTTP layer in user's environment.

Let me run the in-process test. Timeout 180s.

Note: sandbox network? Earlier "Network: defaultPolicy allow" with no denied hosts. DashScope should be reachable. If not, error shown.

Create temp script.

Exit code -1073741819 = 0xC0000005 = access violation (segfault). So the process crashes natively. That explains "服务主动退出" with no answer: native crash during the request.

Where? Likely chromadb/native libs (e.g., onnxruntime, grpc, rust sqlite-vec) or tokenizers/onnxruntime? The crash happened quickly? No output at all — not even tokens. Could be at import? No, import succeeded earlier (19.9s) and agent built earlier. But now importing app.main + get_agent + real embedding call... crash with no traceback.

Note earlier in-process tests with fake model worked fine (no Chroma). So the crash likely occurs when the tool calls Chroma similarity_search → embedding via DashScope (network) → or Chroma native code.

Also 0xC0000005 could come from `onnxruntime` loaded by chromadb import? But chroma import alone worked. The search path: Chroma.similarity_search → embed_query (OpenAI embeddings via httpx) → then query collection → sqlite-vec / hnswlib native? chromadb 1.5.9 uses `chroma-hnswlib`? In 1.x, vector index is Rust-based (chromadb-rust?). Crash could be in chroma's native query with 1024-dim vectors.

We need to isolate. Steps:
1. Run embedding only: `get_embeddings().embed_query("试用期")` → check crash.
2. If OK, run Chroma similarity_search with that embedding.
3. If crash, investigate Chroma setup (collection metadata hnsw:space? default l2 fine).

Also, exit code might be from the sandbox? No, -1073741819 is access violation.

Another possible culprit: `truststore` injection by sandbox? No.

Could the crash be from DashScope embeddings via `openai` lib (httpx2?) in this env? httpx 0.29 + openai 3.66. Unlikely to segfault.

Python 3.12 + numpy 2.5.5 + chromadb 1.5.9 — maybe numpy 2.5 incompatibility with chroma's compiled deps causing access violation.

Let's isolate quickly with small scripts printing stage markers. Since crash may occur, use steps separately.

Test A: embeddings only.
Test B: Chroma similarity_search using embeddings — but that includes embedding. Could also query with a random vector via collection.query directly (no network) to isolate native code:

```python
import chromadb
client = chromadb.PersistentClient(path="data/chroma")
col = client.get_collection("labor_contract")
res = col.query(query_embeddings=[[0.0]*1024], n_results=3)
print(res["documents"][0][0][:50])
```
This tests native query without network/embedding.

Test C: langchain Chroma similarity_search with fake embedding function to test langchain-chroma path.

Run Test A and B.

Note the WAL journal recycle event; no harm.

Let me run B first (no network). If crash → chromadb native. If fine → A.

Crash occurs after `chromadb imported` but before printing collection count — i.e., in PersistentClient or get_collection/query. Likely Chroma 1.5.9 native crash on Windows Python 3.12 (maybe due to its Rust/onnxruntime?).

Wait — the prints: "chromadb imported" then crash. So `chromadb.PersistentClient(path='data/chroma')` or `get_collection` crashed. Could be chromadb 1.5.9 bundled native lib incompatible with this CPU? Hmm.

But the user successfully ran `python -m app.ingest` earlier (62 embeddings). That used langchain_chroma Chroma.from_documents → PersistentClient as well. It apparently worked (62 embeddings exist). So Chroma client worked during ingest! Unless the user ran ingest before? data/chroma exists with 62 embeddings, so yes, ingest succeeded with chromadb.

So why crash now? Maybe because ingest ran in a different Python environment? No, only .venv exists.

Hmm — maybe crash is due to a corrupted Chroma DB (the journal/WAL recycling events?) or simultaneous lock? No other process running? Maybe the user's server is still running and holding the DB? SQLite allows concurrent reads. But a crash on open due to WAL journal? Chroma uses SQLite with WAL.

Actually, note recycle_bin events: `data/chroma/chroma.sqlite3-journal` was deleted by sandbox as "routine cleanup"?? That's suspicious: the sandbox redirected deletion of the journal file. Maybe the sandbox's file interception breaks SQLite file operations (WAL/journal), causing native crash? But the ingest succeeded earlier in the same sandbox... maybe not; the user ran ingest themselves (outside), producing chroma DB.

The crash could be from sandbox intercepting file deletion/locking on SQLite. Earlier `TestClient`/socket also blocked. This environment is hostile to native stuff. But the user reports the same crash ("服务主动退出了") on their side! So it's real, not just sandbox.

Hypothesis: chromadb 1.5.9 has a bug on Windows with this setup. Known issue: chromadb 1.x requires Python >=3.9 and uses `chroma-hnswlib`? In chromadb 1.x, they moved to a Rust-based index with sqlite-vec. There are known crashes with sqlite-vec on some platforms? Also `sqlite-vec==0.1.9` present.

Alternative robust fix: avoid chromadb entirely. Use a simple local vector store: numpy + JSON/SQLite. The dataset is 62 chunks; cosine similarity in numpy is trivial and rock-solid. This also removes heavy deps (chromadb, onnxruntime, kubernetes...). Given the crash, switching to a minimal local store is pragmatic and aligns with "simplest approach".

But before rewriting, verify that ingest (Chroma write) also crashes now — maybe the DB file got corrupted. Could rebuild index in a temp dir and query? If Chroma is fundamentally crashing, rebuilding won't help.

Consider: maybe crash happens because of a corrupted chroma.sqlite3 (created by an interrupted process). We could re-run app.ingest to rebuild and retest Chroma query. That takes embedding calls (62 chunks, cheap). But ingest itself calls Chroma.from_documents; if Chroma client crashes, ingest will crash too, confirming.

Let me test with a fresh temp Chroma dir + dummy vectors (no network): `client = chromadb.PersistentClient(path=temp); col = client.create_collection('t'); col.add(ids, embeddings, documents); col.query(...)`. If crash → chromadb broken in this env. If works → user's DB corrupted.

Do it.

Fresh Chroma: `col.add` crashes with access violation. So chromadb 1.5.9 is broken on this Windows/Python 3.12 setup (likely numpy 2.5 or native lib). The user's ingest produced 62 embeddings... wait, how? Unless ingest also crashed at the end but after writing? No—`from_documents` calls add; crash would prevent. Yet the DB has 62 embeddings. Maybe the user ran ingest under a different Python (global 3.14)? Global has chromadb 1.5.9 too, but langchain issues. Hmm, maybe they ran it and it worked, then something changed (numpy 2.5.5 installed by uv resolution). Chroma may be incompatible with numpy 2.5 (binary mismatch) → access violation in add.

Actually `numpy==2.5.5` in this future environment; chromadb requires numpy>=1.22.5. numpy 2.x should be OK, but a newer 2.5 could break compiled extensions.

Options:
A) Pin numpy to 2.3.x / 2.2.x and retry. Could fix.
B) Replace chromadb with a minimal numpy-based vector store (no native deps). Since only 62 chunks, this is simplest, robust, fast, and removes a huge dependency tree. Also avoids this crash class entirely.

Given the user value: working agent. A minimal store is ~60 lines: store embeddings in JSON/npz + metadata in JSONL; cosine similarity with numpy; persistence. Embeddings computed via DashScope. Retrieval accuracy identical. No chromadb, no onnxruntime, no sqlite-vec.

But "本地知识库" recommendation stands; implementation detail changes.

I'd first try pinning numpy to see if Chroma works, because rewriting removes a feature? Minimal store lacks incremental add but fine. Yet the crash may also be due to something else (e.g., chromadb 1.5.9 + Python 3.12). Trying numpy pin costs one install and a probe. If fixed, keep Chroma (less code churn). If not, rewrite.

Let me check what chromadb's Rust/native part needs. chromadb 1.5.x is "chromadb-rust"? Their Python package uses `chromadb_rust_bindings`? Let me list installed packages for chromadb deps: earlier list didn't show chroma-hnswlib or chromadb-rust-bindings. It showed sqlite-vec, onnxruntime, mmh3, pypika, etc. In chromadb 1.5, the vector index is implemented in Rust via `chromadb-rust`? Not in list. Hmm, maybe they use `sqlite-vec` native extension → crash in sqlite-vec add. sqlite-vec 0.1.9 with numpy 2.5? sqlite-vec doesn't use numpy.

Wait, maybe the access violation comes from `sqlite-vec` loading on Windows. Chroma 1.5.9 uses `sqlite-vec` extension. The extension binary may fail. But then collection creation worked; add crashed.

Try pinning chromadb to a stable 1.0.x? Or use 0.6.3 which uses hnswlib (also native, maybe fine). Downgrading chromadb could conflict with langchain-chroma 1.2 requirements (chromadb>=1.0?). langchain-chroma 1.2 requires chromadb>=1.0.0 maybe <2.

Simplest robust: drop Chroma; implement numpy store. The knowledge base is small (62 chunks); fetch performance trivial. It also removes 100+ MB of deps and crash risk. This aligns with "minimum complexity" and reliability.

Implementation plan:
- Rewrite app/rag.py: local store utilities + tool.
  - `data/index/` containing `vectors.npy` + `chunks.json` (or single `index.json` with base64? npz is fine).
  - Ingest: compute embeddings via `get_embeddings().embed_documents(texts)` (batch of 10) and save `np.save` float32 normalized? Store raw; at query time normalize for cosine.
  - Query: embed_query, cosine similarity using numpy dot on normalized vectors, take TOP_K, return formatted blocks.
  - If index missing/empty → return message telling to run ingest (tool) — or raise? The tool returning "知识库未构建" is informative; but user prefers fail directly... it's a user-facing situation; returning a clear message is not silent fallback. Hmm, "功能失败时直接返回而非降级兜底" — returning the error is consistent.
- Rewrite app/ingest.py to use the new store: parse PDF, split, embed, save.
- Remove chromadb and langchain-chroma from requirements; keep numpy explicitly.
- Update README references to Chroma: "本地向量库（Chroma）" → "本地向量索引（numpy 持久化）"; health check `knowledge_base_ready` path changes (data/index/index.json or vectors.npy).
- Delete data/chroma after confirming? Keep? It's 62-embedding stale DB; new ingest will create data/index. Remove data/chroma to avoid confusion. But user data; ask? It's generated. I'll delete it after new index is built? We cannot build (needs key but .env exists! We can run ingest with real key — earlier embedding worked? We didn't test embedding; the crash happened at add before embedding? In search path, crash occurred maybe at query native; embedding may work). We could run the new ingest using the user's key to build the index and verify retrieval end-to-end. That uses their API a bit (62 chunks, 7 requests). Reasonable, and verifies.

But careful: the .env key — our sandbox can reach DashScope? Test embedding call first with a tiny request.

Also verify numpy availability: numpy 2.5.5 installed via chromadb dependency. Add numpy to requirements.

Design details for minimal store:

index format:
- `data/index/chunks.json`: list of {"text":..., "source":..., "page":...}
- `data/index/vectors.npy`: np.float32 matrix shape (N, D), L2-normalized at build time.

Query:
```python
def load_index():
    if not files exist: raise FileNotFoundError? 
```
Tool returns clear message if missing.

Concurrency: load once into memory (lru_cache) — ingest after server start requires restart; acceptable (document). Or reload if mtime changes — skip.

Cosine: query vector normalize; scores = matrix @ q; top_k indices.

Format results with score? Include page citation only.

Ingest writes both files atomically: save to temp then replace? Keep simple: write files directly; document re-run.

Remove shutil usage? still use to clear old index dir.

requirements: remove langchain-chroma, chromadb; add numpy>=1.26. Keep others.

Wait: before rewriting, maybe a quick numpy pin test saves effort. Let me try pinning numpy 2.2.6 (compatible with Python 3.12) and rerun chroma probe. If fixed, no rewrite. Cost: ~1 min install. But even if fixed, chromadb adds fragility; user explicitly wants reliable agent. Still, Chroma is a "real" knowledge base; changing to numpy store is a significant architectural deviation I chose. Hmm, the recommendation said Chroma; switching silently is fine if explained, but try the easy fix first.

Actually — wait. Maybe the crash is caused by the sandbox's file interception on the chroma DB (we saw journal-file recycle events). The user also reports exit though. So on user's machine it crashes too? They said "服务主动退出了" — consistent with segfault. Their ingest produced a DB, so earlier Chroma write worked for them. Odd. Unless ingest crashed too and retried? They got 62 embeddings, so it completed.

Hmm, maybe crash relates to numpy 2.5.5 vs ingest environment: did the user run ingest with global Python 3.14 (which has chromadb 1.5.9 + numpy version maybe 2.x)? Global python had chromadb 1.5.9. But langchain-text-splitters missing globally... they'd fail. So probably .venv.

Let me check global numpy version vs venv. Global: `python -c "import numpy; print(numpy.__version__)"`. If global has numpy 2.2 and venv 2.5.5, and ingest used global... but global lacks langchain-text-splitters, so no. Unless they installed it globally? Hmm.

Just try numpy pin in venv quickly: install numpy==2.2.6, rerun probe. If crashes persist, rewrite.

Actually, let me first identify the crashing module: faulthandler can dump Python stack on segfault: run with `-X faulthandler`. It will print the Python stack at crash — maybe tells us the native call site. Let's do that with the probe.

Confirmed: crash inside `chromadb/api/rust.py` `_add` — Chroma's Rust bindings crash on this Windows setup (likely incompatible native lib). This is a chromadb 1.5.9 issue. Options: downgrade chromadb to a version using HNSW (0.6.x) — but langchain-chroma 1.2 requires chromadb>=1.0. Could pin langchain-chroma older, e.g., 0.2.x with chromadb 0.6.3. More dependency churn, still native.

Given reliability, switch to numpy-based local index. It's ~40 lines, no native code, fully controllable, and matches the small corpus. Do it.

Plan:
1. Rewrite app/ingest.py:
   - parse PDFs (keep)
   - split (keep)
   - embed in batches (OpenAIEmbeddings.embed_documents handles batching via chunk_size=10)
   - normalize vectors; save data/index/chunks.json + vectors.npy
2. Rewrite app/rag.py: load index (lru_cache), cosine top-k, tool.
3. requirements: remove langchain-chroma, chromadb; add numpy.
4. health: knowledge_base_ready → (config.INDEX_DIR / "vectors.npy").exists()
5. config: CHROMA_DIR → INDEX_DIR = DATA_DIR / "index"; keep old names? Replace.
6. README: update 知识库 description and structure.
7. Delete data/chroma (stale, crashing DB). Keep until new built? New path separate; old dir useless (crashes). Remove.
8. Run ingest with real key to build index; verify retrieval and full agent Q&A in-process (avoid server).
9. Uninstall chromadb etc.? Not necessary, but requirements no longer include; leaving installed is harmless. Could `uv pip uninstall chromadb langchain-chroma` to reduce crash surface? They won't be imported anymore. Leave.

Also remove unused import shutil? Ingest may clear index dir — use it.

Implementation details:

config.py:
```python
INDEX_DIR = DATA_DIR / "index"
CHUNKS_FILE = INDEX_DIR / "chunks.json"
VECTORS_FILE = INDEX_DIR / "vectors.npy"
```
Remove CHROMA_DIR, COLLECTION. Keep TOP_K.

ingest.py:
```python
import json
import numpy as np
from langchain_core.documents import Document
...
def build_index():
    docs = load_pdf_documents()
    chunks = split_documents(docs)
    texts = [c.page_content for c in chunks]
    embeddings = get_embeddings()
    vectors = np.array(embeddings.embed_documents(texts), dtype=np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-10
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    np.save(VECTORS_FILE, vectors)
    payload = [{"text": c.page_content, "source": c.metadata["source"], "page": c.metadata["page"]} for c in chunks]
    CHUNKS_FILE.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print(...)
```
Normalization: guard zero norms.

embed_documents chunk_size=10 handled by OpenAIEmbeddings (default chunk_size param = 10 set). Good.

rag.py:
```python
import json
from functools import lru_cache
import numpy as np
from langchain_core.tools import tool
from app import config
from app.models import get_embeddings

@lru_cache
def load_index():
    if not (VECTORS_FILE.exists() and CHUNKS_FILE.exists()):
        return None
    vectors = np.load(VECTORS_FILE)
    chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    return vectors, chunks

@tool
def search_contract(query: str) -> str:
    """..."""
    index = load_index()
    if index is None:
        return "知识库尚未构建，请先运行 .venv\\Scripts\\python.exe -m app.ingest"
    vectors, chunks = index
    q = np.array(get_embeddings().embed_query(query), dtype=np.float32)
    q /= np.linalg.norm(q) + 1e-10
    scores = vectors @ q
    top = np.argsort(scores)[::-1][: config.TOP_K]
    blocks = [f"《{chunks[i]['source']}》第{chunks[i]['page']}页：\n{chunks[i]['text'].strip()}" for i in top]
    return "\n\n---\n\n".join(blocks)
```
Note: lru_cache returns None and caches it if index missing at first call; then even after ingest in a running server, still None. Acceptable? Better not cache failure: use module-level `_index = None` and reload each call if None? Simpler: cache only success:

```python
@lru_cache
def _load_index(): ...
def load_index():
    if not files exist: return None
    return _load_index()
```
Then missing file returns None each time; once built, loads. Good.

Also embedding call is sync network per query; tool invoked in async agent — langchain runs sync tools in a thread pool? create_agent executes tools... In LangGraph, sync tools are run in executor? ToolNode handles sync tools via `run_in_executor`? I believe langgraph's ToolNode runs sync functions in a thread pool. Earlier the sync SqliteSaver error came at graph compile/checkpoint, not tool. To be safe, tool is sync; if it blocks the loop briefly, acceptable.

Health: update.

README updates: 
- "已按本地向量库实现（Chroma + 百炼 text-embedding-v3）" → "本地向量索引（numpy 持久化 + 百炼 text-embedding-v3）"
- "全部本地落盘（data/chroma）" → data/index
- structure lines: ingest.py "PDF → 分块 → 计算向量写入 data/index"; rag.py retrieval.
- Maybe add note about why not Chroma? The README's comparison didn't mention Chroma explicitly except knowledge base section. Update.

Also requirements remove chromadb/langchain-chroma, add numpy>=1.26.

Do we need to reinstall requirements? Uninstall not needed. But requirements should reflect actual env. Fine.

Delete data/chroma to avoid the stale crashing DB? It's user-generated; deleting is reasonable cleanup since it's replaced. I'll delete after new index built successfully. Actually keep? 5MB maybe. Remove to avoid confusion; mention.

Then run ingest + retrieval test with real key. The .env exists. Network from sandbox to DashScope: need to test. If blocked, we can't build; but user can. Earlier crash happened before network? In search path the crash was in native query probably after embedding. For ingest new code, embedding calls needed.

Let me implement first.

Also update README run instructions unchanged.

One more: `check_embedding_ctx_length=False` with embed_query works (sends raw string). Yes.

Also `OpenAIEmbeddings` `chunk_size=10` param: confirmed? It's a pydantic field default 1000; passing works.

Write files.

Now update main.py health path, requirements, README. Then test embedding connectivity and build index.

main.py: `"knowledge_base_ready": (config.CHROMA_DIR / "chroma.sqlite3").exists()` → `config.VECTORS_FILE.exists()`.

requirements: remove langchain-chroma, chromadb; add numpy.

README: knowledge base section and structure.

Now test: build index with real key. First test embedding connectivity quickly with one short text, to avoid partial run.

Run `python -c "from app.models import get_embeddings; v=get_embeddings().embed_query('试用期'); print(len(v))"`. This imports models only (config loads .env). Network needed. Timeout 120s.

Note sandbox network allowed. Let's try.

Embedding works (network allowed). Now run ingest to build the numpy index (62 chunks, 7 batches). Then test retrieval tool and full agent Q&A.

Run ingest.

Index built. Now test full agent in-process with real key and a real question — this will call qwen-max and the tool. Use a temp session DB to avoid polluting user sessions? Fine to use temp.

Update temp diag script (lc_diag.py still exists? We didn't delete it). It used config.SESSION_DB override before importing main — but config.SESSION_DB override then main.get_agent uses it. Index path stays real. Let's rerun lc_diag.py. It exists in temp.

Wait, previously the crash happened when agent was invoked (tool → Chroma). Now should work. Run with 240s timeout.

It works! The model answered with citations (试用期 6 个月, page 3). Note "历史消息数: 8" because temp diag DB persisted from the earlier crashed run? The diag script's DB path was temp/lc_diag_sessions.sqlite and thread "diag-test"; earlier crash happened before writing, but maybe it wrote tool state? Actually 8 messages suggests multiple turns from repeated runs (we ran diag once before crash; also earlier integration used different DB). Hmm, earlier crash produced no state. 8 messages = maybe 2 runs × 4 messages (user, AI tool call, tool result, AI answer). That means the earlier crashed run did checkpoint before crashing in Chroma add, writing 4 messages. So memory works.

Important: answer included raw retrieval content streamed? Looking at output: the beginning shows raw contract text then "劳动合同+项目确认书**结论..." — hmm, the stream included tool output? No: the output starts with "propose for renewing..." which looks like contract text — this could be from the model's answer quoting? Wait, the diag prints `chunk.text` for all AIMessageChunk. Tool messages are ToolMessage, not AIMessageChunk, so not printed. The raw text at start is likely the model's answer? It says "propose for renewing the Contract..." — seems like the model echoed retrieved chunk text as part of its answer? But then "劳动合同+项目确认书**结论：试用期为 6 个月**".

Hmm, the printed portion we see is truncated to last 25 lines (Select-Object -Last 25), so the beginning of the answer (maybe the model's preamble) is cut. The raw English paragraphs are likely part of the model's reply? That would be bad UX. But note "《...》第17页：" format is exactly our tool's format — the model seems to have echoed the tool result into its answer. Why? Possibly because the model output included the tool result? Hmm.

Wait, could our stream filter be printing tool messages? We check isinstance(chunk, AIMessageChunk); ToolMessage isn't. But LangGraph stream_mode="messages" can emit chunks for tool messages? ToolMessage content may be split into chunks and emitted? LangGraph messages mode emits "LLM tokens" and also messages from tool nodes (full ToolMessage) — ToolMessage is not AIMessageChunk (it's ToolMessage). Unless langgraph emits AIMessageChunk wrappers for tool outputs? The printed "《...》第17页：" block is suspicious.

Actually, in LangGraph stream_mode="messages", tool node outputs are streamed as `ToolMessageChunk`? ToolMessageChunk is a subclass of ToolMessage, not AIMessageChunk. So not printed by our filter.

Maybe the model (qwen-max) literally echoed the retrieved text as part of its reasoning before concluding. qwen doesn't expose reasoning for qwen-max; but it might repeat content. The final part is a proper answer. It's plausible the model's answer started with quoted contract text (18 pages, chunk includes English), which is acceptable but verbose.

Let me inspect the full output more carefully by re-running? That costs another call and the session has 8 messages with prior context. Instead, query with a different session and capture full output to a file for inspection. But is it necessary? The key issue (crash) is fixed, and answers come. Verbosity is a prompt-tuning matter.

However, there is a concern: maybe our SSE will stream tool outputs to the UI (because tool messages might be AIMessageChunk in some path). In the example, the raw text appeared before the conclusion. Let me check message types printed for the tool node in a controlled offline test: earlier fake test with no tools. Let's run a real request and print types + metadata node names, capturing first 20 lines. That would tell if tool chunk leaks.

Do one more real call with a fresh thread, printing `type(chunk).__name__` and `meta.get('langgraph_node')` alongside text fragments. Cost: 1-2 model calls. Worth verifying since UI quality matters.

Actually simpler: the tool result text starts with "《labor contract...》第17页：" — if that appeared, it's likely ToolMessage content being emitted as AIMessageChunk? Hmm. But our prompt tells model to cite with 「《文件名》第N页」; the model does cite that way. The raw output could be the model quoting retrieved text (as instructed "只引用关键句" — it quoted too much). The block quotes multiple paragraphs including English, then "劳动合同+项目确认书**结论..." — "劳动合同+项目确认书" looks like the document title concatenated, maybe model summarizing structure.

I think it's model echoing. But let me verify by printing metadata node and message types with a small real run to a fresh temp DB. Use a direct tool call test instead (no LLM): call search_contract.invoke(...) and print beginning; compare. If tool output equals the leaked text, then the leak is possible in UI streaming. But our filter excludes ToolMessage anyway; the leak in printed output would then imply ToolMessage is somehow AIMessageChunk — test by checking types.

Let me do a real run printing types + node names, capture to temp log, inspect. Use a fresh thread on the temp DB, question "工作地点在哪里？".

Script update: print metadata node and type per chunk to a file? Just print inline with markers, limit output. I'll create a new temp script.

Actually, cost/time is okay. Run.

No tool message leakage: all chunks are AIMessageChunk from model node. Empty chunks at the end are fine. So the earlier raw text was the model quoting retrieved content (verbose), not a bug in streaming.

Now clean up: delete temp diag scripts, remove old data/chroma (crashing DB), and maybe delete data/sessions.sqlite? Keep — user's conversations.

Wait: data/chroma removal — the user's previous server session DB (sessions.sqlite) is separate. Removing chroma is fine since replaced. But the user might still run old command? App now uses index.

Also, should we uninstall chromadb/langchain-chroma from venv? Not necessary; but leaving them means requirements mismatch. No functional impact. Keep (avoid churn) or uninstall to free disk? Leave.

Also health endpoint path updated.

Potential issue: `main.get_agent` module-level `asyncio.Lock()` and AsyncExitStack. Fine.

Another potential issue: when the tool runs sync (embedding HTTP) inside async agent, it may block the event loop — fine for single user.

Now cleanup temp files and delete data/chroma directory. DeleteFile only files; use Remove-Item for directory (shell). Prefer dedicated tool? DeleteFile handles files only; directory removal via shell is acceptable.

Let me remove data/chroma and temp scripts.

Then tell user: root cause was chromadb 1.5.9 native crash (access violation) in its Rust binding on Windows; replaced with numpy local vector index; verified real question answered with citations; need restart server (and no need to re-run ingest — already built? I built index in workspace with their key; yes data/index exists). Tell them to restart and hard refresh.

Also note KB ready check path changed; health now true.

Also mention: if they later add PDFs, re-run ingest.

Also mention the model answer includes citations and memory works.

Clean up.

Cleanup done. data/index has chunks.json + vectors.npy. data/sessions.sqlite exists (user sessions; contains a test thread maybe; fine).

One more check: compile all app files. Also confirm `app.main` imports and health shows knowledge_base_ready true — can't HTTP, but can call health() directly.

Run:
```python
from app.main import health
print(health())
```
This imports main (20s). Also py_compile rag/ingest.

Then final answer.

Note: requirements no longer include chromadb; but installed packages remain. Fine.

Also README still says "依赖安装… -r requirements.txt" fine.

Let me run the final check.

原因找到了：**不是代码抛异常，而是 Chroma 的原生库把进程直接打崩了**。

我用 `faulthandler` 复现，崩溃点：

```
Windows fatal exception: access violation
chromadb/api/rust.py, line 484, in _add
```

退出码 `-1073741819`（0xC0000005 内存访问违规），所以既没有答案，也没有错误事件，服务直接退出。这是 chromadb 1.5.9 在当前 Windows + Python 3.12 环境下的原生绑定问题，跟你的提问内容无关。

## 已做的修复

既然合同只有 62 个文本块，直接换成本地 numpy 向量索引，去掉 Chroma 这层原生依赖：

- [ingest.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/ingest.py)：PDF 分块 → 百炼 embedding → 归一化后存 `data/index/vectors.npy` + `chunks.json`
- [rag.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/rag.py)：余弦相似度取 Top-K，返回带页码的合同原文
- [main.py](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/app/main.py#L59-L59)：健康检查改为判断新索引文件
- [requirements.txt](file:///e:/workspace/workspace-ai/agent-demo/labor-contract/requirements.txt)：移除 `chromadb` / `langchain-chroma`，显式加入 `numpy`
- 清理了会崩溃的旧 `data/chroma`

## 已验证

用你的 `.env`（模型 `qwen4-max`）重新构建了索引，并真实跑通一轮问答：

- 问「试用期是多长时间」，回答「试用期为 6 个月，2021-08-23 至 2022-02-22」，并标注《…曹斌.pdf》第3页
- 同一 session 消息正常累积，记忆生效
- `/api/health` 返回 `knowledge_base_ready: true`

**重启服务后强刷浏览器即可**，不需要重新灌库（`data/index` 已生成）。以后往 docs 里加新 PDF，再执行一次 `python -m app.ingest` 即可。

---


import asyncio
import json
import logging
from contextlib import AsyncExitStack
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from langchain_core.messages import AIMessageChunk
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from pydantic import BaseModel, Field

from app import config
from app.agent import build_agent

WEB_DIR = Path(__file__).resolve().parent.parent / "web"

app = FastAPI(title="劳动合同智能问答 Agent")
logger = logging.getLogger("uvicorn.error")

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


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


def sse(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "model": config.MODEL,
        "embedding_model": config.EMBEDDING_MODEL,
        "api_key_configured": bool(config.DASHSCOPE_API_KEY),
        "knowledge_base_ready": config.VECTORS_FILE.exists(),
    }


@app.post("/api/chat")
async def chat(request: ChatRequest) -> StreamingResponse:
    async def event_stream():
        try:
            agent = await get_agent()
            run_config = {"configurable": {"thread_id": request.session_id}}
            async for chunk, _metadata in agent.astream(
                {"messages": [{"role": "user", "content": request.message}]},
                config=run_config,
                stream_mode="messages",
            ):
                if isinstance(chunk, AIMessageChunk):
                    text = chunk.text
                    if text:
                        yield sse({"type": "token", "text": text})
            yield sse({"type": "done"})
        except Exception as exc:
            logger.exception("对话请求失败")
            yield sse({"type": "error", "message": str(exc)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8081)


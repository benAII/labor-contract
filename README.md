# 劳动合同智能问答 Agent

基于阿里云百炼大模型的劳动合同智能问答 Agent：Python 后端 + 单页对话前端，本地 docs 目录下的 PDF 作为知识来源，支持会话内多轮上下文记忆与条款出处引用。

## 选型建议

**推荐：LangChain 1.x + LangGraph（不用 Qwen-Agent / LlamaIndex）**

| 方案 | 结论 | 原因 |
| --- | --- | --- |
| **LangChain `create_agent` + LangGraph checkpointer** | **推荐** | LangChain 1.x 的 `create_agent` 底层就是 LangGraph，函数调用循环、工具调用、流式输出、按 `thread_id` 持久化多轮记忆都是一等公民；后续要加人工审核、多工具分支也好扩展 |
| Qwen-Agent | 不推荐 | 与百炼绑定最紧、上手最快，但记忆/会话管理和编排能力弱，后续换模型或加工具会被框架限制 |
| LlamaIndex | 不推荐 | RAG 能力最强，但 Agent 编排与多轮记忆偏弱，和 LangChain 两套抽象混用会增加复杂度 |
| 纯 LangChain 旧式 AgentExecutor | 不推荐 | LangChain 1.x 已用 `create_agent` 取代，旧链路维护性差 |

**知识库：要建，已按本地向量索引实现（numpy 持久化 + 百炼 `text-embedding-v3`）**

- 合同条款需要可溯源引用，「检索 → 带页码作答」比整篇塞上下文更稳、更省 token，后续加合同也不用改架构。
- 全部本地落盘（`data/index`），不依赖云向量库；只有 embedding 调用百炼。合同量小（几十个分块）时用 numpy 做余弦相似度检索，避免 Chroma 原生库在 Windows 上的崩溃问题。

**记忆：** `AsyncSqliteSaver` checkpointer，`thread_id = session_id`，同一 session 自动带历史上下文；前端把 session_id 存 localStorage，刷新不丢，点「新会话」才重置。

## 项目结构

```text
app/
  config.py      环境变量、路径配置
  models.py      qwen-max 对话模型 + text-embedding-v3 向量模型（OpenAI 兼容模式）
  ingest.py      PDF 按页解析 → 700 字分块 → 计算向量写入 data/index
  rag.py         search_contract 检索工具（向量余弦检索，返回《文件名》第N页）
  agent.py       create_agent + 工具 + 系统提示词 + SQLite 记忆
  main.py        FastAPI：/、/api/health、/api/chat（SSE 流式）
web/
  index.html     单页对话界面（流式渲染、示例问题、新会话）
docs/            知识来源 PDF
data/            运行后生成：index 向量索引、sessions.sqlite 会话记忆
```

## 运行方式

系统全局 Python 3.14 的 langchain 依赖存在版本不匹配，项目已使用 uv 建好 **Python 3.12 的 `.venv`**，后续命令都用它。

```powershell
# 1. 配置百炼 API Key
Copy-Item .env.example .env

# 2. 构建本地知识库（解析 docs 下的 PDF 并写入 Chroma）
.venv\Scripts\python.exe -m app.ingest

# 3. 启动服务（端口 8081）
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8081
# 或：.venv\Scripts\python.exe -m app.main（默认 127.0.0.1:8081）
```

打开 `http://127.0.0.1:8081` 即可对话。

- 回答会带「《文件名》第N页」出处，检索不到会明确说明「合同中未找到相关约定」，不编造。
- API Key 缺失或模型调用失败时直接以错误事件返回，不做降级兜底。
- 依赖安装（如需重建环境）：`uv venv .venv --python 3.12` 后执行 `uv pip install --python .venv\Scripts\python.exe -r requirements.txt`（uv 位于 `C:\Users\Administrator\.local\bin\uv.exe`，未加入 PATH 时用完整路径调用）。

## 配置项

`.env` 中可调整：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `DASHSCOPE_API_KEY` | 无 | 阿里云百炼 API Key，必填 |
| `DASHSCOPE_BASE_URL` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | OpenAI 兼容模式地址 |
| `MODEL` | `qwen-max` | 对话模型 |
| `EMBEDDING_MODEL` | `text-embedding-v3` | 向量模型 |
| `TOP_K` | `4` | 单次检索返回的合同片段数量 |

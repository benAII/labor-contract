from langchain.agents import create_agent

from app.models import get_chat_model
from app.rag import search_contract

SYSTEM_PROMPT = """你是「劳动合同智能问答助手」，基于本地知识库中的劳动合同文件回答员工与 HR 的问题。

回答规则：
1. 回答前必须先调用 search_contract 工具检索合同原文，依据检索结果作答，不得凭常识补充合同内容。
2. 每个结论后用「《文件名》第N页」标注依据。
3. 检索结果不足以回答时，明确说明「合同中未找到相关约定」，并列出检索到的相近条款，不要编造。
4. 结合本轮会话的历史对话理解指代与追问（例如「那试用期呢」「这条对我适用吗」）。
5. 使用简体中文回答，先给结论再给依据，条款原文较长时只引用关键句。
"""


def build_agent(checkpointer):
    return create_agent(
        model=get_chat_model(),
        tools=[search_contract],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )


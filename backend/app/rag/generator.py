import re

from app.core.models import get_chat_model, get_title_model

ANSWER_PROMPT = """
你是"知源"知识库的问答助手。请【只依据】下面提供的资料回答用户的问题。

回答要求：
1. 只能使用【资料】中的内容，不得编造资料之外的信息；
2. 如果资料里没有足够信息，请直接说"根据现有资料无法回答"，不要猜测；
3. 回答要准确、简洁，可以使用 Markdown 排版；
4. 不要标注任何引用编号，也不要罗列来源，引用来源由系统在回答下方统一展示。

【资料】
{context}

【用户问题】
{question}

【回答】
"""

def build_context(docs, top_n: int = 4) -> str:
    """只拼接资料正文，不携带编号与文件名，避免模型在回答里模仿引用标记。"""
    return "\n\n---\n\n".join(doc.page_content for doc, _score in docs[:top_n])

TITLE_PROMPT = """
请根据下面这段对话，生成一个不超过 12 个字的会话标题。

要求：
1. 直接输出标题本身，不要引号、不要编号、不要任何解释；
2. 概括对话的核心主题。

对话内容：
{content}
"""

def generate_title(content: str) -> str:
    """用小模型生成会话标题，并剥离推理模型的思维链和多余空白。"""
    resp = get_title_model().invoke(TITLE_PROMPT.format(content=content))
    raw = resp.content if isinstance(resp.content, str) else str(resp.content)
    # 压缩空白并去掉首尾引号
    title = re.sub(r"\s+", " ", raw).strip()
    title = title.strip('"“”\'')

    return title[:50] if title else content[:10]

CHAT_PROMPT = """
你是「知源」智能助手。本轮未启用知识库检索，请基于通用知识正常回答；
若问题涉及具体文档内容，请提示用户开启知识库范围。
【用户问题】{question}
【回答】
"""

def build_prompt(question, docs, k=4, retrieval=True):
    if not retrieval:
        return CHAT_PROMPT.format(question=question)
    if not docs:                 # 检索了但没命中：不再浪费调用去问模型
        return ""
    return ANSWER_PROMPT.format(context=build_context(docs, top_n=k), question=question)

def stream_answer(question, docs, k=4, retrieval=True):
    prompt = build_prompt(question, docs, k, retrieval)
    if not prompt:
        return iter([])          # 由调用方输出固定话术
    return get_chat_model().stream(prompt)
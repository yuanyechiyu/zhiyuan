import re

from app.core.models import get_chat_model

REWRITE_PROMPT = """
你是检索增强（RAG）系统的查询改写器。用户会以口语、简短或模糊的方式提问，直接拿去向量检索往往命中率低。
请把用户的问题改写成 {n} 个语义相同、但表述角度不同的问法，帮助检索命中更多相关内容。

要求：
1. 数量固定为 {n} 个，不要多也不要少；
2. 每个问法保留原意，可以补充关键词、换个说法或换个角度；
3. 每行只输出一个问法，不要编号、不要引号、不要任何解释。

用户问题：{query}
"""

def rewrite_query(query: str,n: int = 3) -> list[str]:
     prompt = REWRITE_PROMPT.format(query=query,n=n)
     resp = get_chat_model().invoke(prompt)

     variants = []
     for line in resp.content.splitlines():
         line = re.sub(r"^\s*(?:\d+[.、)）]|[-*•]\s*)\s*", "", line).strip()
         if line and line not in variants:
             variants.append(line)
     return variants[:n]
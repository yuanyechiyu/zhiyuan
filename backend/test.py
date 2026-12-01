from app.core.models import get_title_model

TITLE_PROMPT = """
请根据下面这段对话，生成一个不超过 12 个字的会话标题。

要求：
1. 直接输出标题本身，不要引号、不要编号、不要任何解释；
2. 概括对话的核心主题。

对话内容：
{
    user:"你好，我想知道明天的天气",
    ai:"明天天晴，气温10-15摄氏度"
}
"""

res = get_title_model().invoke(TITLE_PROMPT)
print(res)
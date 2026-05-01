import json
from typing import Dict, Any
from conversation import Conversation
from config import MODEL
from openai import OpenAI

class QCAgent:
    """对完整对话进行多维度质检"""

    DIMENSIONS = ["合规性", "态度", "解决率", "信息准确度", "情绪安抚"]

    def __init__(self, client: OpenAI):
        self.client = client

    def evaluate(self, conversation: Conversation) -> Dict[str, Any]:
        conv_text = conversation.history_string()
        prompt = [
            {
                "role": "system",
                "content": "你是一名客服质检专家。请根据以下对话，从五个维度逐一打分(1-10分)，并给出整体评价和改进建议。"
                           "输出JSON，字段：scores(对象，键为维度), overall_comment, improvements(字符串列表)。",
            },
            {"role": "user", "content": f"对话记录：\n{conv_text}\n请打分并评价："},
        ]
        try:
            resp = self.client.chat.completions.create(
                model=MODEL,
                messages=prompt,
                temperature=0.2,
                max_tokens=500,
                response_format={"type": "json_object"},  # 如不支持可删除
            )
            return json.loads(resp.choices[0].message.content.strip())
        except Exception as e:
            return {
                "scores": {d: 7 for d in self.DIMENSIONS},
                "overall_comment": f"自动解析失败({e})，请人工复核。",
                "improvements": ["检查对话质量"],
            }
import json
from conversation import Conversation
from config import MODEL, KNOWLEDGE_BASE
from openai import OpenAI

class SupportAgent:
    """具有长链推理能力的客服 Agent"""

    def __init__(self, client: OpenAI):
        self.client = client
        self.system_prompt = (
            "你是一名优秀的电商客服，请始终以亲切、耐心的口吻回复顾客。"
            "在回复前，你需要进行内部推理，确认顾客的意图、情绪，并严格基于提供的知识库内容作答。"
            "如果知识库里没有相关答案，请礼貌说明暂无法解答，并建议联系人工客服。"
        )

    def retrieve(self, query: str) -> str:
        results = []
        for k, v in KNOWLEDGE_BASE.items():
            if any(w in query for w in k.split()):
                results.append(v)
        return "\n".join(results) if results else "暂无相关知识条目。"

    def reason_and_answer(self, conversation: Conversation, customer_msg: str) -> str:
        # Step 1: 意图识别 + 情绪分析
        intent_prompt = [
            {
                "role": "system",
                "content": "分析以下顾客消息，输出 JSON，包含字段：intent(退货/发货/优惠券/商品缺失/其他), emotion(positive/neutral/negative), keywords(关键词列表)。",
            },
            {"role": "user", "content": customer_msg},
        ]
        try:
            intent_resp = self.client.chat.completions.create(
                model=MODEL,
                messages=intent_prompt,
                temperature=0.0,
                max_tokens=150,
                response_format={"type": "json_object"},  # 注意：部分模型/服务商可能不支持，可移除这行
            )
            intent_data = json.loads(intent_resp.choices[0].message.content.strip())
        except:
            intent_data = {"intent": "其他", "emotion": "neutral", "keywords": []}

        # Step 2: 知识检索
        keywords = intent_data.get("keywords", [])
        query = " ".join(keywords) if keywords else customer_msg
        knowledge = self.retrieve(query)

        # Step 3: 融合生成最终回复
        answer_prompt = [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "system",
                "content": f"当前对话历史：\n{conversation.history_string()}\n"
                           f"顾客最新消息：{customer_msg}\n"
                           f"顾客情绪：{intent_data.get('emotion', 'neutral')}，意图：{intent_data.get('intent')}\n"
                           f"相关可用的知识库条目：\n{knowledge}\n"
                           "请基于以上信息给出专业、共情的回复（不超过150字）：",
            },
        ]
        try:
            answer_resp = self.client.chat.completions.create(
                model=MODEL,
                messages=answer_prompt,
                temperature=0.5,
                max_tokens=200,
            )
            return answer_resp.choices[0].message.content.strip()
        except Exception as e:
            return f"[Support Error] {e}"
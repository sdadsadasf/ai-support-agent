import json
from typing import Dict
from conversation import Conversation
from config import MODEL
from openai import OpenAI

class CustomerAgent:
    """根据画像扮演顾客，生成多样化问询"""
    PERSONAS = {
        "暴躁": "你是一个脾气急躁的顾客，说话直接、高频率使用感叹号，动不动就以投诉、差评威胁。",
        "小白": "你是一个对电商流程不熟悉的顾客，经常问很基础的问题，有时还会理解错误。",
        "专业": "你是一个法律或质检背景的顾客，喜欢引用条款，抠字眼，态度冷静但严谨。",
    }

    def __init__(self, persona: str, client: OpenAI):
        if persona not in self.PERSONAS:
            raise ValueError(f"未知画像: {persona}，可选：{list(self.PERSONAS.keys())}")
        self.persona = persona
        self.system_prompt = self.PERSONAS[persona]
        self.client = client

    def generate_message(self, conversation: Conversation) -> str:
        messages = [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "system",
                "content": "你正在与电商客服对话。你的问题主要围绕退货、发货、优惠券、商品缺失等场景。"
                           "请根据对话历史，生成一句不超过60字的新消息，推动对话进行。"
                           "如果你觉得问题已经解决，可以在消息末尾加上 [结束] 标识。",
            },
            {
                "role": "user",
                "content": f"当前对话历史：\n{conversation.history_string()}\n请生成顾客的新消息：",
            },
        ]
        try:
            resp = self.client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=0.9,
                max_tokens=100,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            return f"[Customer Error] {e}"
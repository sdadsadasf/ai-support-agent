import argparse
import time
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_API_BASE
from conversation import Conversation
from agents import CustomerAgent, SupportAgent, QCAgent

def run_simulation(persona: str = "暴躁", max_turns: int = 6):
    client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_API_BASE)
    customer = CustomerAgent(persona, client)
    support = SupportAgent(client)
    qc = QCAgent(client)
    conv = Conversation()

    # 客服开场
    first_msg = "您好，我是客服小智，请问有什么可以帮您？"
    conv.add("assistant", first_msg)
    print(f"🤖 客服: {first_msg}")

    for turn in range(1, max_turns + 1):
        # 顾客发言
        customer_msg = customer.generate_message(conv)
        if "[结束]" in customer_msg:
            customer_msg = customer_msg.replace("[结束]", "").strip()
            if customer_msg:
                conv.add("user", customer_msg)
                print(f"🧑 顾客: {customer_msg}")
                # 最后回复
                final_reply = support.reason_and_answer(conv, customer_msg)
                conv.add("assistant", final_reply)
                print(f"🤖 客服: {final_reply}")
            break

        conv.add("user", customer_msg)
        print(f"🧑 顾客: {customer_msg}")
        time.sleep(0.5)  # 模拟响应间隔
        reply = support.reason_and_answer(conv, customer_msg)
        conv.add("assistant", reply)
        print(f"🤖 客服: {reply}")

    print("\n========== 对话结束，开始质检 ==========")
    report = qc.evaluate(conv)
    print("📊 质检报告：")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return conv, report

if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description="多 Agent 智能客服与质检系统 MVP")
    parser.add_argument("--persona", type=str, default="暴躁", choices=["暴躁", "小白", "专业"],
                        help="顾客画像")
    parser.add_argument("--max_turns", type=int, default=6, help="最大对话轮数")
    args = parser.parse_args()

    run_simulation(persona=args.persona, max_turns=args.max_turns)
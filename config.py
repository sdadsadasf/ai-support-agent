import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-your-key-here")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
MODEL = "gpt-4o-mini"  # 也可用 gpt-3.5-turbo

# 模拟知识库
KNOWLEDGE_BASE = {
    "退货政策": "本店支持7天无理由退货，但商品需保持原包装且未使用。退货邮费由买家承担。",
    "发货时效": "一般下单后24小时内发货，节假日顺延。加急订单请在订单备注中说明。",
    "优惠券规则": "满200减20优惠券不可与其他满减活动叠加，每人限领一张。",
    "商品缺失处理": "如收到商品有缺失，请拍照并在签收后24小时内联系客服，我们会为您安排补发或退款。",
}
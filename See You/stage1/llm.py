# stage1/llm.py

import os
from dotenv import load_dotenv
from zhipuai import ZhipuAI

load_dotenv()

api_key = os.getenv("ZHIPU_AI_API_KEY")

if not api_key:
    raise ValueError("未检测到 ZHIPU_AI_API_KEY，请检查 .env 文件")

client = ZhipuAI(api_key=api_key)


def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model="glm-4",
        messages=[
            {"role": "user", "content": prompt}
        ],
    )
    return response.choices[0].message.content.strip()
import os
from dotenv import load_dotenv
from zhipuai import ZhipuAI

load_dotenv()

api_key = os.getenv("ZHIPU_AI_API_KEY")

if not api_key:
    print("❌ 未读取到 API Key，请检查 .env 文件")
    exit()

print("✅ 成功读取 API Key")


client = ZhipuAI(api_key=api_key)


try:
    response = client.chat.completions.create(
        model="glm-4",
        messages=[
            {"role": "user", "content": "你好，请简单介绍一下自己"}
        ],
    )

    print("\n✅ API 调用成功！")
    print("模型返回：")
    print(response.choices[0].message.content)

except Exception as e:
    print("\n❌ API 调用失败")
    print("错误信息：", e)
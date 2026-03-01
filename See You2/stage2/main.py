# stage2/main.py

from agent import run_agent

print("=== Stage2 生活助手 Agent 启动 ===")

while True:
    user_input = input("\n请输入指令（exit退出）：")

    if user_input.lower() == "exit":
        break

    result = run_agent(user_input)
    print("Agent：", result)
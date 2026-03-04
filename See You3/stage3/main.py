# stage3/main.py

from agent import run_agent

def main():
    print("="*45)
    print("Stage 3 智能生活助手 - 多工具协作模式已启动")
    print("="*45)
    print("支持多任务拆解（如：查天气、算运费并保存备忘录）")
    print("输入 'exit' 或 '退出' 可结束程序。\n")

    while True:
        try:
            user_input = input("用户 > ").strip()

            if user_input.lower() in ["exit", "退出", "quit"]:
                print("助手 > 再见，祝您生活愉快！")
                break

            if not user_input:
                continue

            # 调用 agent，内部会自动进行任务规划与多次工具调用
            result = run_agent(user_input)
            
            print(f"\n助手 > {result}")
            print("-" * 50)

        except KeyboardInterrupt:
            print("\n程序已强制停止。")
            break

if __name__ == "__main__":
    main()
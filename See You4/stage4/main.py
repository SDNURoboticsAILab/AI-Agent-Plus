# stage4/final_code/main.py

import time
from agent import run_agent, memory # 导入 run_agent 和全局记忆对象

def print_header():
    """打印项目交付版欢迎界面"""
    print("\n" + "="*50)
    print(" 智能生活助手 Agent v1.0 (Final Delivery) 启动")
    print("="*50)
    print("  核心功能：")
    print("   - 实时天气查询 (高德 API)")
    print("   - 快递费用试算 (逻辑计算)")
    print("   - 美元汇率转换 (数据换算)")
    print("   - 本地信息存档 (备忘录)")
    print("\n 交互提示：")
    print("   - 支持复杂任务，如：'查上海天气并算10kg运费并保存'")
    print("   - 输入 'clear' 或 '清空'：重置助手记忆与状态")
    print("   - 输入 'exit' 或 '退出'：结束程序")
    print("="*50 + "\n")

def main():
    print_header()

    while True:
        try:
            # 获取用户输入并去除首尾空格
            user_input = input(" 用户 > ").strip()

            # 1. 处理退出逻辑
            if user_input.lower() in ["exit", "退出", "quit"]:
                print("\n助手 > 感谢您的使用，再见，祝您生活愉快！")
                break

            # 2. 处理空输入
            if not user_input:
                continue

            # 3. 处理清空记忆逻辑 (交付版新增)
            if user_input.lower() in ["clear", "清空", "reset", "重置"]:
                status = memory.clear() # 调用 memory.py 中的 clear 方法
                print(f"\n系统 > {status}\n")
                print("-" * 50)
                continue

            # 4. 调用 Agent 执行任务
            print("⏳ 助手正在思考并规划步骤...", end="\r")
            
            # 记录起始时间以计算耗时（可选，增加演示专业感）
            start_time = time.time()
            
            result = run_agent(user_input)
            
            elapsed_time = time.time() - start_time

            # 5. 输出结果整理
            # 清除“思考中”字样
            print(" " * 30, end="\r") 
            print(f"助手 ({elapsed_time:.1f}s) >\n")
            print(result)
            print("\n" + "-" * 50)

        except KeyboardInterrupt:
            print("\n\n程序已被用户强制停止。")
            break
        except Exception as e:
            print(f"\n程序运行出错: {str(e)}")
            print("请尝试输入 'clear' 重置或检查网络连接。")
            print("-" * 50)

if __name__ == "__main__":
    main()
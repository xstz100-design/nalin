#!/usr/bin/env python
# coding: utf-8
"""
Nalin 交互式对话测试
直接在命令行与Nalin对话
"""
import asyncio
import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'aworld', 'examples', 'nalin_chatbot'))

from aworld.examples.nalin_chatbot.swarm_v2 import NalinChatbotSwarm
from aworld.examples.nalin_chatbot.user_profile_model import UserProfile

async def interactive_chat():
    """交互式对话循环"""
    
    print("\n" + "="*70)
    print("🌸 Nalin 交互式对话测试")
    print("="*70)
    
    # 先询问用户名
    print("\n请输入您的名字（直接回车使用默认名字'朋友'）: ", end='')
    user_name = input().strip() or "朋友"
    
    print("\n提示：")
    print("  - 直接输入消息与Nalin对话")
    print("  - 输入 'quit' 或 'exit' 退出")
    print("  - 输入 'clear' 清除历史")
    print("  - 输入 'stats' 查看对话统计")
    print("="*70 + "\n")
    
    # 创建用户档案
    user_profile = UserProfile(
        user_id="interactive_user",
        name=user_name
    )
    
    # 创建Nalin实例
    print("⏳ 正在初始化Nalin...")
    chatbot = NalinChatbotSwarm(
        user_profile=user_profile,
        debug_mode=False,  # 设为False减少日志输出
        user_id="interactive_user"
    )
    print("✅ Nalin已准备就绪！\n")
    
    conversation_count = 0
    
    while True:
        try:
            # 获取用户输入
            user_input = input("👤 你: ").strip()
            
            if not user_input:
                continue
            
            # 特殊命令处理
            if user_input.lower() in ['quit', 'exit', '退出', 'q']:
                print("\n👋 再见！")
                break
            
            elif user_input.lower() in ['clear', '清除']:
                chatbot.conversation_history = []
                conversation_count = 0
                print("✅ 对话历史已清除\n")
                continue
            
            elif user_input.lower() in ['stats', '统计']:
                print(f"\n📊 对话统计:")
                print(f"   - 对话轮数: {conversation_count}")
                print(f"   - 历史记录: {len(chatbot.conversation_history)} 条")
                if hasattr(chatbot, 'stage_manager') and chatbot.stage_manager:
                    print(f"   - 当前阶段: {chatbot.stage_manager.current_stage.value}")
                print()
                continue
            
            # 发送消息给Nalin
            print("⏳ Nalin正在思考...", end='\r')
            response = await chatbot.run_chat(user_input)
            print(" " * 50, end='\r')  # 清除"思考中"提示
            
            # 显示回复
            print(f"🌸 Nalin: {response}\n")
            
            conversation_count += 1
            
        except KeyboardInterrupt:
            print("\n\n👋 对话已中断，再见！")
            break
        
        except Exception as e:
            print(f"\n❌ 错误: {str(e)}")
            print("请重试或输入 'quit' 退出\n")

def main():
    """主函数"""
    try:
        asyncio.run(interactive_chat())
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

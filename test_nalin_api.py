"""
测试Nalin API的简单脚本
"""

import requests
import json
import time

# API配置
API_URL = "http://localhost:8002"

def test_chat(user_id: str, message: str):
    """发送消息并获取回复"""
    url = f"{API_URL}/chat"
    
    payload = {
        "user_id": user_id,
        "message": message,
        "user_name": "Test User"
    }
    
    try:
        print(f"\n{'='*60}")
        print(f"👤 User ({user_id}): {message}")
        print(f"{'='*60}")
        
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        print(f"💬 Nalin: {result['response']}")
        if result.get('quality_score'):
            print(f"📊 质量分数: {result['quality_score']:.2f}/10")
        print(f"⏰ 时间: {result['timestamp']}")
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 错误: {str(e)}")
        return None

def get_stats():
    """获取系统统计"""
    try:
        response = requests.get(f"{API_URL}/stats")
        response.raise_for_status()
        stats = response.json()
        
        print(f"\n{'='*60}")
        print(f"📊 系统统计")
        print(f"{'='*60}")
        print(f"活跃用户: {stats.get('active_users', 0)}")
        print(f"总档案数: {stats.get('total_profiles', 0)}")
        if 'avg_quality' in stats:
            print(f"平均质量: {stats['avg_quality']:.2f}/10")
        
        return stats
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 错误: {str(e)}")
        return None

def run_demo_conversation():
    """运行演示对话"""
    print("\n" + "="*60)
    print("🎭 Nalin对话演示")
    print("="*60)
    
    # 检查服务器是否运行
    try:
        response = requests.get(API_URL)
        print(f"✅ API服务器状态: {response.json()['status']}")
    except:
        print("❌ API服务器未运行！")
        print(f"请先启动: python aworld\\examples\\nalin_chatbot\\nalin_api_simple.py")
        return
    
    user_id = "demo_user_001"
    
    # 测试对话序列
    messages = [
        "Hi there",
        "Thanks for the exhibition info",
        "What kind of flowers do you work with?",
        "That's interesting! Do you export your products?",
        "How's the weather in Bangkok?"
    ]
    
    for msg in messages:
        test_chat(user_id, msg)
        time.sleep(1)  # 短暂延迟
    
    # 显示统计
    time.sleep(0.5)
    get_stats()
    
    print(f"\n{'='*60}")
    print("✅ 演示完成！")
    print(f"{'='*60}")

if __name__ == "__main__":
    run_demo_conversation()

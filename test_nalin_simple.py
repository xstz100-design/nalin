#!/usr/bin/env python
# coding: utf-8
"""
简单的Nalin API测试
"""
import requests
import json

API_URL = "http://localhost:8002"

def test_single_message():
    """测试单条消息"""
    print("\n" + "="*60)
    print("测试Nalin自动回复")
    print("="*60 + "\n")
    
    # 测试消息
    message = "Hi! How are you?"
    user_id = "test_user_demo"
    
    print(f"👤 用户: {message}\n")
    
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "user_id": user_id,
                "message": message
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"🤖 Nalin: {data['response']}\n")
            
            if data.get('quality_score'):
                print(f"📊 质量分数: {data['quality_score']:.2f}/10.0")
            
            print(f"⏰ 时间: {data['timestamp']}")
            print("\n✅ 测试成功！")
            
        else:
            print(f"❌ 错误: HTTP {response.status_code}")
            print(f"详情: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到API服务器")
        print("请确保服务器正在运行：")
        print("   python -m aworld.examples.nalin_chatbot.nalin_api_simple")
        
    except Exception as e:
        print(f"❌ 错误: {str(e)}")

if __name__ == "__main__":
    test_single_message()

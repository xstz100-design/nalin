#!/usr/bin/env python
# coding: utf-8
"""
快速测试Nalin API
"""
import requests
import json
import time

API_URL = "http://localhost:8002"

def test_chat(user_id: str, message: str):
    """发送聊天消息"""
    print(f"\n{'='*60}")
    print(f"用户: {message}")
    print(f"{'='*60}")
    
    response = requests.post(
        f"{API_URL}/chat",
        json={
            "user_id": user_id,
            "message": message
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nNalin: {data['response']}")
        if data.get('quality_score'):
            print(f"质量分数: {data['quality_score']:.2f}/10")
        print(f"时间: {data['timestamp']}")
    else:
        print(f"错误: {response.status_code}")
        print(response.text)
    
    return response

def main():
    user_id = "test_user_" + str(int(time.time()))
    
    # 测试对话
    messages = [
        "Hi! How are you doing?",
        "That's nice! What do you do for a living?",
        "Sounds interesting! Do you enjoy it?"
    ]
    
    for msg in messages:
        test_chat(user_id, msg)
        print("\n等待2秒...\n")
        time.sleep(2)
    
    # 获取统计
    print(f"\n{'='*60}")
    print("系统统计")
    print(f"{'='*60}")
    stats_response = requests.get(f"{API_URL}/stats")
    if stats_response.status_code == 200:
        stats = stats_response.json()
        print(json.dumps(stats, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()

# coding: utf-8
"""
Nalin API 服务器 - 简化版
直接使用 swarm_v2.py 提供API接口
"""

import asyncio
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# 导入Nalin核心
try:
    from .swarm_v2 import NalinChatbotSwarm
    from .user_profile_model import UserProfile
except ImportError:
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from swarm_v2 import NalinChatbotSwarm
    from user_profile_model import UserProfile

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# FastAPI应用
# ============================================================================

app = FastAPI(title="Nalin Chatbot API", version="4.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局存储（简化版，生产环境应使用数据库）
user_sessions: Dict[str, NalinChatbotSwarm] = {}
user_profiles: Dict[str, UserProfile] = {}

# ============================================================================
# Pydantic模型
# ============================================================================

class MessageRequest(BaseModel):
    user_id: str
    message: str
    user_name: Optional[str] = None

class MessageResponse(BaseModel):
    user_id: str
    message: str
    response: str
    timestamp: str
    quality_score: Optional[float] = None

# ============================================================================
# API端点
# ============================================================================

@app.get("/")
async def root():
    """健康检查"""
    return {
        "service": "Nalin Chatbot API",
        "version": "4.0.0-optimized",
        "status": "running",
        "active_users": len(user_sessions)
    }

@app.post("/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """
    处理用户消息
    
    Args:
        user_id: 用户ID
        message: 用户消息
        user_name: 用户名（可选）
    
    Returns:
        MessageResponse: 包含Nalin的回复
    """
    try:
        user_id = request.user_id
        message = request.message
        
        # 获取或创建用户session
        if user_id not in user_sessions:
            logger.info(f"创建新用户session: {user_id}")
            
            # 创建用户profile
            profile = UserProfile(
                user_id=user_id,
                name=request.user_name or "Unknown"
            )
            user_profiles[user_id] = profile
            
            # 创建chatbot实例
            chatbot = NalinChatbotSwarm(
                user_profile=profile,
                debug_mode=True,
                user_id=user_id
            )
            user_sessions[user_id] = chatbot
        else:
            chatbot = user_sessions[user_id]
            # ✅ 更新用户名（如果提供了新的名字）
            if request.user_name and request.user_name != user_profiles[user_id].name:
                logger.info(f"更新用户名: {user_profiles[user_id].name} -> {request.user_name}")
                user_profiles[user_id].name = request.user_name
                chatbot.user_profile.name = request.user_name
        
        # 生成回复
        logger.info(f"用户 {user_id}: {message}")
        response = await chatbot.run_chat(message)
        logger.info(f"Nalin: {response}")
        
        # 获取质量分数（如果有）
        quality_score = getattr(chatbot, 'last_quality_score', None)
        
        return MessageResponse(
            user_id=user_id,
            message=message,
            response=response,
            timestamp=datetime.now().isoformat(),
            quality_score=quality_score
        )
        
    except Exception as e:
        logger.error(f"处理消息错误: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/profile/{user_id}")
async def get_profile(user_id: str):
    """获取用户档案"""
    if user_id not in user_profiles:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    profile = user_profiles[user_id]
    return profile.model_dump()

@app.delete("/session/{user_id}")
async def delete_session(user_id: str):
    """删除用户session"""
    if user_id in user_sessions:
        del user_sessions[user_id]
        logger.info(f"删除session: {user_id}")
    
    if user_id in user_profiles:
        del user_profiles[user_id]
    
    return {"message": f"Session {user_id} deleted"}

@app.get("/stats")
async def get_stats():
    """获取系统统计"""
    stats = {
        "active_users": len(user_sessions),
        "total_profiles": len(user_profiles),
        "users": list(user_sessions.keys())
    }
    
    # 添加质量统计
    if user_sessions:
        quality_scores = []
        for chatbot in user_sessions.values():
            score = getattr(chatbot, 'last_quality_score', None)
            if score:
                quality_scores.append(score)
        
        if quality_scores:
            stats["avg_quality"] = sum(quality_scores) / len(quality_scores)
            stats["quality_count"] = len(quality_scores)
    
    return stats

# ============================================================================
# 启动服务器
# ============================================================================

if __name__ == "__main__":
    import sys
    import os
    
    # 确保在正确的目录
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    port = int(os.getenv("NALIN_PORT", 8002))
    
    logger.info(f"🚀 启动Nalin API服务器在端口 {port}...")
    logger.info(f"📝 API文档: http://localhost:{port}/docs")
    logger.info(f"💬 聊天端点: POST http://localhost:{port}/chat")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )

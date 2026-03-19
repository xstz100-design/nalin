"""
Nalin FastAPI 服务器 - 完整的集成版本
集成了所有组件:
1. 消息队列支持
2. 持久化层 (Redis + PostgreSQL)
3. 档案验证
4. 历史优化
5. 多实例部署支持

启动:
  python nalin_api_server_integrated.py
  
环境变量:
  REDIS_URL=redis://localhost:6379
  DATABASE_URL=postgresql://postgres:password@localhost:5432/nalin_db
  NALIN_PORT=8002
  INSTANCE_ID=instance_1
"""

import os
import json
import logging
import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# 导入我们的自定义模块
from system_integration_manager import SystemIntegrationManager

# ============================================================================
# 配置日志
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# 全局状态
# ============================================================================

system_manager: Optional[SystemIntegrationManager] = None
app_config = {
    "instance_id": os.getenv("INSTANCE_ID", "instance_1"),
    "port": int(os.getenv("NALIN_PORT", 8002)),
    "redis_url": os.getenv("REDIS_URL", "redis://localhost:6379"),
    "database_url": os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/nalin_db")
}

# ============================================================================
# FastAPI 应用初始化
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动: 初始化系统管理器
    关闭: 清理连接
    """
    
    logger.info(f"🚀 启动 Nalin API 实例 {app_config['instance_id']}...")
    
    # 启动事件
    global system_manager
    system_manager = SystemIntegrationManager()
    
    try:
        # 解析数据库配置
        db_config = _parse_database_url(app_config["database_url"])
        await system_manager.initialize(
            redis_url=app_config["redis_url"],
            db_config=db_config
        )
        logger.info(f"✅ 系统管理器已初始化")
    except Exception as e:
        logger.error(f"❌ 初始化失败: {e}")
        raise
    
    yield
    
    # 关闭事件
    logger.info("🛑 关闭 Nalin API 实例...")
    await system_manager.close()
    logger.info("✅ 实例已关闭")


def _parse_database_url(url: str) -> Dict[str, str]:
    """解析 PostgreSQL 连接 URL"""
    # postgresql://user:password@host:port/dbname
    from urllib.parse import urlparse
    
    parsed = urlparse(url)
    return {
        "db_host": parsed.hostname or "localhost",
        "db_port": parsed.port or 5432,
        "db_name": parsed.path.lstrip("/"),
        "db_user": parsed.username or "postgres",
        "db_password": parsed.password or "password"
    }


app = FastAPI(
    title="Nalin AI 对话系统",
    description="多代理 AI 系统，支持消息队列、数据持久化、档案管理",
    version="2.0.0",
    lifespan=lifespan
)

# ============================================================================
# CORS 配置
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# 数据模型
# ============================================================================

from pydantic import BaseModel

class ChatRequest(BaseModel):
    """聊天请求"""
    user_id: str
    message: str
    session_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """聊天响应"""
    success: bool
    response: Optional[str] = None
    session_id: Optional[str] = None
    profile: Optional[Dict] = None
    error: Optional[str] = None


class HealthCheckResponse(BaseModel):
    """健康检查响应"""
    status: str
    instance_id: str
    uptime: float
    timestamp: str


class DataExportRequest(BaseModel):
    """数据导出请求"""
    user_id: str


# ============================================================================
# API 端点 - 核心功能
# ============================================================================

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    健康检查端点 (Nginx 用来监测实例)
    用于负载均衡器定期检测实例状态
    """
    return HealthCheckResponse(
        status="healthy",
        instance_id=app_config["instance_id"],
        uptime=0.0,  # 实际应用中应计算启动时间
        timestamp=datetime.now().isoformat()
    )


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, background_tasks: BackgroundTasks):
    """
    主聊天端点 - 完整的集成流程
    
    流程:
    1. 接收来自 Clawbot 或其他客户端的消息
    2. 调用系统管理器处理
    3. 返回响应
    4. 后台保存消息 (不阻塞响应)
    
    示例请求:
    {
      "user_id": "1234567890",
      "message": "你好",
      "session_id": "session_xxx",
      "metadata": {"source": "whatsapp"}
    }
    """
    
    logger.info(f"📨 [/chat] 收到请求: user_id={request.user_id}")
    
    try:
        if not system_manager:
            raise RuntimeError("系统管理器未初始化")
        
        # 调用系统管理器处理消息
        result = await system_manager.handle_message_from_clawbot(
            user_id=request.user_id,
            message_text=request.message,
            chat_id=request.user_id,  # 使用 user_id 作为 chat_id
            metadata=request.metadata
        )
        
        if result["success"]:
            logger.info(f"✅ [/chat] 请求成功")
            return ChatResponse(
                success=True,
                response=result.get("response"),
                session_id=result.get("session_id"),
                profile=result.get("profile")
            )
        else:
            logger.error(f"❌ [/chat] 处理失败: {result.get('error')}")
            return ChatResponse(
                success=False,
                error=result.get("error", "Unknown error")
            )
    
    except Exception as e:
        logger.error(f"❌ [/chat] 异常: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/session/recover")
async def recover_session(user_id: str):
    """
    恢复用户会话
    用于容器重启或负载均衡转移时
    
    示例:
    POST /session/recover?user_id=1234567890
    """
    
    logger.info(f"🔄 [/session/recover] 恢复会话: {user_id}")
    
    try:
        if not system_manager:
            raise RuntimeError("系统管理器未初始化")
        
        session = await system_manager.recover_session(user_id)
        
        if session:
            logger.info(f"✅ [/session/recover] 会话已恢复")
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "session": json.loads(json.dumps(session, default=str))
                }
            )
        else:
            logger.warning(f"⚠️ [/session/recover] 会话不存在")
            return JSONResponse(
                status_code=404,
                content={"success": False, "error": "Session not found"}
            )
    
    except Exception as e:
        logger.error(f"❌ [/session/recover] 异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/data/export")
async def export_user_data(request: DataExportRequest, background_tasks: BackgroundTasks):
    """
    导出用户数据 (后台任务)
    包括: 会话、档案、对话历史
    
    返回: 导出状态
    """
    
    logger.info(f"📥 [/data/export] 导出用户数据: {request.user_id}")
    
    try:
        if not system_manager:
            raise RuntimeError("系统管理器未初始化")
        
        output_file = f"exports/{request.user_id}_{datetime.now().timestamp()}.json"
        
        # 作为后台任务处理
        background_tasks.add_task(
            system_manager.export_user_data,
            request.user_id,
            output_file
        )
        
        logger.info(f"✅ [/data/export] 导出任务已提交")
        return JSONResponse(
            status_code=202,
            content={
                "success": True,
                "message": "Export task submitted",
                "output_file": output_file
            }
        )
    
    except Exception as e:
        logger.error(f"❌ [/data/export] 异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/maintenance/cleanup")
async def cleanup_expired_data(background_tasks: BackgroundTasks):
    """
    清理过期数据 (后台任务)
    定期运行此端点以清理过期会话
    
    推荐: 每小时运行一次 (使用 cron 任务或外部调度器)
    """
    
    logger.info("🧹 [/maintenance/cleanup] 开始清理过期数据...")
    
    try:
        if not system_manager:
            raise RuntimeError("系统管理器未初始化")
        
        # 作为后台任务处理
        background_tasks.add_task(system_manager.cleanup_expired_data)
        
        logger.info("✅ [/maintenance/cleanup] 清理任务已提交")
        return JSONResponse(
            status_code=202,
            content={
                "success": True,
                "message": "Cleanup task submitted"
            }
        )
    
    except Exception as e:
        logger.error(f"❌ [/maintenance/cleanup] 异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# 监控和统计端点
# ============================================================================

@app.get("/stats")
async def get_statistics():
    """获取当前实例的统计信息"""
    
    return JSONResponse(
        status_code=200,
        content={
            "instance_id": app_config["instance_id"],
            "port": app_config["port"],
            "uptime": 0.0,
            "requests_processed": 0,  # 实际应用中应计数
            "timestamp": datetime.now().isoformat()
        }
    )


# ============================================================================
# 根端点
# ============================================================================

@app.get("/")
async def root():
    """API 信息"""
    return JSONResponse(
        status_code=200,
        content={
            "name": "Nalin AI 对话系统",
            "version": "2.0.0",
            "instance": app_config["instance_id"],
            "endpoints": {
                "health": "/health",
                "chat": "/chat",
                "recover_session": "/session/recover",
                "export_data": "/data/export",
                "cleanup": "/maintenance/cleanup",
                "stats": "/stats"
            }
        }
    )


# ============================================================================
# 错误处理
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """HTTP 异常处理"""
    logger.error(f"HTTP 异常: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "error": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """通用异常处理"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": "Internal server error"}
    )


# ============================================================================
# 启动脚本
# ============================================================================

def run_server():
    """启动 Nalin API 服务器"""
    
    logger.info(f"""
    
    ╔══════════════════════════════════════════════════════════╗
    ║         Nalin AI 对话系统 - API 服务器启动               ║
    ╠══════════════════════════════════════════════════════════╣
    ║ 实例 ID:    {app_config['instance_id']:<40} ║
    ║ 监听端口:   {app_config['port']:<40} ║
    ║ Redis:     {app_config['redis_url']:<40} ║
    ║ 数据库:     {app_config['database_url']:<40} ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=app_config["port"],
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    run_server()

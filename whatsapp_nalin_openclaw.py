"""
WhatsApp + OpenClaw + Nalin Integration
使用 AWorld 框架和 Nalin 来实现 WhatsApp 智能回复

核心流程：
1. OpenClaw 通过 API 获取 WhatsApp 消息
2. Nalin API 生成智能回复
3. OpenClaw 通过 API 发送回复
"""

import asyncio
import json
import requests
import logging
from typing import Dict, Optional, List
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WhatsAppNalinIntegration:
    """OpenClaw + Nalin 的 WhatsApp 集成"""
    
    def __init__(self, 
                 openclaw_port: int = 18789,
                 nalin_url: str = "http://localhost:8002",  # 更新为新的API端口
                 account_id: str = "account_1"):
        """
        初始化集成
        
        Args:
            openclaw_port: OpenClaw API 端口（18789 个人号，18790 工作号）
            nalin_url: Nalin API 地址（新的简化API）
            account_id: 账号标识
        """
        self.openclaw_url = f"http://localhost:{openclaw_port}"
        self.nalin_url = nalin_url
        self.account_id = account_id
        self.is_running = False
        
        logger.info(f"WhatsApp Integration initialized")
        logger.info(f"  Account: {account_id}")
        logger.info(f"  OpenClaw: {self.openclaw_url}")
        logger.info(f"  Nalin: {self.nalin_url}")
    
    async def initialize(self) -> bool:
        """初始化所有服务"""
        
        # 检查 Nalin API (新的简化版)
        try:
            resp = requests.get(f"{self.nalin_url}/", timeout=5)
            if resp.status_code != 200:
                logger.error("Nalin API check failed")
                return False
            data = resp.json()
            logger.info(f"Nalin API OK - {data.get('service', 'Unknown')}")
        except Exception as e:
            logger.error(f"Nalin unreachable: {e}")
            logger.error("请先启动Nalin API: python -m aworld.examples.nalin_chatbot.nalin_api_simple")
            return False
        
        # 检查 OpenClaw
        try:
            resp = requests.get(f"{self.openclaw_url}/health", timeout=5)
            if resp.status_code != 200:
                logger.warning("OpenClaw health check failed - may not be running yet")
            else:
                logger.info("OpenClaw service OK")
        except Exception as e:
            logger.warning(f"OpenClaw unreachable (expected if not started): {e}")
        
        logger.info(f"Initialization complete for account: {self.account_id}")
        return True
    
    async def get_whatsapp_messages(self) -> List[Dict]:
        """从 OpenClaw 获取 WhatsApp 消息"""
        try:
            resp = requests.get(
                f"{self.openclaw_url}/api/whatsapp/messages/pending",
                timeout=5
            )
            
            if resp.status_code == 200:
                messages = resp.json()
                if messages:
                    logger.info(f"Got {len(messages)} pending messages")
                return messages if isinstance(messages, list) else []
            else:
                return []
                
        except Exception as e:
            logger.debug(f"Failed to get messages: {e}")
            return []
    
    async def generate_reply(self, message_text: str, sender: str = "Unknown") -> str:
        """使用 Nalin 生成回复"""
        try:
            # 使用新的简化API端点
            resp = requests.post(
                f"{self.nalin_url}/chat",
                json={
                    "user_id": sender,  # 使用发送者作为user_id以区分不同用户
                    "message": message_text,
                    "user_name": sender  # 传递用户名
                },
                timeout=30
            )
            
            if resp.status_code == 200:
                data = resp.json()
                reply = data.get("response", "Thank you for reaching out!")
                quality_score = data.get("quality_score")
                
                if quality_score:
                    logger.debug(f"Reply quality: {quality_score:.2f}/10")
                
                return reply
            else:
                logger.warning(f"Nalin API error: {resp.status_code} - {resp.text}")
                return "Thank you for reaching out! I'll get back to you soon."
                
        except Exception as e:
            logger.error(f"Reply generation error: {e}")
            return "Thank you for reaching out! I'll get back to you soon."
    
    async def send_whatsapp_message(self, contact: str, message: str) -> bool:
        """通过 OpenClaw 发送 WhatsApp 消息"""
        try:
            resp = requests.post(
                f"{self.openclaw_url}/api/whatsapp/send",
                json={
                    "contact": contact,
                    "message": message,
                    "timestamp": datetime.now().isoformat()
                },
                timeout=10
            )
            
            if resp.status_code == 200:
                logger.info(f"Message sent to {contact}")
                return True
            else:
                logger.warning(f"Failed to send message: {resp.status_code}")
                return False
                
        except Exception as e:
            logger.warning(f"Send error: {e}")
            return False
    
    async def process_messages_loop(self):
        """消息处理主循环"""
        logger.info("Starting message processing loop...")
        
        while self.is_running:
            try:
                # 获取待处理消息
                messages = await self.get_whatsapp_messages()
                
                for msg in messages:
                    try:
                        sender = msg.get("sender", "Unknown")
                        text = msg.get("text", "")
                        msg_id = msg.get("id")
                        
                        if not text:
                            continue
                        
                        logger.info(f"Message from {sender}: {text[:40]}")
                        
                        # 生成回复（传入发送者信息）
                        reply = await self.generate_reply(text, sender)
                        logger.info(f"Reply: {reply[:50]}")
                        
                        # 发送回复
                        success = await self.send_whatsapp_message(sender, reply)
                        
                        # 标记为已处理
                        if success and msg_id:
                            try:
                                requests.post(
                                    f"{self.openclaw_url}/api/whatsapp/messages/{msg_id}/processed",
                                    timeout=5
                                )
                            except:
                                pass
                        
                    except Exception as e:
                        logger.error(f"Process error: {e}")
                        continue
                
                # 每 5 秒检查一次
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Loop error: {e}")
                await asyncio.sleep(5)
    
    async def start(self):
        """启动集成"""
        if not await self.initialize():
            logger.error("Initialization failed")
            return
        
        self.is_running = True
        logger.info("WhatsApp integration started")
        
        try:
            await self.process_messages_loop()
        except KeyboardInterrupt:
            logger.info("Shutdown signal received")
        finally:
            await self.stop()
    
    async def stop(self):
        """停止集成"""
        self.is_running = False
        logger.info(f"WhatsApp integration stopped: {self.account_id}")


async def main():
    """
    主程序
    
    Usage:
    python whatsapp_nalin_openclaw.py account_1 18789
    python whatsapp_nalin_openclaw.py account_2 18790
    """
    import sys
    
    account_id = sys.argv[1] if len(sys.argv) > 1 else "account_1"
    openclaw_port = int(sys.argv[2]) if len(sys.argv) > 2 else 18789
    
    integration = WhatsAppNalinIntegration(
        openclaw_port=openclaw_port,
        account_id=account_id
    )
    
    await integration.start()


if __name__ == "__main__":
    asyncio.run(main())

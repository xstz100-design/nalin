"""
Simple WhatsApp Integration with Nalin API
Uses Baileys WhatsApp Web client
"""

import asyncio
import os
import sys
import json
import httpx
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("WhatsApp-Nalin")

# Nalin API configuration
NALIN_API_URL = "http://localhost:8002"

class WhatsAppNalinBot:
    """Simple WhatsApp bot integrated with Nalin API"""
    
    def __init__(self):
        self.nalin_url = NALIN_API_URL
        self.client = httpx.AsyncClient(timeout=60.0)
        
    async def send_to_nalin(self, user_id: str, message: str, user_name: str = None) -> dict:
        """Send message to Nalin API and get response"""
        try:
            payload = {
                "user_id": user_id,
                "message": message
            }
            if user_name:
                payload["user_name"] = user_name
                
            response = await self.client.post(
                f"{self.nalin_url}/chat",
                json=payload
            )
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.error(f"Error calling Nalin API: {e}")
            return {
                "response": "抱歉，我现在遇到了一些技术问题。请稍后再试。",
                "quality_score": 0
            }
    
    async def get_profile(self, user_id: str) -> dict:
        """Get user profile from Nalin"""
        try:
            response = await self.client.get(
                f"{self.nalin_url}/profile/{user_id}"
            )
            response.raise_for_status()
            return response.json()
        except:
            return {}
    
    async def handle_message(self, sender: str, message: str, sender_name: str = None):
        """Handle incoming WhatsApp message"""
        logger.info(f"📨 Message from {sender_name or sender}: {message}")
        
        # Send to Nalin
        result = await self.send_to_nalin(sender, message, sender_name)
        
        response_text = result.get("response", "...")
        quality = result.get("quality_score", 0)
        
        logger.info(f"🤖 Nalin ({quality:.1f}/10): {response_text}")
        
        return response_text
    
    async def run_cli_test(self):
        """Run in CLI test mode for testing without WhatsApp"""
        logger.info("="*50)
        logger.info("WhatsApp-Nalin CLI Test Mode")
        logger.info("="*50)
        logger.info("Commands:")
        logger.info("  /profile - View user profile")
        logger.info("  /stats - View statistics")
        logger.info("  /quit - Exit")
        logger.info("="*50 + "\n")
        
        # Get user name
        user_name = input("请输入您的名字 (Your name): ").strip()
        if not user_name:
            user_name = "朋友"
            
        user_id = "cli_test_user"
        
        logger.info(f"\n👋 Hi {user_name}! Start chatting with Nalin...\n")
        
        while True:
            try:
                message = input(f"{user_name}: ").strip()
                
                if not message:
                    continue
                    
                if message.lower() in ['/quit', '/exit', 'quit', 'exit']:
                    logger.info("👋 Goodbye!")
                    break
                    
                if message.lower() == '/profile':
                    profile = await self.get_profile(user_id)
                    print(f"\n📋 Profile: {json.dumps(profile, indent=2, ensure_ascii=False)}\n")
                    continue
                    
                if message.lower() == '/stats':
                    try:
                        response = await self.client.get(f"{self.nalin_url}/stats/{user_id}")
                        stats = response.json()
                        print(f"\n📊 Stats: {json.dumps(stats, indent=2, ensure_ascii=False)}\n")
                    except:
                        print("Stats not available")
                    continue
                
                # Get response from Nalin
                response = await self.handle_message(user_id, message, user_name)
                print(f"🌸 Nalin: {response}\n")
                
            except KeyboardInterrupt:
                logger.info("\n👋 Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                
    async def close(self):
        """Cleanup"""
        await self.client.aclose()


async def main():
    """Main entry point"""
    import sys
    
    mode = sys.argv[1] if len(sys.argv) > 1 else "cli"
    
    bot = WhatsAppNalinBot()
    
    try:
        if mode == "cli":
            await bot.run_cli_test()
        else:
            logger.error(f"Unknown mode: {mode}")
            logger.info("Available modes: cli")
            sys.exit(1)
            
    finally:
        await bot.close()


if __name__ == "__main__":
    asyncio.run(main())

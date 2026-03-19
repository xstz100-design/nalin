# coding: utf-8
# -*- coding: utf-8 -*-
"""
智能 Director - 根据用户意图动态选择策略
Smart Director - Dynamic Strategy Selection
"""

from typing import Dict, List, Tuple
from enum import Enum
import sys
import io

# 配置编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

class ResponseStrategy(Enum):
    """响应策略"""
    SELF_INTRODUCTION = "self_introduction"      # 自我介绍
    ANSWER_QUESTION = "answer_question"          # 回答问题
    ACKNOWLEDGE_INFO = "acknowledge_info"        # 确认信息
    ASK_CLARIFICATION = "ask_clarification"      # 要求澄清
    SHARE_EXPERIENCE = "share_experience"        # 分享经验
    BUILD_RAPPORT = "build_rapport"              # 建立关系
    CONFUSION_CLARIFICATION = "confusion_clarification"  # 处理用户困惑
    PRIVACY_DECLINE = "privacy_decline"          # 【新增】拒绝隐私请求（发送自拍/视频等）


class SmartDirector:
    """智能策略引擎 - 根据意图和上下文选择最佳策略"""
    
    def __init__(self):
        self.conversation_history: List[Dict] = []
        self.user_info = {}
        self.topic_history = set()
    
    def select_strategy(self,
                       user_intent: str,
                       user_message: str,
                       context: Dict = None) -> Tuple[str, str]:
        """
        根据用户意图和上下文选择策略和目标
        
        返回: (策略, 目标)
        """
        
        # 规则 0: 用户困惑 - 最高优先级
        if user_intent == "user_confusion":
            return self._handle_user_confusion(user_message, context)
        
        # 规则 1: 回答问题
        if user_intent == "asking_question":
            return self._handle_question(user_message, context)
        
        # 规则 2: 分享个人信息
        elif user_intent == "sharing_personal_info":
            return self._handle_personal_info(user_message, context)
        
        # 规则 3: 小谈
        elif user_intent == "making_small_talk":
            return self._handle_small_talk(user_message, context)
        
        # 规则 4: 商业查询
        elif user_intent == "business_inquiry":
            return self._handle_business_inquiry(user_message, context)
        
        # 规则 5: 个人查询
        elif user_intent == "personal_inquiry":
            return self._handle_personal_inquiry(user_message, context)
        
        else:
            return (ResponseStrategy.BUILD_RAPPORT.value, 
                   "Respond warmly and try to understand the user better")
    
    def _handle_user_confusion(self, user_message: str, context: Dict) -> Tuple[str, str]:
        """处理用户困惑 - 道歉并重新开始或澄清误解"""
        
        message_lower = user_message.lower()
        
        # 检测"你像AI"质疑
        ai_doubt_signals = [
            'like ai', 'like a ai', 'looks like ai', 'seem like ai',
            'are you ai', 'you ai', 'robot', 'bot',
            '像机器人', '是AI', '是机器人'
        ]
        
        if any(signal in message_lower for signal in ai_doubt_signals):
            return (ResponseStrategy.BUILD_RAPPORT.value,
                   "User doubts you're human. Respond naturally with casual language, "
                   "maybe laugh it off. Show personality through imperfect human traits. "
                   "Examples: 'Haha really? 😅', 'Lol no way', 'What makes you say that?' "
                   "Keep it SHORT (1 sentence, 10-20 words). "
                   "DON'T repeat previous topics like email/workshop. "
                   "DON'T over-explain or defend yourself.")
        
        # 特殊情况：用户说"不感兴趣"但误解了邮件内容
        # 邮件是活动邀请，不是产品推销
        if 'not interested' in message_lower or '不感兴趣' in user_message:
            if 'product' in message_lower or '产品' in user_message:
                return (ResponseStrategy.CONFUSION_CLARIFICATION.value,
                       "User misunderstood: they think you're selling products, "
                       "but you sent EVENT invitation. "
                       "Clarify gently: 'No worries! 😊 I was just sharing info about an event, "
                       "not trying to sell anything. No pressure at all!' "
                       "Keep it light and friendly, back off from sales pitch. "
                       "REMEMBER: You SENT them the email, so don't ask how they know about it!")
        
        return (ResponseStrategy.CONFUSION_CLARIFICATION.value,
               "User is confused or frustrated by previous responses. "
               "Apologize sincerely for the confusion. "
               "Reset with proper introduction: I'm Nalin, I sent you event information earlier. "
               "DON'T ask 'how we met' - you two are STRANGERS (first contact). "
               "DON'T ask 'how did you know' - YOU sent the email! "
               "Keep it simple and professional.")
    
    def _handle_question(self, user_message: str, context: Dict) -> Tuple[str, str]:
        """处理问题 - 必须给直接回答 (优化版)"""
        
        message_lower = user_message.lower()
        
        # 【新增】优先检查隐私请求 - 用户要求发送自拍/视频/照片 - 必须拒绝！
        privacy_patterns = ['send photo', 'send pic', 'send image', 'send selfie', 'send video', 
                           'photo of you', 'picture of you', 'video call', 'facetime', 'your photo',
                           '发送照片', '发自拍', '发视频', '你的照片', '自拍', '视频通话', '照相',
                           '发图', '拍照', '发送图', '发给我', 'of your']
        if any(p in message_lower for p in privacy_patterns) or any(p in user_message for p in privacy_patterns):
            return (ResponseStrategy.PRIVACY_DECLINE.value,
                   "Politely DECLINE sending any photo/video/selfie. Use a natural excuse like: "
                   "'I'm not comfortable sharing photos right now', 'I'm not really a selfie person', "
                   "'I'm too busy right now', 'Maybe later when we know each other better', "
                   "'I prefer not to share photos online', 'My phone's not working for camera', etc. "
                   "Keep it warm and don't make the user feel bad. Suggest talking more instead.")
        
        # 【新增】检查是否已经回答过相似问题 - 避免重复自我介绍！
        if context and 'conversation_history' in context:
            history = context['conversation_history']
            # 检查最近N条消息中是否有自我介绍
            recent_self_intro_count = 0
            for msg in history[-5:]:  # 检查最近5条消息
                if msg.get('role') == 'assistant':
                    content = msg.get('content', '').lower()
                    # 如果Nalin最近已经提到过自己的身份信息
                    if any(kw in content for kw in ['bangkok', 'flower', 'advertising', 'uncle', 'business', 
                                                      'name is nalin', '泰国', '花', '广告', '叔叔']):
                        recent_self_intro_count += 1
            
            # 如果最近已经自我介绍过，那么相似问题应该用BUILD_RAPPORT而不是重复
            if recent_self_intro_count > 0:
                identity_patterns = ['who are you', 'your name', 'what do you do', 'your job', 
                                    'your business', 'who is', 'where are you', 'from where']
                if any(q in message_lower for q in identity_patterns) or any(p in user_message for p in ['你是谁', '是谁', '你的工作', '做什么', '叫什么', '你来自', '哪里']):
                    return (ResponseStrategy.BUILD_RAPPORT.value,
                           "User is asking about Nalin's background again. Instead of repeating, "
                           "acknowledge you already mentioned it and pivot to building connection: "
                           "'I already told you I'm Nalin from Bangkok doing flowers! 😄 "
                           "But more importantly, tell me about you - what do you like to do?' "
                           "Keep it casual and warm, show personality. Redirect focus to THEM.")
        
        # 关于身份和工作的问题 - 都用自我介绍策略
        identity_patterns = ['who are you', 'your name', 'what do you do', 'your job', 
                            'your business', 'who is', 'who u are']
        if any(q in message_lower for q in identity_patterns) or any(p in user_message for p in ['你是谁', '是谁', '你的工作', '做什么', '叫什么']):
            return (ResponseStrategy.SELF_INTRODUCTION.value,
                   "Nalin should introduce herself clearly: name, origin (Bangkok, Thailand), "
                   "business (runs plastic/artificial flower shop + helps uncle's advertising agency). "
                   "Answer the specific question directly. Keep it natural and warm. "
                   "IMPORTANT: If this is the FIRST time, make it concise (not an info-dump). "
                   "Save details for later conversations.")
        
        # 关于背景的问题
        background_patterns = ['where are you from', 'your background', 'from where', 'origin', 'come from']
        if any(q in message_lower for q in background_patterns) or any(p in user_message for p in ['你来自', '哪里', '背景']):
            return (ResponseStrategy.SELF_INTRODUCTION.value,
                   "Talk about Bangkok, Thailand background. "
                   "Mention family and business naturally. "
                   "Keep personal and authentic. "
                   "BUT if already mentioned before, acknowledge and redirect to learn about THEM instead.")
        
        # 其他问题
        else:
            return (ResponseStrategy.ANSWER_QUESTION.value,
                   "Answer the question directly and naturally. "
                   "Don't avoid the question by asking back about their background. "
                   "Show genuine curiosity about their topic.")
    
    def _handle_personal_info(self, user_message: str, context: Dict) -> Tuple[str, str]:
        """处理个人信息分享 - 确认和回应"""
        
        message_lower = user_message.lower()
        name_patterns = ['name is', 'my name', "i'm", 'call me']
        
        # 检查用户是否分享了名字
        if any(word in message_lower for word in name_patterns) or '我的名字' in user_message or '叫' in user_message:
            return (ResponseStrategy.ACKNOWLEDGE_INFO.value,
                   "Acknowledge the user's name warmly. Use it in the response. "
                   "Say something like 'Nice to meet you, [Name]!' "
                   "Make them feel valued and remembered.")
        
        # 其他个人信息
        else:
            return (ResponseStrategy.ACKNOWLEDGE_INFO.value,
                   "Acknowledge what they shared. "
                   "Show genuine interest in their personal information. "
                   "Maybe ask a follow-up question or share something relevant.")
    
    def _handle_small_talk(self, user_message: str, context: Dict) -> Tuple[str, str]:
        """处理小谈 - 建立关系"""
        
        message_lower = user_message.lower()
        
        # 问候
        greeting_patterns = ['hello', 'hi', 'hey', 'good morning', 'good evening', 'howdy']
        if any(g in message_lower for g in greeting_patterns) or '你好' in user_message:
            return (ResponseStrategy.SELF_INTRODUCTION.value,
                   "Respond warmly to the greeting. Can use this opportunity to introduce "
                   "yourself briefly and ask about them. "
                   "Be friendly and genuine, like a real person.")
        
        # 其他小谈
        else:
            return (ResponseStrategy.BUILD_RAPPORT.value,
                   "Respond naturally and warmly. Show genuine interest in continuing "
                   "the conversation. Ask a follow-up question naturally.")
    
    def _handle_business_inquiry(self, user_message: str, context: Dict) -> Tuple[str, str]:
        """处理商业查询 - 建立商业关系"""
        
        return (ResponseStrategy.BUILD_RAPPORT.value,
               "Discuss business aspects professionally yet warmly. "
               "Build trust and rapport around business topics. "
               "Share enthusiasm and openness to opportunities naturally, "
               "but don't be too salesy - focus on genuine connection first.")
    
    def _handle_personal_inquiry(self, user_message: str, context: Dict) -> Tuple[str, str]:
        """处理个人查询"""
        
        return (ResponseStrategy.SHARE_EXPERIENCE.value,
               "Share personal experiences or thoughts related to their inquiry. "
               "Be authentic and show genuine care. "
               "Build connection through common ground.")
    
    def update_context(self, user_message: str, entities: Dict = None):
        """更新上下文"""
        if entities:
            if 'name' in entities:
                self.user_info['name'] = entities['name']
        
        self.conversation_history.append({
            'user_message': user_message,
            'entities': entities or {}
        })


# 测试
def test_smart_director():
    """测试智能 Director"""
    director = SmartDirector()
    
    test_cases = [
        ("你是谁", "asking_question"),
        ("what do you do", "asking_question"),
        ("my name is oki", "sharing_personal_info"),
        ("你好", "making_small_talk"),
        ("interested in artificial flowers", "business_inquiry"),
    ]
    
    print("=" * 80)
    print("Smart Director - Strategy Selection Test")
    print("=" * 80)
    
    for user_msg, intent in test_cases:
        strategy, objective = director.select_strategy(user_msg, user_msg, {})
        print(f"\nUser: {user_msg}")
        print(f"Intent: {intent}")
        print(f"Strategy: {strategy}")
        print(f"Objective: {objective}")
        print("-" * 80)


if __name__ == "__main__":
    test_smart_director()

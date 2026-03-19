# coding: utf-8
# -*- coding: utf-8 -*-
"""
English Social Register System
英语社交语域系统 - 控制英文输出的"真人感"

核心理念：
- 真实感 > 完美语法
- 口语化 > 书面语
- 简短 > 完整

适用场景：
- 陌生客户冷启动
- 社交型对话
- 长期关系建立
"""

from enum import Enum
from typing import List, Dict, Optional
from dataclasses import dataclass
import re


class EnglishRegister(Enum):
    """英语社交语域级别"""
    CASUAL_HUMAN = 1      # 随意真人（默认）
    WARM_PROFESSIONAL = 2  # 温暖专业
    FORMAL_BUSINESS = 3    # 正式商务


@dataclass
class RegisterFeatures:
    """语域特征配置"""
    allow_incomplete_sentences: bool
    allow_fillers: bool
    allow_emoji: bool
    use_contractions: bool  # 缩写（don't, I'm）
    formality_level: int  # 1-10
    sentence_length_max: int
    
    
class EnglishRegisterController:
    """英语语域控制器"""
    
    # 口语缓冲词（Fillers）- 让回复更像真人
    CASUAL_FILLERS = [
        "yeah", "yup", "nah", "kinda", "sorta", "honestly", 
        "tbh", "actually", "like", "you know", "I mean",
        "basically", "pretty much", "fair enough"
    ]
    
    # 过于正式的词汇（需要替换）
    FORMAL_WORDS = {
        "assist": "help",
        "provide": "give",
        "require": "need",
        "utilize": "use",
        "regarding": "about",
        "commence": "start",
        "terminate": "end",
        "furthermore": "also",
        "subsequently": "then",
        "approximately": "about",
        "demonstrate": "show",
        "facilitate": "help with",
        "endeavor": "try",
        "implement": "do",
        "optimal": "best"
    }
    
    # AI 死亡短语（必须避免）
    AI_DEATH_PHRASES = [
        "feel free to",
        "I'd be happy to",
        "I'm here to help",
        "Is there anything else",
        "How can I assist",
        "That's a great question",
        "Thank you for sharing",
        "I appreciate your",
        "Let me know if you need",
        "Don't hesitate to"
    ]
    
    # 安全亲昵模板（按阶段）
    SAFE_AFFECTION_TEMPLATES = {
        "ice_breaking": [
            "That sounds nice actually.",
            "Yeah, I get that.",
            "Haha yeah, that happens.",
            "That's kinda cool.",
            "Fair enough.",
        ],
        "engagement_test": [
            "I can see why you'd think that.",
            "That makes sense.",
            "Yeah, that's interesting.",
            "Haha yeah, relatable.",
        ],
        "shallow_exchange": [
            "That's actually pretty interesting.",
            "I get what you mean.",
            "Yeah, I've noticed that too.",
            "That sounds like fun.",
        ],
        "deepening": [
            "That's really cool actually.",
            "I can relate to that.",
            "Yeah, I totally get that.",
            "That sounds meaningful to you.",
        ]
    }
    
    def __init__(self):
        """初始化语域控制器"""
        self.register_configs = {
            EnglishRegister.CASUAL_HUMAN: RegisterFeatures(
                allow_incomplete_sentences=True,
                allow_fillers=True,
                allow_emoji=True,
                use_contractions=True,
                formality_level=2,
                sentence_length_max=15
            ),
            EnglishRegister.WARM_PROFESSIONAL: RegisterFeatures(
                allow_incomplete_sentences=False,
                allow_fillers=False,
                allow_emoji=True,
                use_contractions=True,
                formality_level=6,
                sentence_length_max=25
            ),
            EnglishRegister.FORMAL_BUSINESS: RegisterFeatures(
                allow_incomplete_sentences=False,
                allow_fillers=False,
                allow_emoji=False,
                use_contractions=False,
                formality_level=9,
                sentence_length_max=30
            )
        }
    
    def convert_to_register(self, text: str, register: EnglishRegister, 
                           conversation_stage: str = "ice_breaking") -> str:
        """
        将文本转换为指定语域
        
        Args:
            text: 原始文本
            register: 目标语域
            conversation_stage: 对话阶段
            
        Returns:
            转换后的文本
        """
        config = self.register_configs[register]
        
        # Step 1: 检测并移除 AI 死亡短语
        text = self._remove_ai_phrases(text)
        
        # Step 2: 根据语域调整正式度
        if register == EnglishRegister.CASUAL_HUMAN:
            text = self._casualize(text)
        elif register == EnglishRegister.WARM_PROFESSIONAL:
            text = self._professionalize(text)
        elif register == EnglishRegister.FORMAL_BUSINESS:
            text = self._formalize(text)
        
        # Step 3: 控制缩写
        if config.use_contractions:
            text = self._add_contractions(text)
        else:
            text = self._remove_contractions(text)
        
        # Step 4: 控制句子长度
        text = self._control_sentence_length(text, config.sentence_length_max)
        
        # Step 5: 添加口语缓冲词（仅 CASUAL）
        if config.allow_fillers and register == EnglishRegister.CASUAL_HUMAN:
            text = self._maybe_add_filler(text)
        
        return text
    
    def _remove_ai_phrases(self, text: str) -> str:
        """移除 AI 死亡短语"""
        for phrase in self.AI_DEATH_PHRASES:
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            text = pattern.sub("", text)
        
        # 清理多余空格
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _casualize(self, text: str) -> str:
        """口语化处理"""
        # 替换正式词汇
        for formal, casual in self.FORMAL_WORDS.items():
            pattern = re.compile(r'\b' + formal + r'\b', re.IGNORECASE)
            text = pattern.sub(casual, text)
        
        # 简化过长句子
        sentences = text.split('.')
        if len(sentences) > 2:
            # 只保留前2句，或随机选择
            text = '. '.join(sentences[:2]).strip()
            if text and not text.endswith('.'):
                text += '.'
        
        return text
    
    def _professionalize(self, text: str) -> str:
        """专业化处理（保持温暖）"""
        # 确保语法正确但不过于正式
        # 移除过于口语的表达
        casual_patterns = [
            (r'\bkinda\b', 'somewhat'),
            (r'\bsorta\b', 'somewhat'),
            (r'\bgonna\b', 'going to'),
            (r'\bwanna\b', 'want to'),
        ]
        
        for pattern, replacement in casual_patterns:
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text
    
    def _formalize(self, text: str) -> str:
        """正式化处理"""
        # 移除所有口语化元素
        text = self._professionalize(text)
        
        # 移除 emoji
        text = re.sub(r'[😀-🙏🌀-🗿🚀-🛿]', '', text)
        
        return text
    
    def _add_contractions(self, text: str) -> str:
        """添加缩写"""
        contractions = {
            r'\bI am\b': "I'm",
            r'\bYou are\b': "You're",
            r'\bIt is\b': "It's",
            r'\bThat is\b': "That's",
            r'\bdo not\b': "don't",
            r'\bdoes not\b': "doesn't",
            r'\bdid not\b': "didn't",
            r'\bcan not\b': "can't",
            r'\bcannot\b': "can't",
            r'\bwill not\b': "won't",
            r'\bwould not\b': "wouldn't",
            r'\bshould not\b': "shouldn't",
            r'\bI have\b': "I've",
            r'\bI would\b': "I'd",
            r'\bI will\b': "I'll",
        }
        
        for full, contraction in contractions.items():
            text = re.sub(full, contraction, text, flags=re.IGNORECASE)
        
        return text
    
    def _remove_contractions(self, text: str) -> str:
        """移除缩写（正式场合）"""
        expansions = {
            r"\bI'm\b": "I am",
            r"\bYou're\b": "You are",
            r"\bIt's\b": "It is",
            r"\bThat's\b": "That is",
            r"\bdon't\b": "do not",
            r"\bdoesn't\b": "does not",
            r"\bdidn't\b": "did not",
            r"\bcan't\b": "cannot",
            r"\bwon't\b": "will not",
            r"\bwouldn't\b": "would not",
            r"\bshouldn't\b": "should not",
            r"\bI've\b": "I have",
            r"\bI'd\b": "I would",
            r"\bI'll\b": "I will",
        }
        
        for contraction, full in expansions.items():
            text = re.sub(contraction, full, text, flags=re.IGNORECASE)
        
        return text
    
    def _control_sentence_length(self, text: str, max_words: int) -> str:
        """控制句子长度"""
        sentences = []
        for sentence in text.split('.'):
            sentence = sentence.strip()
            if not sentence:
                continue
            
            words = sentence.split()
            if len(words) > max_words:
                # 截断过长句子
                sentence = ' '.join(words[:max_words])
            
            sentences.append(sentence)
        
        return '. '.join(sentences) + '.' if sentences else text
    
    def _maybe_add_filler(self, text: str, probability: float = 0.3) -> str:
        """
        随机添加口语缓冲词
        
        Args:
            text: 原文
            probability: 添加概率
            
        Returns:
            可能包含缓冲词的文本
        """
        import random
        
        if random.random() < probability:
            filler = random.choice(self.CASUAL_FILLERS)
            
            # 决定插入位置
            if random.random() < 0.5:
                # 句首
                text = f"{filler.capitalize()}, {text}"
            else:
                # 句中（第一个逗号后）
                if ',' in text:
                    parts = text.split(',', 1)
                    text = f"{parts[0]}, {filler} {parts[1]}"
        
        return text
    
    def get_safe_template(self, stage: str, count: int = 1) -> List[str]:
        """
        获取安全亲昵模板
        
        Args:
            stage: 对话阶段
            count: 返回数量
            
        Returns:
            模板列表
        """
        import random
        
        templates = self.SAFE_AFFECTION_TEMPLATES.get(stage, 
                     self.SAFE_AFFECTION_TEMPLATES["ice_breaking"])
        
        return random.sample(templates, min(count, len(templates)))
    
    def is_too_formal(self, text: str) -> bool:
        """检测文本是否过于正式"""
        formal_indicators = 0
        
        # 检测正式词汇
        for word in self.FORMAL_WORDS.keys():
            if re.search(r'\b' + word + r'\b', text, re.IGNORECASE):
                formal_indicators += 1
        
        # 检测 AI 死亡短语
        for phrase in self.AI_DEATH_PHRASES:
            if phrase.lower() in text.lower():
                formal_indicators += 2
        
        return formal_indicators >= 2
    
    def is_too_casual(self, text: str, stage: str) -> bool:
        """检测文本是否过于随意（根据阶段）"""
        if stage in ["business_inquiry", "established"]:
            # 检测是否包含过多口语词
            casual_count = sum(1 for filler in self.CASUAL_FILLERS 
                             if filler in text.lower())
            return casual_count > 2
        
        return False


# 全局单例
_register_controller = None

def get_register_controller() -> EnglishRegisterController:
    """获取全局语域控制器"""
    global _register_controller
    if _register_controller is None:
        _register_controller = EnglishRegisterController()
    return _register_controller


# 便捷函数
def make_casual(text: str, stage: str = "ice_breaking") -> str:
    """将文本转换为口语化"""
    controller = get_register_controller()
    return controller.convert_to_register(text, EnglishRegister.CASUAL_HUMAN, stage)

def make_professional(text: str) -> str:
    """将文本转换为温暖专业"""
    controller = get_register_controller()
    return controller.convert_to_register(text, EnglishRegister.WARM_PROFESSIONAL)

def make_formal(text: str) -> str:
    """将文本转换为正式商务"""
    controller = get_register_controller()
    return controller.convert_to_register(text, EnglishRegister.FORMAL_BUSINESS)

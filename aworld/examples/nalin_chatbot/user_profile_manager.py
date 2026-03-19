"""
多用户画像管理系统 - User Profile Manager
实现实时用户画像构建、持久化存储、动态演变

核心功能:
1. 用户档案管理: 基础信息、动态特征、交互历史
2. 实时画像更新: 每次交互自动更新用户理解
3. 信任度演变: 10阶段递进式信任模型
4. 对话阶段追踪: 用户关系深度分析
5. 偏好学习: 交叉用户模式识别
6. 历史回放: 完整交互记录回放和分析
"""

import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field, fields
from enum import Enum
from functools import lru_cache
from contextlib import contextmanager
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class TrustLevel(Enum):
    """信任度等级 (10阶段模型)"""
    UNKNOWN = 0  # 未知
    INITIAL_CONTACT = 1  # 初始接触
    CASUAL_CHAT = 2  # 随意聊天
    GROWING_INTEREST = 3  # 兴趣增长
    BUILDING_TRUST = 4  # 信任建立
    DEEPER_SHARING = 5  # 深入分享
    PERSONAL_DETAILS = 6  # 个人细节
    EMOTIONAL_BOND = 7  # 情感共鸣
    HIGH_TRUST = 8  # 高度信任
    INTIMATE_FRIEND = 9  # 亲密朋友
    BEST_FRIEND = 10  # 最好朋友


class ConversationStage(Enum):
    """对话阶段"""
    INITIAL = 1
    WARM_UP = 2
    INTEREST_BUILDING = 3
    TRUST_PHASE = 4
    PERSONAL_SHARING = 5
    DEEPER_CONNECTION = 6
    BUSINESS_DISCUSSION = 7
    LIFE_DISCUSSION = 8
    INTIMATE_DISCUSSION = 9
    CLOSE_RELATIONSHIP = 10


@dataclass
class BasicInfo:
    """用户基本信息"""
    user_id: str
    name: str
    location: str = ""
    industry: str = ""
    age_estimate: int = 0
    gender: str = ""
    language: str = "en"
    timezone: str = ""
    contact_number: str = ""
    profile_pic_url: str = ""

@dataclass
class Interests:
    """话题兴趣 (5分制)"""
    religion_interest: float = 0.0
    travel_interest: float = 0.0
    food_interest: float = 0.0
    sports_interest: float = 0.0
    family_interest: float = 0.0
    business_interest: float = 0.0

@dataclass
class DynamicProfile:
    """用户动态画像 (实时更新)"""
    trust_level: int = 0
    conversation_stage: int = 1
    last_interaction: str = ""
    interaction_count: int = 0
    interests: Interests = field(default_factory=Interests)
    introvert_probability: float = 0.5
    humor_responsiveness: float = 0.5
    formality_preference: float = 0.5
    preferred_response_time: str = "immediate"
    active_hours: List[int] = field(default_factory=lambda: list(range(9, 22)))
    timezone_offset: int = 0
    message_length_preference: str = "medium"
    emoji_usage_frequency: float = 0.5
    response_speed_pattern: str = "consistent"

@dataclass
class InteractionRecord:
    """一次交互的记录"""
    user_id: str
    timestamp: datetime
    message_type: str
    user_message: str
    bot_response: str
    response_strategy: str
    user_sentiment: str
    trust_change: float
    topics: List[str]
    entities: List[str]


class UserProfileManager:
    """用户档案管理"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._create_tables()
        # Decorate methods with cache
        self.get_profile = lru_cache(maxsize=128)(self._get_profile)
        self.get_basic_info = lru_cache(maxsize=128)(self._get_basic_info)

    @contextmanager
    def _get_db_connection(self):
        """Provides a transactional database connection."""
        conn = sqlite3.connect(self.db_path, timeout=10)
        try:
            yield conn
        finally:
            conn.close()

    def _create_tables(self):
        """创建数据库表"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY, name TEXT, location TEXT, industry TEXT,
                    age_estimate INTEGER, gender TEXT, language TEXT, timezone TEXT,
                    contact_number TEXT, profile_pic_url TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id TEXT PRIMARY KEY, dynamic_profile TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS interactions (
                    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, timestamp TEXT,
                    message_type TEXT, user_message TEXT, bot_response TEXT, response_strategy TEXT,
                    user_sentiment TEXT, trust_change REAL, topics TEXT, entities TEXT
                )
            ''')
            conn.commit()

    def _get_basic_info(self, user_id: str) -> Optional[BasicInfo]:
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            if not row:
                return None
            return BasicInfo(*row)

    def _get_profile(self, user_id: str) -> Optional[DynamicProfile]:
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT dynamic_profile FROM user_profiles WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            if not row or not row[0]:
                # If no dynamic profile exists, create a default one
                return DynamicProfile()
            
            data = json.loads(row[0])
            data['interests'] = Interests(**data.get('interests', {}))
            profile_keys = {f.name for f in fields(DynamicProfile)}
            clean_data = {k: v for k, v in data.items() if k in profile_keys}
            return DynamicProfile(**clean_data)

    def create_user(self, user_id: str, name: str, **kwargs) -> str:
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO users (user_id, name, location, industry, age_estimate, gender, language, timezone, contact_number, profile_pic_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, name, kwargs.get('location', ''), kwargs.get('industry', ''),
                kwargs.get('age', 0), kwargs.get('gender', ''), kwargs.get('language', 'en'),
                kwargs.get('timezone', ''), kwargs.get('contact_number', ''), kwargs.get('profile_pic_url', '')
            ))

            initial_profile = DynamicProfile()
            profile_dict = asdict(initial_profile)
            profile_dict['interests'] = asdict(initial_profile.interests)
            cursor.execute("""
                INSERT OR IGNORE INTO user_profiles (user_id, dynamic_profile) VALUES (?, ?)
            """, (user_id, json.dumps(profile_dict)))
            conn.commit()

        self.get_profile.cache_clear()
        self.get_basic_info.cache_clear()
        return user_id

    def update_profile(self, user_id: str, profile: DynamicProfile):
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            profile_dict = asdict(profile)
            profile_dict['interests'] = asdict(profile.interests)
            cursor.execute("UPDATE user_profiles SET dynamic_profile = ? WHERE user_id = ?", (json.dumps(profile_dict), user_id))
            conn.commit()
        self.get_profile.cache_clear()

    def update_trust_level(self, user_id: str, trust_change: float) -> float:
        profile = self.get_profile(user_id)
        if not profile: return 0
        profile.trust_level = max(0, min(10, profile.trust_level + trust_change))
        self.update_profile(user_id, profile)
        return profile.trust_level

    def advance_conversation_stage(self, user_id: str) -> int:
        profile = self.get_profile(user_id)
        if not profile: return 1
        profile.conversation_stage = min(10, profile.conversation_stage + 1)
        self.update_profile(user_id, profile)
        return profile.conversation_stage

    def record_interaction(self, user_id: str, interaction: InteractionRecord):
        logging.debug(f"Recording interaction for user {user_id}")
        profile = self.get_profile(user_id)
        if not profile:
            raise ValueError(f"User with id {user_id} not found")
        
        profile.last_interaction = interaction.timestamp.isoformat()
        profile.interaction_count += 1
        self._update_interests(profile, interaction.user_message)
        self.update_profile(user_id, profile)
        
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO interactions (user_id, timestamp, message_type, user_message, bot_response, response_strategy, user_sentiment, trust_change, topics, entities)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                interaction.user_id, interaction.timestamp.isoformat(), interaction.message_type,
                interaction.user_message, interaction.bot_response, interaction.response_strategy,
                interaction.user_sentiment, interaction.trust_change,
                json.dumps(interaction.topics), json.dumps(interaction.entities)
            ))
            conn.commit()

    def _update_interests(self, profile: DynamicProfile, message: str):
        interest_keywords = {
            'religion_interest': ['god', 'church', 'pray', 'faith', 'religion'],
            'travel_interest': ['travel', 'trip', 'vacation', 'fly', 'hotel'],
            'food_interest': ['food', 'eat', 'restaurant', 'cook', 'delicious'],
            'sports_interest': ['sport', 'game', 'team', 'play', 'match'],
            'family_interest': ['family', 'son', 'daughter', 'wife', 'husband'],
            'business_interest': ['business', 'work', 'company', 'sell', 'market']
        }
        for interest, keywords in interest_keywords.items():
            if any(keyword in message.lower() for keyword in keywords):
                current_value = getattr(profile.interests, interest)
                setattr(profile.interests, interest, min(5.0, current_value + 0.1))

    def get_interaction_history(self, user_id: str, limit: int = 10) -> List[InteractionRecord]:
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT user_id, timestamp, message_type, user_message, bot_response, response_strategy, user_sentiment, trust_change, topics, entities
                FROM interactions WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?
            """, (user_id, limit))
            rows = cursor.fetchall()
            return [InteractionRecord(
                user_id=row[0], timestamp=datetime.fromisoformat(row[1]), message_type=row[2],
                user_message=row[3], bot_response=row[4], response_strategy=row[5],
                user_sentiment=row[6], trust_change=row[7], topics=json.loads(row[8]),
                entities=json.loads(row[9])
            ) for row in rows]

    def replay_interaction_history(self, user_id: str) -> str:
        history = self.get_interaction_history(user_id, limit=100)
        profile = self.get_profile(user_id)
        count = profile.interaction_count if profile else 0
        
        replay_text = f"=== 交互历史回放: {user_id} ===\n总交互数: {count}\n\n"
        if not history:
            return replay_text
        
        for i, interaction in enumerate(reversed(history), 1):
            replay_text += f"{i}. [{interaction.timestamp.strftime('%Y-%m-%d %H:%M')}]\n"
            replay_text += f"   👤 用户: {interaction.user_message}\n"
            replay_text += f"   🤖 Nalin: {interaction.bot_response}\n"
            replay_text += f"   (策略: {interaction.response_strategy}, 情感: {interaction.user_sentiment}, 信任度变化: {interaction.trust_change:+.2f})\n\n"
        return replay_text

    def generate_user_summary(self, user_id: str) -> str:
        basic_info = self.get_basic_info(user_id)
        profile = self.get_profile(user_id)
        if not basic_info or not profile:
            return f"用户 {user_id} 未找到。"
        
        summary = f"用户 {basic_info.name} ({user_id}) 的总结:\n"
        summary += f"信任度: {profile.trust_level}/10, 对话阶段: {profile.conversation_stage}/10\n"
        
        interests = asdict(profile.interests)
        sorted_interests = sorted(interests.items(), key=lambda item: item[1], reverse=True)
        
        summary += "主要兴趣:\n"
        for interest, value in sorted_interests[:3]:
            if value > 0.1:
                summary += f"  - {interest.replace('_interest', '')}: {value:.1f}/5.0\n"
        return summary

    def list_users(self) -> List[Dict[str, Any]]:
        """Get list of all users with their basic info and profile stats"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT user_id FROM users')
            user_ids = [row[0] for row in cursor.fetchall()]
        
        users_data = []
        for user_id in user_ids:
            basic_info = self.get_basic_info(user_id)
            profile = self.get_profile(user_id)
            if basic_info and profile:
                users_data.append({
                    'user_id': user_id,
                    'name': basic_info.name,
                    'trust_level': profile.trust_level,
                    'conversation_stage': profile.conversation_stage,
                    'interaction_count': profile.interaction_count,
                    'last_interaction': profile.last_interaction
                })
        return users_data

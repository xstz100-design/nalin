"""
Nalin对话系统 - 优化后的统一接口
Nalin Chatbot System - Optimized Unified Interface
"""

# 核心对话系统
from .swarm_v2 import NalinChatbotSwarm
from .user_profile_model import UserProfile
from .nalin_core import get_nalin_core

# 质量控制系统（新）
from .unified_quality_system import (
    get_quality_controller,
    UnifiedQualityController,
    QualityReport,
    quick_quality_check
)

# Prompt工程系统（新）
from .prompt_engineering_system import (
    get_prompt_library,
    get_prompt_optimizer,
    build_director_prompt,
    build_actor_prompt
)

# 人性化控制系统（新）
from .english_social_register import (
    get_register_controller,
    make_casual,
    make_professional
)

from .affection_controller import (
    get_affection_controller,
    check_affection,
    TrustLevel
)

from .conversation_rhythm_controller import (
    get_rhythm_controller,
    check_rhythm
)

from .human_likeness_regulator import (
    get_regulator_agent,
    regulate_response
)

# 安全风控系统
from .safety_pipeline_unified import (
    SafetyControlPipeline,
    RiskLevel,
)

from .safety_checkers import (
    IntentRecognizer,
    LogicReviewer,
    EmotionDetector,
)

from .safety_compliance import (
    ComplianceChecker,
    AuthenticityChecker,
)

from .safety_types import (
    IntentType,
)

# from .orchestrator import (
#     NalinOrchestrator
# )

# 版本信息
__version__ = "4.0.0-optimized"
__author__ = "AWorld Team"
__description__ = "Nalin Chatbot - Optimized with Quality Control & Human-like Enhancement"

# 导出接口
__all__ = [
    # 核心系统
    "NalinChatbotSwarm",
    "UserProfile",
    "get_nalin_core",
    
    # 质量控制
    "get_quality_controller",
    "UnifiedQualityController",
    "QualityReport",
    "quick_quality_check",
    
    # Prompt工程
    "get_prompt_library",
    "get_prompt_optimizer",
    "build_director_prompt",
    "build_actor_prompt",
    
    # 人性化控制
    "get_register_controller",
    "make_casual",
    "make_professional",
    "get_affection_controller",
    "check_affection",
    "TrustLevel",
    "get_rhythm_controller",
    "check_rhythm",
    "get_regulator_agent",
    "regulate_response",
    
    # 安全风控
    "SafetyControlPipeline",
    "IntentRecognizer",
    "LogicReviewer",
    "EmotionDetector",
    "ComplianceChecker",
    "AuthenticityChecker",
    "RiskLevel",
    "IntentType",
]


# 便利函数
def get_version() -> str:
    """获取版本信息"""
    return f"Nalin {__version__}"


# 文档
"""
Nalin Multi-User System - 完整使用指南

基础使用:
---------
from aworld.examples.nalin_chatbot import NalinOrchestrator

# 创建协调器
orchestrator = NalinOrchestrator("nalin.db")

# 创建用户
orchestrator.profile_manager.create_user(
    user_id="user_001",
    name="John"
)

# 处理消息
result = orchestrator.process_message(
    user_id="user_001",
    message="Hello!"
)

print(result['response'])


多用户示例:
----------
# 批量处理消息
batch = [
    {'user_id': 'user_001', 'message': 'Hi!'},
    {'user_id': 'user_002', 'message': 'Hello!'}
]

results = orchestrator.bulk_process_messages(batch)


分析和管理:
-----------
# 获取用户总结
summary = orchestrator.get_user_summary("user_001")

# 获取对话分析
analytics = orchestrator.get_conversation_analytics("user_001")

# 列出所有用户
users = orchestrator.list_all_users_with_stats()

# 导出档案
orchestrator.export_all_profiles("export.json")


详见 MULTI_USER_SYSTEM_GUIDE.md 和 nalin_demo.py
"""

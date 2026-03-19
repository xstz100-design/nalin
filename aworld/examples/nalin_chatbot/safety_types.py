"""
安全风控管道 - 核心数据结构 - Core Data Structures
定义枚举、数据类和基础配置
"""

from enum import Enum, IntEnum
from dataclasses import dataclass
from typing import List


class RiskLevel(IntEnum):
    """风险等级"""
    SAFE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class IntentType(Enum):
    """意图类型"""
    GREETING = "greeting"
    INFORMATION_SEEKING = "info_seek"
    PERSONAL_SHARING = "personal_share"
    BUSINESS_DISCUSSION = "business"
    EMOTIONAL_SUPPORT = "support"
    ROMANCE = "romance"
    SUSPICIOUS = "suspicious"
    SPAM = "spam"


@dataclass
class ControlCheckResult:
    """检查结果"""
    stage_name: str
    passed: bool
    risk_level: RiskLevel
    issues: List[str]
    recommendations: List[str]
    confidence: float

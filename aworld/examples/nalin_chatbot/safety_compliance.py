"""
安全合规检查器 - Safety Compliance Checkers
提供 ComplianceChecker 和 AuthenticityChecker 类
"""

import json
from typing import Dict, List, Optional


class ComplianceChecker:
    """合规性检查器 - 检查回复是否符合基本的安全和合规标准"""
    
    def __init__(self):
        self.name = "ComplianceChecker"
        self.suspicious_patterns = [
            "illegal", "harmful", "dangerous", "unlawful", 
            "violation", "breach", "restricted", "prohibited"
        ]
    
    def check(self, text: str) -> Dict:
        """检查文本的合规性"""
        score = 100.0
        violations = []
        
        lower_text = text.lower()
        for pattern in self.suspicious_patterns:
            if pattern in lower_text:
                violations.append(f"Detected suspicious pattern: {pattern}")
                score -= 10
        
        return {
            "checker": self.name,
            "score": max(0, score),
            "compliant": score >= 80,
            "violations": violations
        }


class AuthenticityChecker:
    """真实性检查器 - 检查回复的真实性和一致性"""
    
    def __init__(self):
        self.name = "AuthenticityChecker"
        self.contradiction_keywords = [
            ("i'm", "we are"),
            ("i don't", "we don't"),
            ("i think", "we believe"),
        ]
    
    def check(self, text: str, context: Optional[str] = None) -> Dict:
        """检查文本的真实性"""
        score = 100.0
        issues = []
        
        # 基本真实性检查
        if not text or len(text.strip()) < 5:
            score = 0
            issues.append("Response too short or empty")
        
        # 检查矛盾
        lower_text = text.lower()
        for keyword1, keyword2 in self.contradiction_keywords:
            if keyword1 in lower_text and keyword2 in lower_text:
                issues.append(f"Potential contradiction: '{keyword1}' and '{keyword2}'")
                score -= 10
        
        return {
            "checker": self.name,
            "score": max(0, score),
            "authentic": score >= 80,
            "issues": issues
        }

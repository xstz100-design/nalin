# coding: utf-8
# -*- coding: utf-8 -*-
"""
Nalin Chatbot Core Integration Module
Integrates logging, scoring, workflow, profile management and all functions to avoid duplicate code
Provides unified interface and rich logging capabilities

Core Features:
  1. Enhanced Logging System - Flow tracking, performance analysis, error chain
  2. Dynamic Scoring System - Multi-dimensional scoring, context awareness, user learning
  3. Conversation Flow Management - State tracking, decision logging, quality feedback
  4. User Profile Management - Personalized learning, trust tracking, preference learning
"""

import logging
import json
import sys
import io
import time
import asyncio
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path
from enum import Enum
import threading
import re


# UTF-8 encoding configuration
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


# ==================== Logging System ====================

class LogLevel(Enum):
    """Log levels"""
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR
    CRITICAL = logging.CRITICAL


class LogType(Enum):
    """Log type classification"""
    SYSTEM = "SYSTEM"           # System level log
    FLOW = "FLOW"               # Conversation flow log
    QUALITY = "QUALITY"         # Quality scoring log
    PROFILE = "PROFILE"         # User profile log
    PERFORMANCE = "PERFORMANCE" # Performance metrics log
    SAFETY = "SAFETY"           # Safety check log
    MEMORY = "MEMORY"           # Memory operation log
    ERROR = "ERROR"             # Error chain log
    DEBUG = "DEBUG"             # Debug info log


@dataclass
class LogRecord:
    """Log record data structure"""
    timestamp: str
    log_type: str
    level: str
    message: str
    user_id: Optional[str] = None
    component: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)
    duration_ms: Optional[float] = None
    error: Optional[str] = None
    error_chain: Optional[List[str]] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp,
            'type': self.log_type,
            'level': self.level,
            'message': self.message,
            'user_id': self.user_id,
            'component': self.component,
            'details': self.details,
            'duration_ms': self.duration_ms,
            'error': self.error,
            'error_chain': self.error_chain,
        }


class EnhancedLogger:
    """Enhanced logging system - Supports multi-dimensional logging, flow tracking, performance analysis"""
    
    def __init__(self, log_dir: str = "nalin_logs", level: LogLevel = LogLevel.INFO):
        """Initialize logging system"""
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.level = level
        self.logger = logging.getLogger('nalin_core')
        self.logger.setLevel(level.value)
        
        # Log file configuration
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.log_files = {
            'main': self.log_dir / f"nalin_core_{timestamp}.log",
            'flow': self.log_dir / f"flow_{timestamp}.log",
            'quality': self.log_dir / f"quality_{timestamp}.log",
            'performance': self.log_dir / f"performance_{timestamp}.log",
            'errors': self.log_dir / f"errors_{timestamp}.log",
            'json_logs': self.log_dir / f"events_{timestamp}.jsonl",
        }
        
        # Formatter
        self.formatter = logging.Formatter(
            '%(asctime)s - [%(levelname)-8s] - %(name)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        self._setup_handlers()
        
        # Performance tracking
        self.timers: Dict[str, float] = {}
        self.metrics: Dict[str, List[float]] = {}
        self.error_chain: List[str] = []
        self.flow_stack: List[Dict] = []  # Flow stack for tracking nested calls
        
        # Thread safety
        self._lock = threading.Lock()
    
    def _setup_handlers(self):
        """Set up log handlers"""
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.level.value)
        console_handler.setFormatter(self.formatter)
        self.logger.addHandler(console_handler)
        
        # File handler
        file_handler = logging.FileHandler(self.log_files['main'], encoding='utf-8')
        file_handler.setLevel(self.level.value)
        file_handler.setFormatter(self.formatter)
        self.logger.addHandler(file_handler)
    
    def log(self, message: str, log_type: LogType = LogType.SYSTEM, 
            level: LogLevel = LogLevel.INFO, **details):
        """Unified logging interface"""
        with self._lock:
            record = LogRecord(
                timestamp=datetime.now().isoformat(),
                log_type=log_type.value,
                level=level.name,
                message=message,
                details=details,
            )
            
            # Log to console and file
            if level == LogLevel.DEBUG:
                self.logger.debug(f"[{log_type.value}] {message}")
            elif level == LogLevel.INFO:
                self.logger.info(f"[{log_type.value}] {message}")
            elif level == LogLevel.WARNING:
                self.logger.warning(f"[{log_type.value}] {message}")
            elif level == LogLevel.ERROR:
                self.logger.error(f"[{log_type.value}] {message}")
            else:
                self.logger.critical(f"[{log_type.value}] {message}")
            
            # JSON format log
            self._write_json_log(record)
    
    def _write_json_log(self, record: LogRecord):
        """Write JSON format log"""
        try:
            with open(self.log_files['json_logs'], 'a', encoding='utf-8') as f:
                json.dump(record.to_dict(), f, ensure_ascii=False)
                f.write('\n')
        except Exception as e:
            self.logger.error(f"Failed to write JSON log: {e}")
    
    def start_timer(self, timer_name: str):
        """Start timer"""
        with self._lock:
            self.timers[timer_name] = time.time()
            self.log(f"Timer started: {timer_name}", LogType.PERFORMANCE)
    
    def end_timer(self, timer_name: str) -> float:
        """End timer and return elapsed time (milliseconds)"""
        with self._lock:
            if timer_name not in self.timers:
                self.log(f"Timer not found: {timer_name}", LogType.ERROR)
                return 0.0
            
            elapsed = (time.time() - self.timers[timer_name]) * 1000
            del self.timers[timer_name]
            
            # Record performance metrics
            if timer_name not in self.metrics:
                self.metrics[timer_name] = []
            self.metrics[timer_name].append(elapsed)
            
            self.log(
                f"Timer ended: {timer_name}",
                LogType.PERFORMANCE,
                duration_ms=elapsed
            )
            return elapsed
    
    def log_flow(self, step: str, user_id: str, component: str, 
                 input_data: Any = None, output_data: Any = None):
        """Log conversation flow"""
        flow_info = {
            'step': step,
            'user_id': user_id,
            'component': component,
            'input': str(input_data)[:100] if input_data else None,
            'output': str(output_data)[:100] if output_data else None,
        }
        
        self.log(
            f"Flow [{component}] {step} for user {user_id}",
            LogType.FLOW,
            **flow_info
        )
        
        # Add to flow stack
        with self._lock:
            self.flow_stack.append({
                'timestamp': datetime.now().isoformat(),
                **flow_info
            })
    
    def log_quality_score(self, user_id: str, message: str, response: str,
                         scores: Dict[str, float], overall: float):
        """Log quality score"""
        quality_info = {
            'user_id': user_id,
            'message_preview': message[:50],
            'response_preview': response[:50],
            'overall_score': overall,
            **scores
        }
        
        self.log(
            f"Quality score for user {user_id}: {overall:.2f}/10",
            LogType.QUALITY,
            **quality_info
        )
    
    def log_error_chain(self, error: Exception, context: str = ""):
        """Log error chain for issue tracking"""
        with self._lock:
            error_info = {
                'error_type': type(error).__name__,
                'error_message': str(error),
                'context': context,
                'traceback': error.__traceback__,
            }
            
            self.log(
                f"Error: {context} - {type(error).__name__}: {str(error)}",
                LogType.ERROR,
                error=str(error)
            )
            
            self.error_chain.append(f"{datetime.now().isoformat()}: {context}")
    
    def get_flow_summary(self, user_id: str) -> Dict:
        """Get conversation flow summary"""
        with self._lock:
            user_flows = [f for f in self.flow_stack if f.get('user_id') == user_id]
            return {
                'user_id': user_id,
                'flow_count': len(user_flows),
                'flows': user_flows[-10:],  # Last 10 flows
            }
    
    def get_performance_stats(self) -> Dict:
        """Get performance statistics"""
        with self._lock:
            stats = {}
            for timer_name, times in self.metrics.items():
                if times:
                    stats[timer_name] = {
                        'count': len(times),
                        'avg_ms': sum(times) / len(times),
                        'min_ms': min(times),
                        'max_ms': max(times),
                    }
            return stats


# ==================== Scoring System ====================

@dataclass
class QualityScore:
    """Multi-dimensional quality score"""
    relevance: float              # Relevance (0-10)
    coherence: float              # Logical coherence (0-10)
    length_appropriate: float      # Length appropriateness (0-10)
    grammar: float                # Grammar correctness (0-10)
    context_awareness: float      # Context awareness (0-10)
    persona_consistency: float    # Persona consistency (0-10)
    user_name_usage: float        # User name usage (0-10)
    emotion_markers: float        # Emoji/emotion marker usage (0-10)
    consistency_with_profile: float = 8.0  # Profile consistency (0-10)
    
    # Dynamic weights (learned from conversation history)
    weights: Dict[str, float] = field(default_factory=lambda: {
        'relevance': 0.30,
        'coherence': 0.15,
        'length': 0.15,
        'grammar': 0.10,
        'context': 0.15,
        'persona': 0.10,
        'name_usage': 0.05,
        'consistency': 0.00,
    })
    
    @property
    def overall_score(self) -> float:
        """Calculate overall score"""
        scores = {
            'relevance': self.relevance,
            'coherence': self.coherence,
            'length': self.length_appropriate,
            'grammar': self.grammar,
            'context': self.context_awareness,
            'persona': self.persona_consistency,
            'name_usage': self.user_name_usage,
            'consistency': self.consistency_with_profile,
        }
        
        total = sum(scores[k] * self.weights.get(k, 0) for k in scores)
        return total
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'relevance': self.relevance,
            'coherence': self.coherence,
            'length': self.length_appropriate,
            'grammar': self.grammar,
            'context': self.context_awareness,
            'persona': self.persona_consistency,
            'name_usage': self.user_name_usage,
            'emotion': self.emotion_markers,
            'consistency': self.consistency_with_profile,
            'overall': self.overall_score,
        }


class DynamicScoringSystem:
    """Dynamic scoring system - Learns weights from conversation history"""
    
    def __init__(self, logger: EnhancedLogger):
        """Initialize scoring system"""
        self.logger = logger
        self.user_score_history: Dict[str, List[float]] = {}
        self.dimension_weights: Dict[str, Dict[str, float]] = {}
    
    def calculate_score(self, user_msg: str, bot_response: str, 
                       user_name: str = None, user_id: str = None) -> QualityScore:
        """Calculate quality score"""
        self.logger.start_timer(f"score_calc_{user_id}")
        
        try:
            score = QualityScore(
                relevance=self._check_relevance(user_msg, bot_response),
                coherence=self._check_coherence(bot_response),
                length_appropriate=self._check_length(user_msg, bot_response),
                grammar=self._check_grammar(bot_response),
                context_awareness=self._check_context(user_msg, bot_response, user_name),
                persona_consistency=self._check_persona(bot_response),
                user_name_usage=self._check_name_usage(bot_response, user_name),
                emotion_markers=self._check_emotions(bot_response),
            )
            
            # Apply user-specific weights (if learned data exists)
            if user_id in self.dimension_weights:
                score.weights = self.dimension_weights[user_id]
            
            # Record score
            if user_id:
                if user_id not in self.user_score_history:
                    self.user_score_history[user_id] = []
                self.user_score_history[user_id].append(score.overall_score)
            
            duration = self.logger.end_timer(f"score_calc_{user_id}")
            self.logger.log_quality_score(user_id, user_msg, bot_response,
                                        score.to_dict(), score.overall_score)
            
            return score
        
        except Exception as e:
            self.logger.log_error_chain(e, "Score calculation failed")
            raise
    
    def _check_relevance(self, user_msg: str, bot_response: str) -> float:
        """Check relevance - Key improvement"""
        user_lower = user_msg.lower()
        response_lower = bot_response.lower()
        
        # Question type recognition
        patterns = {
            'name': r'(what.*name|who.*you|your name|call)',
            'business': r'(what.*do|business|work|sell)',
            'location': r'(where.*from|location|city|country)',
            'greeting': r'(hello|hi|hey)',
            'time': r'(what.*time|current|now)',
            'memory': r'(remember|know)',
        }
        
        qtype = None
        for ptype, pattern in patterns.items():
            if re.search(pattern, user_lower):
                qtype = ptype
                break
        
        # Relevance check based on question type
        if qtype == 'name':
            return 9.0 if any(w in response_lower for w in ['name', 'call', 'nalin']) else 2.0
        elif qtype == 'business':
            return 8.5 if any(w in response_lower for w in ['business', 'sell', 'work']) else 3.0
        elif qtype == 'location':
            return 9.0 if any(w in response_lower for w in ['bangkok', 'thailand', 'location']) else 2.0
        elif qtype == 'greeting':
            return 9.0 if any(w in response_lower for w in ['hi', 'hello', 'hey', 'nice']) else 6.0
        elif qtype == 'time':
            # Time question - Check if response contains time information
            time_indicators = ['pm', 'am', ':', 'o\'clock', 'currently', 'now', 'morning', 'afternoon', 'evening', 'night', '2025']
            if any(w in response_lower for w in time_indicators) or any(c.isdigit() for c in response_lower):
                return 9.0
            else:
                return 2.0  # Did not answer with time information
        elif qtype == 'memory':
            return 8.5 if any(w in response_lower for w in ['yes', 'no', "don't", 'know']) else 2.0
        
        # Default word matching
        user_words = set(user_lower.split())
        response_words = set(response_lower.split())
        overlap = len(user_words & response_words)
        return min(10.0, 5.0 + overlap * 0.5)
    
    def _check_coherence(self, bot_response: str) -> float:
        """Check logical coherence"""
        # Check sentence length, punctuation, fluency
        sentences = [s.strip() for s in bot_response.split('.') if s.strip()]
        if not sentences:
            return 6.0
        
        avg_len = sum(len(s.split()) for s in sentences) / len(sentences)
        
        # Ideal sentence length: 8-15 words
        if 8 <= avg_len <= 15:
            return 9.0
        elif 5 <= avg_len < 8 or 15 < avg_len <= 25:
            return 7.5
        else:
            return 5.0
    
    def _check_length(self, user_msg: str, bot_response: str) -> float:
        """Check length appropriateness"""
        response_len = len(bot_response.split())
        
        # Target: 10-15 words
        if 10 <= response_len <= 15:
            return 10.0
        elif 8 <= response_len <= 20:
            return 8.0
        elif 5 <= response_len < 8 or 20 < response_len <= 30:
            return 6.0
        else:
            return 3.0
    
    def _check_grammar(self, bot_response: str) -> float:
        """Check grammar"""
        # Simple grammar check
        issues = 0
        
        # Check capitalization
        if bot_response and bot_response[0].islower():
            issues += 1
        
        # Check ending punctuation
        if not bot_response.endswith(('.', '!', '?')):
            issues += 1
        
        # Check consecutive spaces
        if '  ' in bot_response:
            issues += 1
        
        return max(5.0, 10.0 - issues * 1.5)
    
    def _check_context(self, user_msg: str, bot_response: str, user_name: str = None) -> float:
        """Check context awareness"""
        # Check if user is mentioned or background is referenced
        context_score = 7.0
        
        if user_name and user_name.lower() in bot_response.lower():
            context_score += 1.5
        
        # Check for relevant detailed information
        if len(bot_response.split()) > 8:
            context_score += 0.5
        
        return min(10.0, context_score)
    
    def _check_persona(self, bot_response: str) -> float:
        """Check persona consistency"""
        # Nalin is a friendly, warm, professional persona
        positive_words = ['great', 'nice', 'happy', 'help', 'love', 'wonderful', 'excellent']
        
        score = 7.0
        for word in positive_words:
            if word in bot_response.lower():
                score += 0.5
        
        return min(10.0, score)
    
    def _check_name_usage(self, bot_response: str, user_name: str = None) -> float:
        """Check user name usage"""
        if not user_name:
            return 7.0
        
        if user_name.lower() in bot_response.lower():
            return 10.0
        else:
            return 6.0
    
    def _check_emotions(self, bot_response: str) -> float:
        """Check emotional expression"""
        # Check emojis, exclamation marks, etc.
        emotion_markers = ['!', '😊', '❤', '👍', ':)', '✨', '💬', 'love', 'great', 'wonderful']
        
        score = 6.0
        for marker in emotion_markers:
            if marker in bot_response:
                score += 0.5
        
        return min(10.0, score)
    
    def update_weights_from_feedback(self, user_id: str, feedback: Dict[str, float]):
        """Update weights from feedback"""
        if user_id not in self.dimension_weights:
            self.dimension_weights[user_id] = QualityScore().weights.copy()
        
        # Simple weight adjustment
        total_feedback = sum(feedback.values())
        if total_feedback > 0:
            for dim in feedback:
                self.dimension_weights[user_id][dim] = feedback[dim] / total_feedback


# ==================== User Profile System ====================

@dataclass
class UserProfile:
    """User profile - Supports personalization and learning"""
    user_id: str
    name: Optional[str] = None
    location: Optional[str] = None
    business: Optional[str] = None
    interests: Dict[str, bool] = field(default_factory=dict)
    trust_level: float = 0.5  # 0-1
    interaction_count: int = 0
    last_interaction: Optional[str] = None
    preferences: Dict[str, Any] = field(default_factory=dict)
    response_preferences: Dict[str, float] = field(default_factory=lambda: {
        'length': 12,  # Preferred word count
        'warmth': 0.7,  # Warmth level
        'formality': 0.5,  # Formality level
    })
    
    def update_from_interaction(self, interaction_data: Dict):
        """Update profile from interaction data"""
        if 'name' in interaction_data:
            self.name = interaction_data['name']
        if 'location' in interaction_data:
            self.location = interaction_data['location']
        if 'business' in interaction_data:
            self.business = interaction_data['business']
        
        self.interaction_count += 1
        self.last_interaction = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)


# ==================== Unified API ====================

class NalinCore:
    """Nalin unified core interface"""
    
    def __init__(self, log_dir: str = "nalin_logs"):
        """Initialize core system"""
        self.logger = EnhancedLogger(log_dir=log_dir)
        self.scoring_system = DynamicScoringSystem(self.logger)
        self.user_profiles: Dict[str, UserProfile] = {}
        
        self.logger.log(
            "Nalin Core System initialized",
            LogType.SYSTEM,
            log_dir=log_dir
        )
    
    def process_message(self, user_id: str, user_message: str, 
                       bot_response: str) -> Dict:
        """Process message and calculate score"""
        # Log flow
        self.logger.log_flow(
            'process_start', user_id, 'MessageProcessor',
            input_data=user_message
        )
        
        try:
            # Get or create user profile
            if user_id not in self.user_profiles:
                self.user_profiles[user_id] = UserProfile(user_id=user_id)
            
            profile = self.user_profiles[user_id]
            
            # Calculate score
            score = self.scoring_system.calculate_score(
                user_message, bot_response, profile.name, user_id
            )
            
            # Log flow
            self.logger.log_flow(
                'process_end', user_id, 'MessageProcessor',
                output_data=score.overall_score
            )
            
            return {
                'user_id': user_id,
                'score': score.to_dict(),
                'overall': score.overall_score,
                'pass': score.overall_score >= 8.0,
            }
        
        except Exception as e:
            self.logger.log_error_chain(e, f"Process message for user {user_id}")
            raise
    
    def get_user_stats(self, user_id: str) -> Dict:
        """Get user statistics"""
        return {
            'flow_summary': self.logger.get_flow_summary(user_id),
            'score_history': self.scoring_system.user_score_history.get(user_id, []),
            'performance_stats': self.logger.get_performance_stats(),
        }


# Global instance
_nalin_core = None


def get_nalin_core(log_dir: str = "nalin_logs") -> NalinCore:
    """Get global core system instance"""
    global _nalin_core
    if _nalin_core is None:
        _nalin_core = NalinCore(log_dir=log_dir)
    return _nalin_core


if __name__ == "__main__":
    # Demo usage
    core = get_nalin_core()
    
    # Test message processing
    result = core.process_message(
        user_id="user_001",
        user_message="Hi, what is your name?",
        bot_response="I'm Nalin, nice to meet you!"
    )
    
    print(f"\nQuality Score Results:")
    print(json.dumps(result['score'], indent=2, ensure_ascii=False))
    print(f"\nOverall Score: {result['overall']:.2f}/10 - {'Pass' if result['pass'] else 'Fail'}")

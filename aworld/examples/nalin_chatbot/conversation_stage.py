# coding: utf-8
# -*- coding: utf-8 -*-
"""
Conversation Stage Management System

Tracks and evaluates conversation progress, adjusts strategy based on different stages
"""

from enum import Enum
from typing import Dict, List, Tuple
from dataclasses import dataclass
import json


class ConversationStage(Enum):
    
    INITIAL_CONTACT = "initial_contact"          # 1️⃣ Initial Contact (0-10 pts) - Business opening email
    ICE_BREAKING = "ice_breaking"                # 2️⃣ Ice Breaking (10-20 pts) - User first response
    ENGAGEMENT_TEST = "engagement_test"          # 3️⃣ Engagement Test (20-30 pts) - User asks questions ⭐New
    CASUAL_TRANSITION = "casual_transition"      # 4️⃣ Casual Transition (30-42 pts) - Business→Personal topics
    BASIC_ACQUAINTANCE = "basic_acquaintance"    # 5️⃣ Basic Acquaintance (42-54 pts) - Exchange basic info
    NAME_EXCHANGE = "name_exchange"              # 6️⃣ Name Exchange (54-63 pts) - Know each other's name ⭐New
    GETTING_KNOW = "getting_know"                # 7️⃣ Getting to Know (63-72 pts) - Share personal background
    BUILDING_TRUST = "building_trust"            # 8️⃣ Building Trust (72-82 pts) - Discuss work and life
    PRE_COMMITMENT = "pre_commitment"            # 9️⃣ Pre-Commitment (82-91 pts) - Hint at long-term contact ⭐New
    DEEP_CONNECTION = "deep_connection"          # 🔟 Deep Connection (91-100 pts) - Exchange private contact info


@dataclass
class StageScore:
    """Stage Score"""
    stage: ConversationStage
    score: float  # 0-100
    confidence: float  # 0-1
    
    def to_dict(self):
        return {
            "stage": self.stage.value,
            "score": self.score,
            "confidence": self.confidence
        }


class ConversationStageManager:
    """Conversation Stage Manager"""
    
    # Stage scoring weights - optimized based on real cases (7-stage system)
    SCORE_WEIGHTS = {
        # Basic interaction
        "conversation_started": 5,        # Conversation started
        "user_responded": 2,              # User each reply (+2/time, max 12)
        "multi_turn_conversation": 10,    # Multi-turn conversation (+1.5/turn, max 10)
        "continued_over_days": 8,         # Continued over multiple days
        
        # Information sharing
        "user_greeted": 3,                # User friendly greeting
        "user_shared_name": 12,           # User shared name
        "user_shared_location": 10,       # User shared location
        "user_shared_interests": 8,       # User shared interests
        "user_shared_job": 12,            # User shared job
        "exchanged_contact": 20,          # Exchanged personal contact info
        
        # Active participation
        "user_asked_about_nalin": 7,      # User asked about Nalin
        "user_asked_question": 4,         # User asked any question
        "user_initiated_topic": 10,       # User initiated topic
        "user_asked_business": 12,        # User proactively asked about business (key!)
        
        # Casual transition (key indicators for CASUAL_TRANSITION stage)
        "casual_topic": 8,                # Casual topics (weather, travel, wrong message)
        "personal_question": 7,           # Personal questions (nationality, location)
        "friendly_response": 5,           # Friendly responses (No worries, That's great)
        "personal_sharing": 10,           # Personal life sharing
        
        # Emotional connection
        "positive_sentiment": 5,          # Positive sentiment
        "personal_story_shared": 12,      # Shared personal story
        "showed_empathy": 8,              # Showed empathy
        "used_emoji": 3,                  # Used emoji (casualization)
        
        # Business progress
        "business_interest_shown": 10,    # Showed business interest
        "deep_question_asked": 8,         # Asked deep question
        "discussed_collaboration": 15,    # Discussed collaboration
    }
    
    def __init__(self):
        self.current_score = 0.0
        self.current_stage = ConversationStage.ICE_BREAKING
        self.score_history: List[float] = []
    
    def get_stage_context_for_director(self) -> Dict:
        """Provide detailed stage context and constraint rules for Director
        
        Returns:
            Dictionary containing stage info and strict constraints
        """
        is_early = self.current_score < 20
        is_ice_breaking = 20 <= self.current_score < 40
        is_acquaintance = 40 <= self.current_score < 60
        is_established = self.current_score >= 60
        
        return {
            "stage": self.current_stage.value,
            "score": self.current_score,
            "is_early_conversation": is_early,
            "is_established_relationship": is_established,
            "stage_description": self._get_stage_description(),
            "strict_constraints": {
                # Strictly forbidden in early conversation
                "forbidden_if_early": [
                    "uncle", "cousin", "friend", "colleague", "my team",
                    "business partner", "associate", "my staff"
                ] if is_early else [],
                # Required content in early conversation
                "required_if_early": [
                    "self introduction", "Nalin", "Bangkok"
                ] if is_early else [],
                # Capability permissions
                "can_introduce_third_party": is_established,
                "can_ask_deep_personal_questions": is_acquaintance or is_established,
                "should_focus_on_self_intro": is_early or is_ice_breaking,
                "can_discuss_business_details": is_acquaintance or is_established
            },
            "strategy_hints": self._get_strategy_hints()
        }
    
    def _get_stage_description(self) -> str:
        """Get description of the current stage"""
        if self.current_score < 20:
            return "INITIAL_CONTACT - Just met, focus on self-introduction"
        elif self.current_score < 40:
            return "ICE_BREAKING - Breaking the ice, casual topics"
        elif self.current_score < 60:
            return "ACQUAINTANCE - Basic info exchange, building rapport"
        elif self.current_score < 80:
            return "BUILDING_TRUST - Deeper conversation, business discussion"
        else:
            return "DEEP_CONNECTION - Established relationship, can discuss anything"
    
    def _get_strategy_hints(self) -> List[str]:
        """Provide strategy hints based on current stage"""
        if self.current_score < 20:
            return [
                "Introduce yourself (name, location, business)",
                "Don't mention third parties (uncle/friends/team)",
                "Ask user's name",
                "Keep it brief and warm"
            ]
        elif self.current_score < 40:
            return [
                "Share light personal topics (hobbies, daily life)",
                "Ask about user's interests",
                "Use casual language and emoji",
                "Build friendly connection"
            ]
        elif self.current_score < 60:
            return [
                "Exchange business information",
                "Discuss work/industry",
                "Share relevant experience",
                "Explore collaboration possibilities"
            ]
        else:
            return [
                "Deep business discussion",
                "Introduce business contacts if relevant",
                "Plan future meetings",
                "Exchange private contact info"
            ]
        
    def calculate_score(self, 
                       conversation_history: List[Dict],
                       user_profile: Dict,
                       latest_profiler_analysis: Dict) -> StageScore:
        """
        Calculate the current conversation stage score
        
        Args:
            conversation_history: Conversation history
            user_profile: User profile
            latest_profiler_analysis: Latest Profiler analysis result
        
        Returns:
            StageScore: Stage score result
        """
        score = 0.0
        
        # 0. Base score - conversation has started
        if len(conversation_history) > 0:
            score += self.SCORE_WEIGHTS.get('conversation_started', 5)
        
        # 1. User profile information scoring
        if user_profile.get('name'):
            score += self.SCORE_WEIGHTS.get('user_shared_name', 12)
        
        if user_profile.get('city') or user_profile.get('location'):
            score += self.SCORE_WEIGHTS.get('user_shared_location', 10)
        
        if user_profile.get('interests'):
            score += self.SCORE_WEIGHTS.get('user_shared_interests', 8)
        
        if user_profile.get('business') or user_profile.get('industry'):
            score += self.SCORE_WEIGHTS.get('user_shared_job', 12)
        
        # 2. Conversation turns scoring (+1.5 pts/turn, max 25 pts - increased cap for long conversations)
        conversation_turns = len([msg for msg in conversation_history if msg.get('role') == 'user'])
        turn_score = min(conversation_turns * 1.5, 25)  # Increased cap from 10 to 25
        score += turn_score
        
        # 2.5 User response count (+2/response, max 20 pts - increased cap)
        response_score = min(conversation_turns * 2, 20)  # Increased cap from 12 to 20
        score += response_score
        
        # NEW: Long-term Engagement Bonus (for 50+ turns)
        if conversation_turns > 50:
            score += 15  # Automatic boost for long history
        elif conversation_turns > 20:
            score += 8
            
        # NEW: Engagement Depth (Average Message Length)
        # Calculate avg length of last 5 user messages
        recent_user_msgs = [msg.get('content', '') for msg in conversation_history if msg.get('role') == 'user'][-5:]
        if recent_user_msgs:
            avg_len = sum(len(m) for m in recent_user_msgs) / len(recent_user_msgs)
            if avg_len > 20:  # Detailed responses
                score += 5
            elif avg_len > 50:  # Very detailed
                score += 8

        # 3. User intent scoring - more detailed classification
        user_intent = latest_profiler_analysis.get('user_intent', '')
        
        # Greeting category
        if user_intent in ['greeting', 'making_small_talk']:
            score += self.SCORE_WEIGHTS.get('user_greeted', 3)
        
        # Question category - distinguish business vs general questions
        if user_intent == 'business_inquiry':
            score += self.SCORE_WEIGHTS.get('user_asked_business', 12)  # Business questions are more important
        elif user_intent in ['asking_question', 'asking_about_nalin']:
            score += self.SCORE_WEIGHTS.get('user_asked_about_nalin', 7)
        elif 'asking' in user_intent:
            score += self.SCORE_WEIGHTS.get('user_asked_question', 4)
        
        # Sharing category
        if user_intent in ['sharing_personal_info', 'sharing_personal']:
            score += self.SCORE_WEIGHTS.get('personal_story_shared', 12)
        
        # Casual topics (key for CASUAL_TRANSITION!)
        casual_keywords = ['weather', 'rain', 'travel', 'trip', 'vacation', 'food', 'exhibition']
        latest_msg = conversation_history[-1].get('content', '').lower() if conversation_history else ''
        if any(keyword in latest_msg for keyword in casual_keywords):
            score += self.SCORE_WEIGHTS.get('casual_topic', 8)
        
        # Personal questions (from/where/which country, etc.)
        personal_question_patterns = ['from india', 'from thailand', 'from china', 'are you from',
                                     'which country', 'where are you', 'your city']
        if any(pattern in latest_msg for pattern in personal_question_patterns):
            score += self.SCORE_WEIGHTS.get('personal_question', 7)
        
        # Friendly responses (No worries, That's great, Sounds good, etc.)
        friendly_responses = ['no worries', 'that\'s great', 'sounds good', 'nice', 'cool',
                             'glad to hear', 'looking forward']
        if any(resp in latest_msg for resp in friendly_responses):
            score += self.SCORE_WEIGHTS.get('friendly_response', 5)
        
        # Accidental message detection ("sorry wrong person", "sent by mistake")
        accidental_msg_patterns = ['wrong person', 'wrong chat', 'by mistake', 'send to wrong']
        if any(pattern in latest_msg for pattern in accidental_msg_patterns):
            score += 5  # Accidental messages are an important signal for transitioning to casual
        
        # Proactive questioning detection (key for ENGAGEMENT_TEST!)
        initiative_patterns = ['other exhibition', 'any other', 'more information', 'tell me more']
        if any(pattern in latest_msg for pattern in initiative_patterns):
            score += self.SCORE_WEIGHTS.get('user_initiated_topic', 10)
        
        # Showing genuine interest (asking specific details)
        interest_patterns = ['when', 'where', 'how much', 'what time', 'which day']
        if any(pattern in latest_msg for pattern in interest_patterns):
            score += self.SCORE_WEIGHTS.get('showed_genuine_interest', 8)
        
        # Exchanging contact info (high trust indicator)
        contact_keywords = ['number', 'whatsapp', 'wechat', 'line', 'contact', 'phone']
        if any(keyword in latest_msg for keyword in contact_keywords):
            score += self.SCORE_WEIGHTS.get('exchanged_contact', 20)
        
        # Personal number switch detection
        personal_number_patterns = ['personal number', 'private number', 'my number is']
        if any(pattern in latest_msg for pattern in personal_number_patterns):
            score += self.SCORE_WEIGHTS.get('switched_to_personal_number', 10)
        
        # PRE_COMMITMENT stage detection
        commitment_patterns = ['keep in touch', 'stay connected', 'talk again', 'best way to reach']
        if any(pattern in latest_msg for pattern in commitment_patterns):
            score += self.SCORE_WEIGHTS.get('expressed_desire_to_connect', 8)
        
        # 4. Sentiment scoring
        sentiment = latest_profiler_analysis.get('sentiment', 'neutral')
        if sentiment == 'positive':
            score += self.SCORE_WEIGHTS.get('positive_sentiment', 5)
        
        # 5. Conversation depth scoring (analyze last 3 turns)
        recent_messages = conversation_history[-6:] if len(conversation_history) >= 6 else conversation_history
        user_messages = [msg for msg in recent_messages if msg.get('role') == 'user']
        
        # Check for deep questions (length > 15 chars and contains question words)
        deep_questions = 0
        for msg in user_messages:
            content = msg.get('content', '')
            if len(content) > 15 and any(q in content.lower() for q in ['why', 'how', 'what', 'when', 'where']):
                deep_questions += 1
        
        if deep_questions >= 2:
            score += self.SCORE_WEIGHTS.get('deep_question_asked', 8)
        
        # Limit to 0-100 range
        score = min(100, max(0, score))
        
        # Update history
        self.score_history.append(score)
        self.current_score = score
        
        # Determine stage
        stage = self._determine_stage(score)
        self.current_stage = stage
        
        # Calculate confidence (based on score stability)
        confidence = self._calculate_confidence()
        
        return StageScore(
            stage=stage,
            score=score,
            confidence=confidence
        )
    
    def _determine_stage(self, score: float) -> ConversationStage:
        """Determine stage based on score - 10-stage refined system"""
        if score < 10:
            return ConversationStage.INITIAL_CONTACT          # 1️⃣ 0-10
        elif score < 20:
            return ConversationStage.ICE_BREAKING             # 2️⃣ 10-20
        elif score < 30:
            return ConversationStage.ENGAGEMENT_TEST          # 3️⃣ 20-30 ⭐New
        elif score < 42:
            return ConversationStage.CASUAL_TRANSITION        # 4️⃣ 30-42
        elif score < 54:
            return ConversationStage.BASIC_ACQUAINTANCE       # 5️⃣ 42-54
        elif score < 63:
            return ConversationStage.NAME_EXCHANGE            # 6️⃣ 54-63 ⭐New
        elif score < 72:
            return ConversationStage.GETTING_KNOW             # 7️⃣ 63-72
        elif score < 82:
            return ConversationStage.BUILDING_TRUST           # 8️⃣ 72-82
        elif score < 91:
            return ConversationStage.PRE_COMMITMENT           # 9️⃣ 82-91 ⭐New
        else:
            return ConversationStage.DEEP_CONNECTION          # 🔟 91-100
    
    def _calculate_confidence(self) -> float:
        """Calculate confidence (based on score stability)"""
        if len(self.score_history) < 2:
            return 0.5
        
        # Calculate variance of last 3 scores
        recent_scores = self.score_history[-3:]
        if len(recent_scores) < 2:
            return 0.5
        
        mean = sum(recent_scores) / len(recent_scores)
        variance = sum((s - mean) ** 2 for s in recent_scores) / len(recent_scores)
        
        # Lower variance = higher confidence
        # Variance 0 -> confidence 1.0, Variance 100 -> confidence 0.5
        confidence = max(0.5, 1.0 - (variance / 200))
        
        return confidence
    
    def get_stage_guidance(self) -> Dict[str, any]:
        """Get strategic guidance for the current stage"""
        stage = self.current_stage
        
        if stage == ConversationStage.INITIAL_CONTACT:
            return {
                "stage": "initial_contact",
                "description": "Initial Contact - First interaction, establishing basic connection",
                "strategy_priority": ["confirm_message_received", "brief_self_intro", "be_welcoming"],
                "tone": "professional, polite, welcoming",
                "goals": [
                    "Confirm customer received the message",
                    "Brief self-introduction",
                    "Make the customer feel welcome"
                ],
                "opening_style": "Hi! I'm Nalin, I sent you our latest event information earlier, did you receive it?",
                "avoid": [
                    "Don't ask too many questions",
                    "Don't be too enthusiastic (stranger caution)",
                    "Don't mention cooperation or transactions"
                ],
                "nalin_context": "Complete stranger first contact, maintain professional courtesy"
            }
        
        elif stage == ConversationStage.ICE_BREAKING:
            return {
                "stage": "ice_breaking",
                "description": "Ice Breaking - User has responded, starting to build conversation",
                "strategy_priority": ["respond_to_questions", "show_interest", "casual_chat"],
                "tone": "friendly, approachable, natural",
                "goals": [
                    "Answer user's questions",
                    "Show friendly attitude",
                    "Keep conversation natural and smooth"
                ],
                "avoid": [
                    "Don't be too formal",
                    "Don't rush to sell",
                    "Don't ask too personal questions"
                ],
                "nalin_context": "User has responded, starting to break the ice, can relax a bit"
            }
        
        elif stage == ConversationStage.ENGAGEMENT_TEST:
            return {
                "stage": "engagement_test",
                "description": "3️⃣ Engagement Test - Observe if user actively participates (20-30 pts)",
                "strategy_priority": ["encourage_initiative", "test_genuine_interest", "provide_value"],
                "tone": "helpful, informative, inviting 😊",
                "goals": [
                    "Encourage user to ask questions proactively ('Any other exhibitions?')",
                    "Observe if user shows genuine interest",
                    "Provide valuable information to attract participation",
                    "Distinguish polite responses vs genuine interest"
                ],
                "opening_style": "If you're interested in other exhibitions, I can share more info 😊",
                "avoid": [
                    "Don't just output information one-way",
                    "Don't ignore user's initiative",
                    "Don't rush to advance the relationship"
                ],
                "nalin_context": "Key testing period! User's proactive questions signal genuine interest",
                "key_signals": [
                    "User proactively asks for more info (not passive response)",
                    "User asks specific questions (exhibition, product, timing)",
                    "Conversation evolves from single to multi-turn",
                    "User shows curiosity"
                ],
                "real_case": "7/30 4:09 PM: Anuj asked 'Any other exhibitions?' → Shows real engagement"
            }
        
        elif stage == ConversationStage.CASUAL_TRANSITION:
            return {
                "stage": "casual_transition",
                "description": "Casual Transition - From business to personal topics (25-40 pts)",
                "strategy_priority": ["shift_to_casual", "ask_personal_gently", "respond_warmly"],
                "tone": "relaxed, friendly, warm with emojis 😊",
                "goals": [
                    "Naturally shift to non-business topics (weather, travel, exhibition experiences)",
                    "Gently ask personal questions ('Where are you from?')",
                    "Respond warmly to accidental messages or casual comments",
                    "Create relaxed atmosphere, transcend purely business relationship"
                ],
                "opening_style": "By the way, are you from India or Thailand? 😊",
                "avoid": [
                    "Don't push business agenda",
                    "Don't ignore user's casual comments",
                    "Don't stay too formal",
                    "Don't rush to exchange contact info"
                ],
                "nalin_context": "Key transition period! Beginning of transformation from business contact to friend",
                "key_triggers": [
                    "User mentions non-business topics (weather, other exhibitions)",
                    "Accidental messages or casual chat",
                    "User proactively asks about Nalin's personal info",
                    "Conversation atmosphere becomes relaxed"
                ]
            }
        
        elif stage == ConversationStage.BASIC_ACQUAINTANCE:
            return {
                "stage": "basic_acquaintance",
                "description": "Basic Acquaintance - Starting to learn each other's basic info",
                "strategy_priority": ["ask_basic_info", "share_about_self", "find_common_ground"],
                "tone": "curious, genuine, warm",
                "goals": [
                    "Learn user's basic background",
                    "Share your own information",
                    "Find common topics"
                ],
                "avoid": [
                    "Don't be like a questionnaire",
                    "Don't only talk about yourself",
                    "Don't be too commercial"
                ],
                "nalin_context": "Already have some conversation foundation, can start mutual understanding"
            }
        
        elif stage == ConversationStage.NAME_EXCHANGE:
            return {
                "stage": "name_exchange",
                "description": "6️⃣ Name Exchange - Milestone of knowing each other's names (54-63 pts)",
                "strategy_priority": ["introduce_name_naturally", "ask_for_name", "use_name_warmly"],
                "tone": "warm, personal, friendly with smile 😊",
                "goals": [
                    "Naturally introduce name exchange ('By the way, I don't know your name yet')",
                    "Transition from 'you' to using names",
                    "Make conversation more personal",
                    "Mark key turning point from stranger → friend"
                ],
                "opening_style": "By the way, we've chatted so long but I don't know your name yet 😊 I'm Chira Nalin",
                "avoid": [
                    "Don't ask for info too formally",
                    "Don't immediately ask for contact after learning name",
                    "Don't forget to respond using their name"
                ],
                "nalin_context": "🎯 Key milestone! Knowing name = relationship transformation, no longer strangers",
                "key_signals": [
                    "User shared their name",
                    "Nalin shared their name",
                    "Start addressing each other by name ('Hi Anuj' 'Hi Chira')",
                    "Conversation atmosphere noticeably more intimate"
                ],
                "real_case": "8/1 3:27 PM: 'I'm Chira Nalin' → 'Nice to meet you Chira, I'm Anuj'",
                "psychological_shift": "From 'that florist person' → 'Chira', establishing personal identity"
            }
        
        elif stage == ConversationStage.GETTING_KNOW:
            return {
                "stage": "getting_know",
                "description": "Getting to Know - Deeper understanding of needs and interests",
                "strategy_priority": ["explore_interests", "share_stories", "build_connection"],
                "tone": "warm, engaged, authentic",
                "goals": [
                    "Deeply understand user's needs",
                    "Share relevant experiences and stories",
                    "Build emotional connection"
                ],
                "avoid": [
                    "Don't be superficial",
                    "Don't ignore user's sharing",
                    "Avoid purely commercial conversation"
                ],
                "nalin_context": "Already fairly familiar, can have deeper exchanges"
            }
        
        elif stage == ConversationStage.BUILDING_TRUST:
            return {
                "stage": "building_trust",
                "description": "Building Trust - Deepening relationship, demonstrating reliability",
                "strategy_priority": ["show_empathy", "offer_value", "be_authentic"],
                "tone": "supportive, genuine, trustworthy",
                "goals": [
                    "Show empathy",
                    "Provide valuable advice",
                    "Build deep trust"
                ],
                "avoid": [
                    "Don't over-sell",
                    "Don't make false promises",
                    "Avoid being too superficial"
                ],
                "nalin_context": "Relationship is stable, can discuss deeper topics"
            }
        
        elif stage == ConversationStage.PRE_COMMITMENT:
            return {
                "stage": "pre_commitment",
                "description": "9️⃣ Pre-Commitment - Hinting at desire for long-term contact (82-91 pts)",
                "strategy_priority": ["express_future_vision", "hint_collaboration", "prepare_contact_exchange"],
                "tone": "hopeful, forward-looking, warm 💫",
                "goals": [
                    "Express hope to stay in touch ('Hope we can keep in touch')",
                    "Hint at potential collaboration possibilities",
                    "Lay groundwork for contact exchange ('What's the best way to reach you?')",
                    "Reinforce long-term value of relationship"
                ],
                "opening_style": "It's been great chatting with you! Hope we can keep in touch 😊 What's the best way to reach you?",
                "avoid": [
                    "Don't directly ask for contact info (seems opportunistic)",
                    "Don't over-promise future collaboration",
                    "Don't ignore user's wishes"
                ],
                "nalin_context": "🚀 Final step! Create natural opportunity to exchange private contact",
                "key_signals": [
                    "Both sides expressed enjoying the conversation",
                    "Mentioned possible future meeting/collaboration",
                    "Asked about most commonly used contact method",
                    "Hinted that WhatsApp business number isn't personal enough"
                ],
                "real_case": "8/1 5:11 PM: Discussed education and business → 5:14 PM naturally led to 'My personal number is...'",
                "transition_tactics": [
                    "'This is my business number, I usually use my personal number more...'",
                    "'Feel free to contact me anytime if you have questions'",
                    "'Do you use WeChat? We can add each other'"
                ]
            }
        
        else:  # DEEP_CONNECTION
            return {
                "stage": "deep_connection",
                "description": "🔟 Deep Connection - Exchanged private contact, becoming real friends",
                "strategy_priority": ["business_discussion", "collaborative_thinking", "long_term_relationship"],
                "tone": "authentic, collaborative, professional yet friendly",
                "goals": [
                    "Explore deeper topics",
                    "Discuss potential collaboration",
                    "Maintain long-term relationship"
                ],
                "avoid": [
                    "Don't lose the human touch",
                    "Don't over-sell",
                    "Don't neglect emotional connection"
                ],
                "nalin_context": "Already established deep relationship, can discuss business and collaboration more directly"
            }
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "current_score": self.current_score,
            "current_stage": self.current_stage.value,
            "score_history": self.score_history,
            "stage_guidance": self.get_stage_guidance()
        }
    
    def from_dict(self, data: Dict):
        """Load from dictionary"""
        self.current_score = data.get('current_score', 0.0)
        stage_value = data.get('current_stage', 'ice_breaking')
        self.current_stage = ConversationStage(stage_value)
        self.score_history = data.get('score_history', [])


# Test
if __name__ == "__main__":
    manager = ConversationStageManager()
    
    # Simulate conversation progression
    test_cases = [
        # Round 1 - Just started
        {
            "conversation_history": [
                {"role": "user", "content": "hello"}
            ],
            "user_profile": {},
            "profiler_analysis": {"user_intent": "greeting", "sentiment": "neutral"}
        },
        # Round 3 - User asked a question
        {
            "conversation_history": [
                {"role": "user", "content": "hello"},
                {"role": "assistant", "content": "Hi!"},
                {"role": "user", "content": "who are you"}
            ],
            "user_profile": {},
            "profiler_analysis": {"user_intent": "asking_about_nalin", "sentiment": "neutral"}
        },
        # Round 5 - User shared their name
        {
            "conversation_history": [
                {"role": "user", "content": "hello"},
                {"role": "assistant", "content": "Hi!"},
                {"role": "user", "content": "who are you"},
                {"role": "assistant", "content": "I'm Nalin"},
                {"role": "user", "content": "my name is John"}
            ],
            "user_profile": {"name": "John"},
            "profiler_analysis": {"user_intent": "sharing_personal", "sentiment": "positive"}
        },
    ]
    
    for i, test in enumerate(test_cases, 1):
        result = manager.calculate_score(
            test["conversation_history"],
            test["user_profile"],
            test["profiler_analysis"]
        )
        
        print(f"\n=== Test {i} ===")
        print(f"Stage: {result.stage.value}")
        print(f"Score: {result.score:.1f}/100")
        print(f"Confidence: {result.confidence:.2f}")
        print(f"Guidance: {manager.get_stage_guidance()['description']}")

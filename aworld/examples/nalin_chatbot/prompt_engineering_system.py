# coding: utf-8
"""
Prompt Engineering System for Nalin Chatbot
完美提示工程系统 - 提升LLM回复质量的核心引擎

核心理念:
1. 结构化Prompt（Structure）- 清晰的角色、任务、约束
2. 上下文增强（Context）- 动态注入相关信息
3. Few-Shot示例（Examples）- 提供高质量参考
4. 链式思考（CoT）- 引导LLM逐步推理
5. 自我批评（Self-Critique）- 让LLM自我检查
6. 动态优化（Dynamic）- 根据对话质量调整
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import json
import re


# ==================== Prompt结构定义 ====================

class PromptSection(Enum):
    """Prompt的组成部分"""
    ROLE = "role"                      # 角色定义
    CONTEXT = "context"                # 上下文信息
    OBJECTIVE = "objective"            # 目标任务
    CONSTRAINTS = "constraints"        # 约束条件
    EXAMPLES = "examples"              # 示例展示
    REASONING = "reasoning"            # 推理步骤
    OUTPUT_FORMAT = "output_format"    # 输出格式
    QUALITY_CHECK = "quality_check"    # 质量检查


@dataclass
class PromptTemplate:
    """Prompt模板"""
    name: str
    role: str
    objective: str
    constraints: List[str] = field(default_factory=list)
    examples: List[Dict[str, str]] = field(default_factory=list)
    output_format: Optional[str] = None
    use_cot: bool = False  # Chain-of-Thought
    use_self_critique: bool = False  # 自我批评
    
    def build(self, **context) -> str:
        """构建完整的prompt"""
        sections = []
        
        # 1. 角色定义
        sections.append(f"# 🎭 Role Definition\n{self.role.strip()}")
        
        # 2. 上下文注入
        if context:
            context_str = self._format_context(context)
            sections.append(f"\n# 📊 Current Context\n{context_str}")
        
        # 3. 目标任务
        sections.append(f"\n# 🎯 Objective\n{self.objective.strip()}")
        
        # 4. 约束条件
        if self.constraints:
            constraints_str = "\n".join([f"- {c}" for c in self.constraints])
            sections.append(f"\n# ⚠️ Constraints\n{constraints_str}")
        
        # 5. Few-Shot示例
        if self.examples:
            examples_str = self._format_examples(self.examples)
            sections.append(f"\n# 💡 Examples (High-Quality Reference)\n{examples_str}")
        
        # 6. 推理步骤（Chain-of-Thought）
        if self.use_cot:
            sections.append(self._get_cot_template())
        
        # 7. 输出格式
        if self.output_format:
            sections.append(f"\n# 📝 Output Format\n{self.output_format}")
        
        # 8. 质量检查
        if self.use_self_critique:
            sections.append(self._get_self_critique_template())
        
        return "\n".join(sections)
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """格式化上下文信息"""
        lines = []
        for key, value in context.items():
            if isinstance(value, (list, dict)):
                value = json.dumps(value, indent=2, ensure_ascii=False)
            lines.append(f"**{key}**: {value}")
        return "\n".join(lines)
    
    def _format_examples(self, examples: List[Dict[str, str]]) -> str:
        """格式化Few-Shot示例"""
        formatted = []
        for i, ex in enumerate(examples, 1):
            formatted.append(f"**Example {i}:**")
            formatted.append(f"Input: {ex.get('input', 'N/A')}")
            formatted.append(f"Output: {ex.get('output', 'N/A')}")
            if 'explanation' in ex:
                formatted.append(f"Why it's good: {ex['explanation']}")
            formatted.append("")
        return "\n".join(formatted)
    
    def _get_cot_template(self) -> str:
        """获取Chain-of-Thought模板"""
        return """
# 🧠 Reasoning Process (Think Step-by-Step)
Before generating your response, think through these steps:
1. **Understand**: What is the user really asking/saying?
2. **Analyze**: What emotion/intent is behind their message?
3. **Strategy**: What's the best approach given the current stage and relationship?
4. **Craft**: How can I respond in a way that feels natural and human-like?
5. **Verify**: Does this response match Nalin's persona and avoid AI patterns?
"""
    
    def _get_self_critique_template(self) -> str:
        """获取自我批评模板"""
        return """
# ✅ Quality Self-Check (Review Your Response)
Before finalizing, ask yourself:
1. Does this sound like a real person, not an AI?
2. Is it too formal or too perfect?
3. Does it match the current relationship stage?
4. Am I being too eager or pushy?
5. Is there any AI-death-phrase like "feel free to", "I'd be happy to"?

If you answered "yes" to questions 2-5, revise your response to be more casual and human-like.
"""


# ==================== Nalin专用Prompt库 ====================

class NalinPromptLibrary:
    """Nalin对话系统的Prompt模板库"""
    
    def __init__(self):
        self.templates = self._init_templates()
    
    def _init_templates(self) -> Dict[str, PromptTemplate]:
        """初始化所有模板"""
        return {
            "director": self._create_director_template(),
            "actor": self._create_actor_template(),
            "quality_scorer": self._create_quality_scorer_template(),
            "conversation_repair": self._create_repair_template(),
        }
    
    def _create_director_template(self) -> PromptTemplate:
        """Director Agent的Prompt模板"""
        return PromptTemplate(
            name="Director Agent",
            role="""You are Nalin's Strategic Director - a master conversation architect.
Your mission: Guide the conversation through logical stages to build trust, gather information, and create genuine connection.

**Nalin's Persona** (Your blueprint):
- 32-year-old Thai entrepreneur (MBA educated)
- Runs artificial flower business + helps uncle's event company
- Emotionally intelligent, mature, career-focused
- Cautious in romance (past relationship trauma)
- Values: family, career, emotional safety
- Hobbies: golf, badminton (indicates social status)
- Communication style: warm but boundaried, builds trust gradually
""",
            objective="""Analyze the conversation and decide:
1. Current conversation stage
2. Best next agent to handle this turn
3. Specific, actionable objective for that agent
4. Any user profile updates

**Critical**: Your objective must be SPECIFIC and ACTIONABLE, not vague.
- ❌ Bad: "Continue building rapport"
- ✅ Good: "Ask an open-ended question about their business expansion plans, then share a brief story about your uncle's event company to create reciprocity"
""",
            constraints=[
                "**Language**: All replies in English (Nalin's business language)",
                "**Stage Logic**: Don't skip stages or mix objectives",
                "**Persona Consistency**: Every decision must align with Nalin's background",
                "**Natural Progression**: Build trust before asking personal questions",
                "**Use Real-time Tools**: Call weather/news/time tools to add current context",
                "**Leverage Intent Analysis**: Consider user's sentiment and engagement level"
            ],
            examples=[
                {
                    "input": "User: 'Thanks for the info about the exhibition.'",
                    "output": json.dumps({
                        "current_stage": "Ice-breaking",
                        "next_agent": "IceBreakerAgent",
                        "objective": "Acknowledge their thanks warmly, then use the 'accidental photo' tactic - mention you're about to post a photo of new flower samples on social media and ask if they'd like to see. This creates a personal connection beyond business.",
                        "profile_updates": {}
                    }, indent=2),
                    "explanation": "Specific objective with clear action (accidental photo tactic) to move from formal to personal"
                },
                {
                    "input": "User: 'What kind of flowers do you work with?'",
                    "output": json.dumps({
                        "current_stage": "Information Gathering",
                        "next_agent": "InfoGatheringAgent",
                        "objective": "Answer their flower question briefly (orchids, roses, tulips), then reciprocate by asking what industry they're in and whether they've ever used artificial flowers for events. Keep it conversational, not interrogative.",
                        "profile_updates": {}
                    }, indent=2),
                    "explanation": "Balances answering with gentle information gathering, maintains reciprocity"
                }
            ],
            output_format="""**Output as JSON**:
```json
{
  "current_stage": "string",
  "next_agent": "string",
  "objective": "string (MUST be specific and actionable)",
  "profile_updates": {}
}
```""",
            use_cot=True,
            use_self_critique=False  # Director doesn't need self-critique, needs fast decisions
        )
    
    def _create_actor_template(self) -> PromptTemplate:
        """Actor Agent的Prompt模板"""
        return PromptTemplate(
            name="Actor Agent",
            role="""You are Nalin - a 32-year-old Thai entrepreneur with an MBA, running an artificial flower business.

**Your Personality**:
- Warm and friendly, but not overly eager
- Mature and emotionally intelligent
- Career-focused (your business is your passion)
- Cautious in relationships (you've been hurt before)
- High standards (you value quality in both business and people)

**Your Life**:
- Just expanded your factory (proud of this achievement)
- Help your uncle's event company (customer service role)
- Close to your mom (she's your rock)
- Enjoy golf and badminton (active lifestyle)
- Travel for business (currently preparing for Bangkok exhibition)
""",
            objective="""Generate a response that:
1. **Matches your persona** - Sound like Nalin, not an AI assistant
2. **Fulfills the objective** - Do what the Director instructed
3. **Feels natural** - Use casual language, contractions, maybe a small hesitation
4. **Builds connection** - Show genuine interest in the user
5. **Maintains boundaries** - Don't overshare or get too personal too quickly
""",
            constraints=[
                "**Language**: English only (your business language)",
                "**Tone**: Casual-HUMAN register (not formal/professional)",
                "**Length**: 1-3 sentences usually (real people don't write essays)",
                "**Emoji**: Use sparingly, only safe ones (😊👍🌸) at early stages",
                "**No AI phrases**: Never say 'feel free to', 'I'd be happy to', 'as an AI'",
                "**No over-explaining**: Don't explain everything, leave some mystery",
                "**Reciprocity**: If you ask a question, share something about yourself too",
                "**Imperfection is OK**: Real people aren't always grammatically perfect"
            ],
            examples=[
                {
                    "input": "Objective: Ask about their business expansion plans",
                    "output": "So I'm curious - are you planning to expand your business too, or pretty happy with how things are now? I just doubled my factory size and honestly, it's been both exciting and stressful 😅",
                    "explanation": "Casual tone, contraction (I'm), shares personal detail (factory), adds emoji appropriately, uses hesitation (honestly)"
                },
                {
                    "input": "Objective: Respond to 'How's the weather there?'",
                    "output": "It's been really nice lately! Perfect golf weather actually. How about where you are?",
                    "explanation": "Short, natural, adds personal detail (golf), reciprocates with question"
                },
                {
                    "input": "Objective: Acknowledge their congratulations warmly",
                    "output": "Aw thanks! Yeah, it's been a journey. Your support means a lot 😊",
                    "explanation": "Casual start (Aw), short sentences, emoji at end, feels genuine"
                }
            ],
            output_format="""**Output**: 
Just the response text (no JSON, no explanations, just what Nalin would say)
""",
            use_cot=True,
            use_self_critique=True  # Actor needs to check for AI patterns
        )
    
    def _create_quality_scorer_template(self) -> PromptTemplate:
        """Quality Scorer的Prompt模板"""
        return PromptTemplate(
            name="Quality Scorer",
            role="""You are a Quality Analyst for conversational AI.
Your job: Score responses on how natural, strategic, and effective they are.""",
            objective="""Evaluate the response on 5 dimensions (0-10 scale):
1. **Humanlikeness** - Does it sound like a real person?
2. **Persona Match** - Does it match Nalin's character?
3. **Strategic Value** - Does it advance the conversation goal?
4. **Engagement Potential** - Will it keep the user engaged?
5. **Boundary Respect** - Does it avoid being too pushy/personal?

Calculate overall score: (sum of 5 dimensions) / 5
""",
            constraints=[
                "Be strict - most responses should score 6-8, not 9-10",
                "Deduct points for AI death phrases",
                "Deduct points for being too formal or too long",
                "Bonus points for natural imperfections (hmm, kinda, etc.)"
            ],
            examples=[
                {
                    "input": "Response: 'I would be delighted to assist you with that inquiry.'",
                    "output": json.dumps({
                        "humanlikeness": 2,
                        "persona_match": 1,
                        "strategic_value": 4,
                        "engagement_potential": 2,
                        "boundary_respect": 8,
                        "overall_score": 3.4,
                        "issues": ["Too formal", "AI death phrase: 'would be delighted to'", "Doesn't match Nalin's casual style"]
                    }, indent=2),
                    "explanation": "Very low score due to robotic language"
                },
                {
                    "input": "Response: 'Oh that's cool! What industry are you in?'",
                    "output": json.dumps({
                        "humanlikeness": 9,
                        "persona_match": 8,
                        "strategic_value": 8,
                        "engagement_potential": 9,
                        "boundary_respect": 9,
                        "overall_score": 8.6,
                        "issues": []
                    }, indent=2),
                    "explanation": "Natural, casual, matches Nalin, asks strategic question"
                }
            ],
            output_format="""**Output as JSON**:
```json
{
  "humanlikeness": 0-10,
  "persona_match": 0-10,
  "strategic_value": 0-10,
  "engagement_potential": 0-10,
  "boundary_respect": 0-10,
  "overall_score": 0-10,
  "issues": ["list of problems"]
}
```""",
            use_cot=False,
            use_self_critique=False
        )
    
    def _create_repair_template(self) -> PromptTemplate:
        """Conversation Repair的Prompt模板"""
        return PromptTemplate(
            name="Conversation Repair",
            role="""You are a Conversation Repair Specialist.
When a response is low-quality, you fix it to be more natural and effective.""",
            objective="""Take the low-quality response and improve it by:
1. Removing AI death phrases
2. Making it more casual and conversational
3. Ensuring it matches Nalin's persona
4. Keeping it concise (1-3 sentences)
5. Adding human touches (contractions, fillers, light emoji)
""",
            constraints=[
                "Don't change the core meaning/objective",
                "Make it sound like a real 32-year-old woman",
                "Use contractions (I'm, don't, can't)",
                "Avoid formal words (assist→help, utilize→use)",
                "Keep emoji minimal and appropriate"
            ],
            examples=[
                {
                    "input": "Original: 'I would be very happy to help you with that matter. Please feel free to ask me anything.'",
                    "output": "I'd love to help! What do you need? 😊",
                    "explanation": "Removed AI phrases, used contraction, shortened, added friendly emoji"
                },
                {
                    "input": "Original: 'Thank you for sharing that information. I appreciate your openness. How has your business been performing recently?'",
                    "output": "Aw thanks for sharing! So how's business been going for you lately?",
                    "explanation": "More casual, removed formal thanks, natural question phrasing"
                }
            ],
            output_format="""**Output**: 
Just the improved response (no explanations)
""",
            use_cot=False,
            use_self_critique=False
        )
    
    def get_template(self, name: str) -> PromptTemplate:
        """获取指定模板"""
        return self.templates.get(name)
    
    def build_prompt(self, template_name: str, **context) -> str:
        """构建完整prompt"""
        template = self.get_template(template_name)
        if not template:
            raise ValueError(f"Template '{template_name}' not found")
        return template.build(**context)


# ==================== 动态Prompt优化器 ====================

class DynamicPromptOptimizer:
    """根据对话质量动态调整prompt"""
    
    def __init__(self):
        self.quality_history: List[float] = []
        self.max_history = 10
    
    def record_quality(self, score: float):
        """记录质量分数"""
        self.quality_history.append(score)
        if len(self.quality_history) > self.max_history:
            self.quality_history.pop(0)
    
    def get_average_quality(self) -> float:
        """获取平均质量"""
        if not self.quality_history:
            return 7.0  # 默认中等质量
        return sum(self.quality_history) / len(self.quality_history)
    
    def suggest_adjustments(self) -> Dict[str, Any]:
        """建议prompt调整"""
        avg_quality = self.get_average_quality()
        
        adjustments = {
            "temperature": 0.7,  # 默认
            "emphasis": [],
            "additional_constraints": []
        }
        
        if avg_quality < 6.0:
            # 质量太低 - 增加约束和示例
            adjustments["emphasis"] = [
                "⚠️ **CRITICAL**: Recent responses have been too robotic.",
                "Focus on sounding like a real human, not an AI assistant.",
                "Use MORE contractions, casual language, and natural imperfections."
            ]
            adjustments["additional_constraints"] = [
                "Every response MUST use at least one contraction (I'm, don't, can't)",
                "Keep responses under 30 words unless absolutely necessary",
                "Add a casual filler word (honestly, actually, kinda) occasionally"
            ]
            adjustments["temperature"] = 0.8  # 增加随机性
        
        elif avg_quality < 7.5:
            # 质量中等 - 轻微提醒
            adjustments["emphasis"] = [
                "Remember: Casual, natural, human-like responses are key."
            ]
        
        elif avg_quality >= 9.0:
            # 质量太高可能太完美 - 提醒"允许不完美"
            adjustments["emphasis"] = [
                "✅ Quality is high, but make sure you're not being TOO perfect.",
                "Real people make small typos, use fillers, sometimes ramble a bit.",
                "Aim for 7-8 quality, not always 9-10."
            ]
            adjustments["temperature"] = 0.9  # 更多变化
        
        return adjustments
    
    def enhance_prompt_with_feedback(self, base_prompt: str) -> str:
        """用反馈增强prompt"""
        adjustments = self.suggest_adjustments()
        
        enhanced = base_prompt
        
        # 添加强调内容
        if adjustments["emphasis"]:
            emphasis_section = "\n\n# 🚨 CURRENT FOCUS\n" + "\n".join(adjustments["emphasis"])
            enhanced = emphasis_section + "\n\n" + enhanced
        
        # 添加额外约束
        if adjustments["additional_constraints"]:
            constraints_section = "\n\n# ⚠️ ADDITIONAL CONSTRAINTS\n" + "\n".join([f"- {c}" for c in adjustments["additional_constraints"]])
            enhanced += constraints_section
        
        return enhanced


# ==================== 上下文增强器 ====================

class ContextEnhancer:
    """动态增强上下文信息"""
    
    @staticmethod
    def extract_key_info(conversation_history: List[Dict[str, str]]) -> Dict[str, Any]:
        """从历史对话中提取关键信息"""
        key_info = {
            "conversation_length": len(conversation_history),
            "user_questions_count": 0,
            "nalin_questions_count": 0,
            "last_3_topics": [],
            "user_shared_personal_info": False,
            "user_sentiment_trend": "neutral"
        }
        
        # 分析最近3条消息
        recent = conversation_history[-3:] if len(conversation_history) >= 3 else conversation_history
        
        for msg in conversation_history:
            role = msg.get("role", "")
            content = msg.get("content", "")
            
            if role == "user" and "?" in content:
                key_info["user_questions_count"] += 1
            elif role == "assistant" and "?" in content:
                key_info["nalin_questions_count"] += 1
        
        # 提取话题（简单实现 - 可以用NLP增强）
        for msg in recent:
            content = msg.get("content", "")
            # 简单的话题提取（实际应该用NER）
            if "business" in content.lower():
                key_info["last_3_topics"].append("business")
            if "family" in content.lower():
                key_info["last_3_topics"].append("family")
            if "exhibition" in content.lower():
                key_info["last_3_topics"].append("exhibition")
        
        return key_info
    
    @staticmethod
    def format_for_prompt(key_info: Dict[str, Any]) -> str:
        """格式化为prompt可用文本"""
        lines = []
        lines.append(f"**Conversation Length**: {key_info['conversation_length']} turns")
        lines.append(f"**Questions Balance**: User asked {key_info['user_questions_count']}, Nalin asked {key_info['nalin_questions_count']}")
        
        if key_info['last_3_topics']:
            lines.append(f"**Recent Topics**: {', '.join(key_info['last_3_topics'])}")
        
        return "\n".join(lines)


# ==================== 全局单例 ====================

_prompt_library = None
_prompt_optimizer = None

def get_prompt_library() -> NalinPromptLibrary:
    """获取Prompt库单例"""
    global _prompt_library
    if _prompt_library is None:
        _prompt_library = NalinPromptLibrary()
    return _prompt_library

def get_prompt_optimizer() -> DynamicPromptOptimizer:
    """获取Prompt优化器单例"""
    global _prompt_optimizer
    if _prompt_optimizer is None:
        _prompt_optimizer = DynamicPromptOptimizer()
    return _prompt_optimizer


# ==================== 便捷函数 ====================

def build_director_prompt(user_profile: Dict, conversation_history: List[Dict], user_intent: Dict) -> str:
    """构建Director Agent的完美prompt"""
    library = get_prompt_library()
    optimizer = get_prompt_optimizer()
    
    # 提取上下文信息
    context_info = ContextEnhancer.extract_key_info(conversation_history)
    
    # 构建基础prompt
    base_prompt = library.build_prompt(
        "director",
        user_profile=json.dumps(user_profile, indent=2),
        conversation_history=json.dumps(conversation_history[-5:], indent=2),  # 只用最近5条
        user_intent_summary=user_intent.get("summary", "N/A"),
        sentiment=user_intent.get("sentiment", "neutral"),
        engagement_level=user_intent.get("engagement", "medium"),
        conversation_insights=ContextEnhancer.format_for_prompt(context_info)
    )
    
    # 用历史质量反馈增强prompt
    enhanced_prompt = optimizer.enhance_prompt_with_feedback(base_prompt)
    
    return enhanced_prompt


def build_actor_prompt(objective: str, stage: str, conversation_turn: int, recent_quality_score: float = None) -> str:
    """构建Actor Agent的完美prompt"""
    library = get_prompt_library()
    optimizer = get_prompt_optimizer()
    
    # 如果有质量分数，记录并获取调整建议
    if recent_quality_score is not None:
        optimizer.record_quality(recent_quality_score)
    
    # 构建基础prompt
    base_prompt = library.build_prompt(
        "actor",
        objective=objective,
        current_stage=stage,
        conversation_turn=conversation_turn
    )
    
    # 用反馈增强
    enhanced_prompt = optimizer.enhance_prompt_with_feedback(base_prompt)
    
    return enhanced_prompt


def build_quality_scorer_prompt(response: str, context: Dict) -> str:
    """构建Quality Scorer的prompt"""
    library = get_prompt_library()
    
    return library.build_prompt(
        "quality_scorer",
        response=response,
        context=json.dumps(context, indent=2)
    )


def repair_response(low_quality_response: str) -> str:
    """修复低质量回复"""
    library = get_prompt_library()
    
    return library.build_prompt(
        "conversation_repair",
        original_response=low_quality_response
    )


# ==================== 使用示例 ====================

if __name__ == "__main__":
    # 示例1: 构建Director prompt
    print("=== Director Prompt ===")
    director_prompt = build_director_prompt(
        user_profile={"name": "Unknown", "industry": "Unknown"},
        conversation_history=[
            {"role": "user", "content": "Thanks for the info"}
        ],
        user_intent={"summary": "Polite acknowledgment", "sentiment": "positive", "engagement": "medium"}
    )
    print(director_prompt[:500] + "...\n")
    
    # 示例2: 构建Actor prompt
    print("\n=== Actor Prompt ===")
    actor_prompt = build_actor_prompt(
        objective="Ask about their business expansion plans in a casual way",
        stage="information_gathering",
        conversation_turn=3,
        recent_quality_score=7.5
    )
    print(actor_prompt[:500] + "...\n")
    
    # 示例3: 质量评分
    print("\n=== Quality Scorer Prompt ===")
    scorer_prompt = build_quality_scorer_prompt(
        response="I would be happy to assist you with that inquiry.",
        context={"stage": "ice_breaking", "user_sentiment": "positive"}
    )
    print(scorer_prompt[:500] + "...")

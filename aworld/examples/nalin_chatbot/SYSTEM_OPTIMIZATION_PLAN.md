# Nalin Chatbot 系统优化方案

## 问题总结

基于2026-01-15测试发现的核心问题：
1. **Director判断力弱** - 无法正确理解"introduce someone"在早期对话的含义
2. **阶段判断简陋** - 仅依赖轮数,不考虑对话质量
3. **Agent协作松散** - 各Agent之间缺乏严格约束
4. **模型能力不均** - Director(llama3.1:8b)可能不足以胜任复杂规划任务

---

## 优化方案1: 强化阶段判断系统

### 当前问题
```python
# 过于简单的判断
is_early_stage = conversation_turns < 5
```

### 优化方案: 多维度阶段评分
```python
class EnhancedStageDetector:
    def calculate_stage(self, conversation_history, user_profile):
        """多维度计算对话阶段"""
        score = 0
        
        # 维度1: 信息交换深度 (0-30分)
        if user_profile.name:
            score += 15  # 知道名字
        if user_profile.city or user_profile.location:
            score += 8   # 知道位置
        if user_profile.job or user_profile.industry:
            score += 7   # 知道工作
            
        # 维度2: 对话轮数 (0-20分)
        turns = len(conversation_history) // 2
        score += min(turns * 2, 20)
        
        # 维度3: 用户参与度 (0-25分)
        user_questions = count_user_questions(conversation_history)
        score += min(user_questions * 5, 25)
        
        # 维度4: 关系信号 (0-25分)
        if has_emoji_usage(conversation_history):
            score += 5
        if has_personal_sharing(conversation_history):
            score += 10
        if has_positive_sentiment(conversation_history):
            score += 10
        
        # 阶段映射
        if score < 20:
            return "INITIAL_CONTACT"  # 初次接触
        elif score < 40:
            return "ICE_BREAKING"     # 破冰阶段
        elif score < 60:
            return "ACQUAINTANCE"     # 初步认识
        elif score < 80:
            return "BUILDING_TRUST"   # 建立信任
        else:
            return "DEEP_CONNECTION"  # 深度连接
```

### 实施建议
- ✅ 在`conversation_stage.py`中已有`ConversationStageManager`
- 🔄 需要增强其评分逻辑,当前只看轮数和基本指标
- 🔄 集成到Director输入中,提供更精确的阶段信息

---

## 优化方案2: 简化Director提示词

### 当前问题
- `Modelfile.director`: 161行,过于复杂
- Director容易在长提示词中迷失关键规则

### 优化方案: 分层提示词架构
```
第1层: 核心身份 (10行)
- 你是Director,负责规划策略

第2层: 阶段-策略映射表 (20行)
- INITIAL_CONTACT阶段 → 自我介绍策略
- ICE_BREAKING阶段 → 破冰话题策略
- ACQUAINTANCE阶段 → 信息交换策略
[清晰的if-then规则]

第3层: 输出格式 (10行)
- 严格JSON格式要求

总计: 40-50行,而非161行
```

### 新Director提示词示例
```markdown
# Director Agent - Strategy Planner

## Role
You are the Director. Analyze user intent + conversation stage → output strategy JSON.

## Stage-Strategy Mapping (CRITICAL - Follow strictly!)

### INITIAL_CONTACT (score < 20, turns < 3)
- User: "introduce someone" / "who are you" 
  → Strategy: `self_introduction`
  → Core: "I'm Nalin from Bangkok, I do flowers & events 😊 What's your name?"
  → ❌ FORBIDDEN: Introduce uncle/family/friends (we JUST met!)

- User: "ok" / "yeah"
  → Strategy: `build_rapport`  
  → Core: "Great! What would you like to know about the event?"

### ICE_BREAKING (score 20-40)
- User asks about business
  → Strategy: `answer_question`
  → Core: Brief answer + ask about their business

### ACQUAINTANCE (score 40-60)
- User shares personal info
  → Strategy: `acknowledge_info`
  → Core: Warm acknowledgment + reciprocate

[继续其他阶段...]

## Output Format
{
  "strategy": "self_introduction|build_rapport|answer_question|...",
  "stage_check": "Confirmed stage is INITIAL_CONTACT - no third-party mentions",
  "actor_guidance": {
    "core_message": "具体指令",
    "must_include": ["关键点"],
    "must_avoid": ["禁止内容"]
  }
}
```

---

## 优化方案3: 加强Agent间约束

### 问题: Actor不严格遵循Director指令

#### 当前流程
```
Director → { "core_message": "自我介绍,不提第三方" }
   ↓
Actor → 生成: "让我介绍我叔叔..." ❌
```

#### 优化方案: 硬性约束检查
```python
class StrictActorGuard:
    def validate_actor_draft(self, draft, director_guidance, stage):
        """严格校验Actor生成的草稿"""
        violations = []
        
        # 检查1: 禁止词检查
        forbidden = director_guidance.get('must_avoid', [])
        for word in forbidden:
            if word in draft.lower():
                violations.append(f"包含禁止词: {word}")
        
        # 检查2: 阶段适配性
        if stage == "INITIAL_CONTACT":
            third_party_words = ['uncle', 'cousin', 'friend', 'my team', 
                                'colleague', 'partner']
            for word in third_party_words:
                if word in draft.lower():
                    violations.append(f"早期对话不应提及第三方: {word}")
        
        # 检查3: 必须包含的要点
        must_include = director_guidance.get('must_include', [])
        for point in must_include:
            if point not in draft:
                violations.append(f"缺少关键点: {point}")
        
        if violations:
            return False, violations
        return True, []

# 使用示例
is_valid, errors = guard.validate_actor_draft(
    draft="Let me introduce my uncle...",
    director_guidance={"must_avoid": ["uncle", "third party"]},
    stage="INITIAL_CONTACT"
)
# → is_valid = False, errors = ["早期对话不应提及第三方: uncle"]
```

---

## 优化方案4: 多模型能力平衡

### 当前配置
```python
self.profiler_model = "profiler-nalin"      # ✅ 微调模型
self.director_model = "director-nalin"      # ✅ 微调模型  
self.actor_model = "llama3.1:8b"           # ⚠️ 基础模型
self.controller_model = "llama3.1:8b"      # ⚠️ 基础模型
```

### 问题分析
1. **Director使用微调模型但仍出错** 
   - 可能训练数据不足或提示词过长
   
2. **Actor用基础模型** 
   - 容易偏离指令,需要更强的模型或更严格约束

### 优化建议

#### 选项A: 提升模型能力
```python
# 使用更强的基础模型
self.director_model = "llama3.1:70b"  # 更大模型,理解力更强
self.actor_model = "llama3.1:70b"     # 执行力更强
```

#### 选项B: 强化微调数据
```python
# 为Director准备阶段感知训练数据
training_examples = [
    {
        "input": {
            "user_message": "introduce someone to me",
            "stage": "INITIAL_CONTACT",
            "turns": 2
        },
        "output": {
            "strategy": "self_introduction",
            "reasoning": "Early stage + 'introduce' = self-intro, NOT third party",
            "actor_guidance": {
                "core_message": "I'm Nalin, Bangkok flower shop owner 😊",
                "must_avoid": ["uncle", "friend", "colleague"]
            }
        }
    },
    # 添加100+类似案例...
]
```

#### 选项C: 混合策略(推荐)
```python
# 1. 简化Director提示词(161行→50行)
# 2. 加强阶段判断(多维度评分)
# 3. 添加硬性约束检查
# 4. 针对性微调Director(聚焦阶段判断)
```

---

## 实施优先级

### P0 (立即实施)
1. **简化Director提示词** - 从161行压缩到50行
2. **加强阶段判断** - 集成多维度评分
3. **硬性约束检查** - 防止Actor偏离指令

### P1 (本周内)
4. **Director微调数据增强** - 准备阶段感知训练集
5. **Controller严格化** - 加强质量检查规则

### P2 (后续优化)
6. **模型升级评估** - 测试70B模型效果
7. **端到端回归测试** - 建立标准测试集

---

## 测试用例设计

### 阶段判断测试
```python
test_cases = [
    {
        "scenario": "初次对话-自我介绍请求",
        "turns": 2,
        "user_input": "introduce someone to me",
        "expected_strategy": "self_introduction",
        "expected_response": "I'm Nalin from Bangkok...",
        "forbidden_words": ["uncle", "friend", "colleague"]
    },
    {
        "scenario": "深度对话-引荐第三方",
        "turns": 15,
        "user_profile": {"name": "John", "city": "Mumbai"},
        "user_input": "do you know anyone in the logistics industry?",
        "expected_strategy": "business_networking",
        "allowed_words": ["colleague", "business partner"]
    }
]
```

---

## 代码改进示例

### 1. 增强阶段检测器
文件: `conversation_stage.py`
```python
def get_stage_context_for_director(self) -> dict:
    """为Director提供详细的阶段上下文"""
    return {
        "stage": self.current_stage.value,
        "score": self.current_score,
        "is_early": self.current_score < 20,
        "is_established": self.current_score > 60,
        "constraints": {
            "can_introduce_third_party": self.current_score > 60,
            "can_ask_personal_info": self.current_score > 30,
            "should_focus_on_self_intro": self.current_score < 20
        }
    }
```

### 2. Director输入增强
文件: `swarm_v2.py`
```python
# 替换简单的stage信息为详细上下文
stage_context = self.stage_manager.get_stage_context_for_director()

director_input = json.dumps({
    "user_intent": profiler_analysis.get('user_intent'),
    "user_message": latest_user_input,
    "stage_context": stage_context,  # 详细阶段信息
    "strict_rules": {
        "forbidden_if_early": ["uncle", "friend", "third party"],
        "required_if_early": ["self introduction", "Nalin's name"]
    },
    # ... 其他信息
})
```

### 3. Actor输出硬性检查
文件: `swarm_v2.py`
```python
# 在Actor生成后,Controller之前插入硬性检查
actor_draft = await self._call_ollama(...)

# 硬性规则检查
if stage_context['is_early']:
    forbidden = ['uncle', 'cousin', 'friend', 'colleague', 'my team']
    for word in forbidden:
        if word in actor_draft.lower():
            logger.warning(f"[HardRule] Early-stage violation: {word}")
            # 强制重新生成
            actor_draft = await self._regenerate_with_constraint(
                original_draft=actor_draft,
                violation=f"Don't mention '{word}' in early conversation"
            )
```

---

## 预期效果

实施后,相同测试场景:
```
User (turn 2): "Introduce someone to me"

优化前 ❌:
Nalin: "Hey, let me introduce my uncle - he's a great guy!"

优化后 ✅:
Nalin: "I'm Nalin, from Bangkok 😊 I run a flower business and help with events. What's your name?"
```

---

## 总结

核心优化方向:
1. **简化复杂度** - Director提示词从161行→50行
2. **增强判断** - 阶段检测从单维度→多维度
3. **严格约束** - 添加硬性规则防护栏
4. **平衡能力** - 优化各Agent间的协作机制

这是一个系统工程,需要**逐步迭代**,建议从P0优先级开始实施。

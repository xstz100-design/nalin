# AWorld AI Agent Instructions

## 项目概览
AWorld (Agent World) 旨在构建智能代理和丰富的环境，推动 AI 能力的边界并实现持续演进。它提供了代理学习的基本要素：环境访问、代理构建、经验检索和模型训练。AWorld 的强大之处在于代理可以使用这些相同的组件来自动改进自己。

## 核心组件
- **Agent (`aworld/core/agent/base.py`)**: 定义了用于在 AWorld 系统中定义、管理和编排代理的基础类。
- **Runner (`aworld/runners`)**: 包含管理代理在环境中执行循环的运行器类，处理事件回放和并行训练/评估工作流。
- **Task (`aworld/core/task.py`)**: 定义了封装环境目标、必要工具和代理交互终止条件的基础 Task 类。
- **Swarm (`aworld/core/agent/swarm.py`)**: 实现了通过去中心化策略管理多代理协调和群体 emergent 行为的 SwarmAgent 类。
- **Sandbox (`aworld/sandbox`)**: 提供了一个受控的运行时环境，具有可配置的场景，用于快速原型设计和验证代理行为。
- **Tools (`aworld/tools`)**: 提供了一个灵活的框架，用于在 AWorld 系统中定义、适配和执行代理-环境交互的工具。
- **Context (`aworld/core/context`)**: 具有 AWorld 代理的综合上下文管理系统，可实现完整的状态跟踪、配置管理、提示优化、多任务状态处理和整个代理生命周期的动态提示模板。
- **Memory (`aworld/memory`)**: 实现了代理的可扩展内存系统，支持短期和长期内存、总结、检索、嵌入和集成。
- **Trace (`aworld/trace`)**: 具有 AWorld 的可观测跟踪框架，支持分布式跟踪、上下文传播、span 管理以及与流行框架和协议的集成，以监视和分析代理、工具和任务执行。

## 代理构建
代理是增强了工具的模型。构建代理只需要模型端点和在线环境。
- **单代理**: 使用 `aworld.agents.llm_agent.Agent` 定义代理，设置系统提示和工具。
  ```python
  from aworld.config.conf import AgentConfig
  from aworld.agents.llm_agent import Agent

  agent_config = AgentConfig(
      llm_provider="openai",
      llm_model_name="gpt-4o",
      llm_temperature=1,
      llm_api_key="" # 需要设置 LLM API 密钥
  )

  search_agent = Agent(
      conf=agent_config,
      name="search_agent",
      system_prompt="You are a helpful search agent.",
      tool_names=["search_api"]
  )
  ```
- **多代理系统**: 使用 `aworld.core.agent.swarm.Swarm` 编排多个代理以解决复杂问题。
  ```python
  from aworld.agents.llm_agent import Agent
  from aworld.core.agent.swarm import Swarm
  from aworld.runner import Runners

  # 假设 search_agent 和 summary_agent 已定义
  # search_agent = Agent(...)
  # summary_agent = Agent(...)

  swarm = Swarm(search_agent, summary_agent, max_steps=1)
  result = Runners.sync_run(
      input="What is an agent?",
      swarm=swarm
  )
  ```

## 关键工作流
- **安装**:
  ```bash
  git clone https://github.com/inclusionAI/AWorld && cd AWorld
  pip install -e .
  ```
- **LLM 凭据**: 在运行代理之前，需要设置 LLM 凭据。
  ```bash
  export LLM_MODEL_NAME="gpt-4"
  export LLM_API_KEY="your-api-key-here"
  export LLM_BASE_URL="https://api.openai.com/v1"
  ```
- **运行任务**:
  ```python
  from aworld.runner import Runners
  from aworld.core.task import Task

  # 假设 search_agent 已定义
  # search_agent = Agent(...)

  task = Task(
      input="Use google search tool to answer the question: the news about AI today.",
      agent=search_agent
  )
  responses = await Runners.run_task(task)
  ```
- **单步内省**:
  ```python
  from aworld.runner import Runners
  from aworld.core.task import Task
  from aworld.config import TaskConfig, TaskRunMode

  # 假设 search_agent 已定义
  # search_agent = Agent(...)

  task = Task(
      input="Use google search tool to answer the question: the news about AI today.",
      agent=search_agent,
      conf=TaskConfig(
          resp_carry_context=True,
          run_mode=TaskRunMode.INTERACTIVE
      )
  )
  is_finished, observation, response = await Runners.step(task)
  ```
- **训练**: AWorld 支持模型训练和元学习。有关完整示例，请参阅 `train/examples/train_gaia_with_aworld_verl/main.py`。

## 集成点
- **MCP 服务器**: AWorld 通过 Model Context Protocol (MCP) 服务器提供对复杂环境的在线访问。配置示例请参见 `README.md` 中的 `mcp_config`。

## 项目约定
- **Python 版本**: 建议使用 Python >= 3.11。
- **代理配置**: 使用 `aworld.config.conf.AgentConfig` 类来配置代理的 LLM 提供商、模型名称、温度和 API 密钥。

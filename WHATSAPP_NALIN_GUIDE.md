# WhatsApp + OpenClaw + Nalin 智能回复系统

## 系统架构

```
┌──────────────────────────────────────────┐
│     WhatsApp Web (Bit Browser)           │
│     (OpenClaw 控制)                      │
└──────────────────────────────────────────┘
           ↓ 获取消息
┌──────────────────────────────────────────┐
│  OpenClaw API (port 18789/18790)         │
└──────────────────────────────────────────┘
           ↓ 消息
┌──────────────────────────────────────────┐
│  whatsapp_nalin_openclaw.py              │
│  (消息处理引擎)                          │
└──────────────────────────────────────────┘
           ↓ 生成回复
┌──────────────────────────────────────────┐
│  Nalin API (port 8000)                   │
│  + Ollama (port 11434)                   │
│  (智能文本生成)                          │
└──────────────────────────────────────────┘
           ↓ 回复文本
┌──────────────────────────────────────────┐
│  OpenClaw API (port 18789/18790)         │
│  (发送消息)                              │
└──────────────────────────────────────────┘
           ↓ 发送回复
┌──────────────────────────────────────────┐
│     WhatsApp Web (Bit Browser)           │
│     (自动回复完成)                       │
└──────────────────────────────────────────┘
```

## 快速开始

### 1️⃣ 启动 Ollama 本地模型

```bash
ollama serve
```

### 2️⃣ 启动 Nalin API 服务

```bash
python -m aworld.examples.nalin_chatbot.nalin_api_server
```

服务将在 `http://localhost:8000` 运行

### 3️⃣ 启动 OpenClaw + Bit Browser

**个人号（端口 18789）：**
```bash
.\start_openclaw_personal.ps1
```

**工作号（端口 18790）：**
```bash
.\start_openclaw_work.ps1
```

### 4️⃣ 启动 WhatsApp 智能回复代理

**个人号：**
```bash
.\run_whatsapp_agent.ps1 -Account account_1 -Port 18789
```

**工作号：**
```bash
.\run_whatsapp_agent.ps1 -Account account_2 -Port 18790
```

或直接用 Python：
```bash
python whatsapp_nalin_openclaw.py account_1 18789
```

## 核心文件

- **`whatsapp_nalin_openclaw.py`** - 主集成文件（推荐使用）
- **`whatsapp_openclaw_agent.py`** - 备用集成文件
- **`run_whatsapp_agent.ps1`** - 启动脚本
- **`test_whatsapp_nalin_simple.py`** - 测试脚本

## API 端口配置

| 组件 | 端口 | 用途 |
|------|------|------|
| Nalin | 8000 | 智能回复 API |
| Ollama | 11434 | 本地 LLM |
| OpenClaw 个人号 | 18789 | WhatsApp 个人账号自动化 |
| OpenClaw 工作号 | 18790 | WhatsApp 工作账号自动化 |

## 工作流程

1. **消息接收**：OpenClaw 从 Bit Browser 获取 WhatsApp 消息
2. **消息处理**：Agent 解析消息文本和发送者
3. **智能生成**：Nalin API 调用 Ollama 生成回复
4. **消息发送**：OpenClaw 通过 CDP 发送回复到 WhatsApp
5. **循环重复**：每 5 秒检查一次新消息

## 测试

### 测试 Nalin 回复功能

```bash
python test_whatsapp_nalin_simple.py
```

这将模拟接收消息并生成回复，无需 OpenClaw。

### 测试完整集成

```bash
python whatsapp_nalin_openclaw.py test_account 18789
```

## 日志

所有操作都会输出到控制台日志：

```
2026-02-04 12:41:05 - INFO - WhatsApp Integration initialized
2026-02-04 12:41:07 - INFO - Nalin service OK
2026-02-04 12:41:27 - INFO - Nalin session created
```

## 故障排查

### Nalin 未响应
```
ERROR - Nalin not responding
```
→ 启动 Nalin：`python -m aworld.examples.nalin_chatbot.nalin_api_server`

### OpenClaw 未响应
```
WARNING - OpenClaw unreachable
```
→ 启动 OpenClaw：`.\start_openclaw_personal.ps1`

### 会话冲突
```
409 Conflict - Failed to create Nalin session
```
→ 使用新的账号 ID 或等待会话过期

## 生产建议

- 使用 Docker 部署 Nalin
- 配置日志持久化
- 实现消息重试机制
- 添加错误告警通知
- 监控各组件健康状态

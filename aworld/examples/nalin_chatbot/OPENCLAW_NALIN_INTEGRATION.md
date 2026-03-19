# OpenClaw + Nalin Integration Guide

## 架构概览

```
WhatsApp/Telegram/其他渠道
        ↓
OpenClaw Gateway (18789)
        ↓
Nalin Backend (nalin-openclaw-backend.js)
        ↓
Nalin API (8002)
        ↓
Docker Ollama (11434)
```

## 快速启动

### 1️⃣ 启动Nalin API服务器

```powershell
# 新窗口启动
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\Administrator\Desktop\AWorld-main'; python -m aworld.examples.nalin_chatbot.nalin_api_simple"

# 或当前窗口
python -m aworld.examples.nalin_chatbot.nalin_api_simple
```

### 2️⃣ 安装OpenClaw依赖

```powershell
cd aworld\examples\nalin_chatbot\openclaw-main
npm install
```

### 3️⃣ 配置OpenClaw

编辑 `openclaw.json`:

```json
{
  "gateway": {
    "port": 18789,
    "verbose": true
  },
  "agent": {
    "backend": "nalin",
    "nalinUrl": "http://localhost:8002"
  },
  "channels": {
    "whatsapp": {
      "enabled": true,
      "allowFrom": ["*"]
    }
  }
}
```

### 4️⃣ 启动OpenClaw Gateway

```powershell
cd openclaw-main
npx openclaw gateway --port 18789 --verbose
```

### 5️⃣ 连接WhatsApp

```powershell
# 在另一个终端
npx openclaw channels login
```

扫描二维码登录WhatsApp。

## 使用方式

### 发送消息（测试）

```powershell
npx openclaw message send --to +1234567890 --message "Hello from Nalin!"
```

### 与助手对话

```powershell
npx openclaw agent --message "你好，介绍一下你自己" --thinking high
```

### 聊天命令

在WhatsApp中发送：

- `/status` - 查看会话状态和质量分数
- `/reset` 或 `/new` - 重置会话
- `/profile` - 查看用户档案

## 配置选项

### openclaw.json 完整配置

```json
{
  "gateway": {
    "bind": "127.0.0.1",
    "port": 18789,
    "verbose": true
  },
  
  "agent": {
    "model": "nalin-llama3.1:8b",
    "backend": "nalin",
    "nalinUrl": "http://localhost:8002"
  },
  
  "channels": {
    "whatsapp": {
      "enabled": true,
      "allowFrom": ["*"],
      "groups": {
        "*": {
          "activation": "mention"
        }
      }
    },
    
    "telegram": {
      "enabled": false,
      "botToken": "YOUR_BOT_TOKEN"
    },
    
    "webchat": {
      "enabled": true
    }
  },
  
  "nalin": {
    "apiUrl": "http://localhost:8002",
    "persona": {
      "name": "Nalin",
      "role": "Bangkok flower shop owner",
      "location": "Bangkok, Thailand"
    }
  }
}
```

### 环境变量

```bash
# Telegram (可选)
export TELEGRAM_BOT_TOKEN="123456:ABCDEF"

# WhatsApp已通过CLI登录，无需环境变量
```

## 集成Python脚本（备用方案）

如果不使用OpenClaw的Node.js版本，可以使用Python集成：

```powershell
python whatsapp_nalin_openclaw.py account_1 18789
```

## 端口说明

| 服务 | 端口 | 说明 |
|------|------|------|
| Docker Ollama | 11434 | LLM推理引擎 |
| Nalin API | 8002 | Nalin智能回复API |
| OpenClaw Gateway | 18789 | 控制平面 |
| OpenClaw WebChat | 18789 | Web界面（同一端口） |

## 故障排除

### Nalin API无法连接

```
❌ Nalin API unreachable
```

**解决**:
```powershell
# 检查API是否运行
netstat -ano | findstr :8002

# 启动API
python -m aworld.examples.nalin_chatbot.nalin_api_simple
```

### OpenClaw无法启动

```
Error: Cannot find module 'axios'
```

**解决**:
```powershell
cd openclaw-main
npm install axios
```

### WhatsApp连接失败

**解决**:
```powershell
# 重新登录
npx openclaw channels login

# 检查凭据
ls ~/.openclaw/credentials
```

## 高级功能

### 1. 多账号支持

```powershell
# 个人账号 (18789)
npx openclaw gateway --port 18789 --config openclaw-personal.json

# 工作账号 (18790)  
npx openclaw gateway --port 18790 --config openclaw-work.json
```

### 2. Telegram集成

```powershell
# 设置Bot Token
export TELEGRAM_BOT_TOKEN="123456:ABCDEF"

# 重启OpenClaw
npx openclaw gateway --port 18789
```

### 3. 远程访问（Tailscale）

```json
{
  "gateway": {
    "tailscale": {
      "mode": "serve"
    }
  }
}
```

### 4. 语音对话（macOS/iOS）

安装OpenClaw macOS应用，启用Voice Wake功能。

## 下一步

1. ✅ 配置Nalin人格（在`openclaw.json`的`nalin.persona`）
2. ✅ 设置WhatsApp白名单（`channels.whatsapp.allowFrom`）
3. ✅ 启用其他渠道（Telegram, Slack等）
4. ✅ 配置群组策略（`channels.whatsapp.groups`）
5. ✅ 查看OpenClaw文档：https://openclaw.ai

## 参考

- [OpenClaw官方文档](https://openclaw.ai)
- [Nalin API文档](./NALIN_CHAT_GUIDE.md)
- [WhatsApp集成指南](../../WHATSAPP_NALIN_GUIDE.md)

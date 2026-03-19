# WhatsApp + Nalin 系统 - 快速启动指南

## 🚀 一键启动

### Windows PowerShell
```powershell
# 个人号 (Personal - 18789)
.\start_system.ps1

# 工作号 (Work - 18790)
.\start_system.ps1 -Work

# 自定义账号
.\start_system.ps1 -Account my_account -Port 18789
```

### Windows CMD/Batch
```bash
start.bat
start.bat work          # Work mode
start.bat my_account    # Custom account
```

### Linux/Mac Bash
```bash
chmod +x start.sh
./start.sh              # Personal mode
./start.sh work         # Work mode
./start.sh my_account   # Custom account
```

### Python (所有平台)
```bash
# 个人号
python start_all.py

# 工作号
python start_all.py --work

# 自定义账号
python start_all.py --account my_account
```

## 📋 启动流程

1. **Nalin API** 启动 (端口 8000)
2. **OpenClaw** 启动 (端口 18789 或 18790)
3. **WhatsApp Agent** 启动 (连接 OpenClaw + Nalin)

## ⚙️ 系统架构

```
┌─────────────────────────────────┐
│  一键启动脚本                   │
│  (start_system.ps1 或 start.bat)│
└─────────────────────────────────┘
            ↓
┌─────────────────────────────────┐
│  后台启动:                      │
│  - Nalin API (8000)             │
│  - OpenClaw (18789/18790)       │
└─────────────────────────────────┘
            ↓
┌─────────────────────────────────┐
│  前台运行:                      │
│  - WhatsApp Agent               │
│  (处理消息，Ctrl+C 停止全部)   │
└─────────────────────────────────┘
```

## 🛑 停止系统

按 **Ctrl+C** 即可停止所有服务

## 📊 查看日志

Nalin 和 OpenClaw 以最小化窗口运行，输出到日志。

## ⚡ 快速命令参考

| 命令 | 说明 |
|------|------|
| `.\start_system.ps1` | 个人号一键启动 |
| `.\start_system.ps1 -Work` | 工作号一键启动 |
| `python start_all.py` | Python 版本启动 |
| `python start_all.py --work` | Python 工作号启动 |
| `./start.sh` | Linux/Mac 启动 |

## 🔧 端口配置

| 服务 | 端口 | 描述 |
|------|------|------|
| Nalin | 8000 | 智能回复 API |
| Ollama | 11434 | 本地 LLM |
| OpenClaw (Personal) | 18789 | 个人号自动化 |
| OpenClaw (Work) | 18790 | 工作号自动化 |

## 💡 提示

- 首次启动会自动配置 OpenClaw
- Nalin 需要提前启动 Ollama (`ollama serve`)
- 所有服务都在本机运行，无需外部依赖
- 日志会实时输出到控制台

## 🐛 故障排除

### Nalin 端口被占用
```bash
# 检查端口
netstat -ano | findstr :8000

# 杀死进程 (Windows)
taskkill /PID <PID> /F
```

### OpenClaw 无响应
- 检查 Bit Browser 是否已启动
- 检查 CDP 端口是否正确配置

### 代理无法连接
- 确认 Nalin 已启动
- 检查网络连接

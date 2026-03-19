# OpenClaw 安装与配置指南

## 快速安装

### Windows 系统（推荐使用 PowerShell）

```powershell
# 方式 1: 一键安装脚本
iwr -useb https://openclaw.ai/install.ps1 | iex

# 方式 2: 手动安装（需要 Node.js ≥22）
npm i -g openclaw
openclaw onboard
```

### 初始化配置

安装后会自动启动 onboarding 流程：

1. **风险确认** - 选择 `Yes` 继续
2. **启动模式** - 选择 `QuickStart`
3. **AI 供应商** - 配置你的大模型 API（支持国内外供应商）
   - 国外：OpenAI, Anthropic, Google
   - 国内：通义千问 (Qwen), MiniMax, 智谱 AI
4. **聊天工具** - 如果没有海外账号，选择 `Skip/None`
5. **网关端口** - 默认 `18789`（保持默认）
6. **Skills 选择** - 按空格选择需要的技能包，或直接跳过
7. **API Keys** - 根据需要配置，没有的选 `No`
8. **Hooks** - 可以全部开启（日志、会话记录等）

## 双账号配置（Personal + Work）

### 个人账号（端口 18789）

```powershell
# 设置配置目录
$env:OPENCLAW_CONFIG_DIR = "$env:USERPROFILE\.openclaw_personal"

# 首次配置
openclaw configure

# 启动
openclaw gateway start
```

### 工作账号（端口 18790）

```powershell
# 设置配置目录
$env:OPENCLAW_CONFIG_DIR = "$env:USERPROFILE\.openclaw_work"

# 首次配置（使用不同的端口）
openclaw configure
# 在配置时手动设置 Gateway Port 为 18790

# 启动
openclaw gateway start
```

## 常用命令

```bash
openclaw status              # 查看网关状态
openclaw gateway start       # 启动网关
openclaw gateway stop        # 停止网关
openclaw gateway restart     # 重启网关
openclaw health              # 健康检查
openclaw doctor              # 诊断与修复
openclaw configure           # 重新配置
openclaw logs --follow       # 查看实时日志
```

## 系统集成

安装完成后，你的系统架构如下：

```
默认浏览器 ← OpenClaw Gateway (18789/18790)
                     ↓
        whatsapp_nalin_openclaw.py
                     ↓
             Nalin API (8000)
                     ↓
             Ollama (11434)
```

## 启动完整系统

```powershell
# 个人账号
.\start_system.ps1

# 工作账号
.\start_system.ps1 -Work

# Python 跨平台
python start_all.py
```

## 故障排查

### OpenClaw 未安装

```
ERROR - OpenClaw not installed
Install with: npm i -g openclaw
Then run: openclaw onboard
```

**解决**：按照提示安装 OpenClaw

### Node.js 版本过低

```
ERROR - Node.js version must be ≥22
```

**解决**：升级 Node.js 到 22 或更高版本

### 端口被占用

```
ERROR - Port 18789 already in use
```

**解决**：
```powershell
# 查看占用端口的进程
netstat -ano | findstr :18789

# 停止现有 OpenClaw
openclaw gateway stop
```

## 云端部署（可选）

如果不想本地安装，可以使用云服务：

- **阿里云**: https://www.aliyun.com/activity/ecs/clawdbot
- **腾讯云**: https://cloud.tencent.com/developer/article/2624973

## 卸载

```powershell
# 完全卸载（包含所有数据）
openclaw uninstall --all --yes --non-interactive

# 仅删除状态文件
openclaw uninstall --state

# 仅删除工作区
openclaw uninstall --workspace

# 仅卸载服务
openclaw uninstall --service
```

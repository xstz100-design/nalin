# OpenClaw + Bit Browser + Ollama 柬埔寨多开配置指南

## 架构说明

```
┌─────────────────────────────────────────────────────────┐
│  Bit Browser (指纹浏览器)                                  │
│  ├─ 环境A: 个人号 → 本地代理端口 10001                      │
│  └─ 环境B: 工作号 → 本地代理端口 10002                      │
└─────────────────────────────────────────────────────────┘
           ↓ 代理转发                    ↓ 代理转发
┌──────────────────────┐      ┌──────────────────────┐
│  OpenClaw 实例 A      │      │  OpenClaw 实例 B      │
│  端口: 18789          │      │  端口: 18790          │
│  HTTP_PROXY=:10001   │      │  HTTP_PROXY=:10002   │
│  NO_PROXY=127.0.0.1  │      │  NO_PROXY=127.0.0.1  │
└──────────────────────┘      └──────────────────────┘
           ↓ 内网访问                  ↓ 内网访问
           └──────────┬────────────────┘
                      ↓
           ┌──────────────────────┐
           │  Ollama 本地模型       │
           │  端口: 11434           │
           │  qwen2.5-coder:7b     │
           └──────────────────────┘
```

## 配置步骤

### 1. Bit 浏览器配置

#### 1.1 创建多个浏览器环境
1. 打开 Bit Browser
2. 创建环境A（个人号）：
   - 名称：`WhatsApp-Personal`
   - 代理类型：Socks5/HTTP（根据你的代理商）
   - 代理地址：配置外网代理
   - 记录本地转发端口（通常是 `127.0.0.1:10001`）

3. 创建环境B（工作号）：
   - 名称：`WhatsApp-Work`
   - 代理类型：同上
   - 代理地址：配置另一个外网代理
   - 记录本地转发端口（通常是 `127.0.0.1:10002`）

#### 1.2 获取代理端口
```powershell
# 查看 Bit Browser 开启的本地代理端口
Get-NetTCPConnection | Where-Object {$_.LocalPort -match "10001|10002"} | Select-Object LocalPort, State
```

### 2. Ollama 本地模型配置

#### 2.1 安装 Ollama (如果未安装)
```powershell
# Windows 下载安装: https://ollama.com/download
# 或使用 winget
winget install Ollama.Ollama
```

#### 2.2 拉取中文代码模型
```powershell
# 推荐使用 qwen2.5-coder (适合柬埔寨网络环境)
ollama pull qwen2.5-coder:7b

# 或者使用更大的模型 (需要更好的硬件)
ollama pull qwen2.5-coder:14b
```

#### 2.3 验证 Ollama 运行
```powershell
# 检查端口
Get-NetTCPConnection -LocalPort 11434

# 测试 API
Invoke-WebRequest http://127.0.0.1:11434/api/tags
```

### 3. OpenClaw 安装

```powershell
# 方式 1: 全局安装
npm install -g openclaw

# 方式 2: 使用项目内的 OpenClaw
cd C:\Users\Administrator\Desktop\AWorld-main\aworld\examples\nalin_chatbot\openclaw-main
pnpm install
```

### 4. 多开配置

#### 4.1 创建实例 A 配置目录
```powershell
# 创建隔离的工作目录
mkdir C:\Users\Administrator\.openclaw_personal
```

#### 4.2 配置文件 A: `C:\Users\Administrator\.openclaw_personal\openclaw.json`
```json
{
  "agents": {
    "defaults": {
      "model": "ollama/qwen2.5-coder:7b",
      "temperature": 0.7,
      "systemPrompt": "你是一个专业的 AI 助手，使用中文回答问题。"
    }
  },
  "models": {
    "ollama/qwen2.5-coder:7b": {
      "endpoint": "http://127.0.0.1:11434/v1",
      "apiKey": "ollama"
    }
  },
  "gateway": {
    "mode": "local",
    "bind": "127.0.0.1",
    "port": 18789
  },
  "channels": {
    "whatsapp": {
      "enabled": true,
      "phone": "+855xxxxxxxxx"
    }
  }
}
```

#### 4.3 创建实例 B 配置目录
```powershell
mkdir C:\Users\Administrator\.openclaw_work
```

#### 4.4 配置文件 B: `C:\Users\Administrator\.openclaw_work\openclaw.json`
```json
{
  "agents": {
    "defaults": {
      "model": "ollama/qwen2.5-coder:7b",
      "temperature": 0.7,
      "systemPrompt": "你是一个专业的 AI 助手，使用中文回答问题。"
    }
  },
  "models": {
    "ollama/qwen2.5-coder:7b": {
      "endpoint": "http://127.0.0.1:11434/v1",
      "apiKey": "ollama"
    }
  },
  "gateway": {
    "mode": "local",
    "bind": "127.0.0.1",
    "port": 18790
  },
  "channels": {
    "whatsapp": {
      "enabled": true,
      "phone": "+855yyyyyyyyy"
    }
  }
}
```

### 5. 启动脚本

#### 5.1 实例 A 启动脚本: `start_openclaw_personal.ps1`
```powershell
# 设置环境变量
$env:OPENCLAW_HOME = "C:\Users\Administrator\.openclaw_personal"

# 核心：代理分流配置
$env:HTTP_PROXY = "http://127.0.0.1:10001"
$env:HTTPS_PROXY = "http://127.0.0.1:10001"
$env:NO_PROXY = "localhost,127.0.0.1,11434"

# 针对柬埔寨网络：防止 DNS 污染
$env:NODE_OPTIONS = "--dns-result-order=ipv4first"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "启动 OpenClaw 实例 A (个人号)" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "配置目录: $env:OPENCLAW_HOME" -ForegroundColor Yellow
Write-Host "网关端口: 18789" -ForegroundColor Yellow
Write-Host "代理端口: 10001 (Bit Browser)" -ForegroundColor Yellow
Write-Host "本地模型: Ollama (127.0.0.1:11434)" -ForegroundColor Yellow
Write-Host "======================================" -ForegroundColor Cyan

# 启动网关
openclaw gateway run --port 18789 --bind 127.0.0.1 --force
```

#### 5.2 实例 B 启动脚本: `start_openclaw_work.ps1`
```powershell
# 设置环境变量
$env:OPENCLAW_HOME = "C:\Users\Administrator\.openclaw_work"

# 核心：代理分流配置
$env:HTTP_PROXY = "http://127.0.0.1:10002"
$env:HTTPS_PROXY = "http://127.0.0.1:10002"
$env:NO_PROXY = "localhost,127.0.0.1,11434"

# 针对柬埔寨网络：防止 DNS 污染
$env:NODE_OPTIONS = "--dns-result-order=ipv4first"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "启动 OpenClaw 实例 B (工作号)" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "配置目录: $env:OPENCLAW_HOME" -ForegroundColor Yellow
Write-Host "网关端口: 18790" -ForegroundColor Yellow
Write-Host "代理端口: 10002 (Bit Browser)" -ForegroundColor Yellow
Write-Host "本地模型: Ollama (127.0.0.1:11434)" -ForegroundColor Yellow
Write-Host "======================================" -ForegroundColor Cyan

# 启动网关
openclaw gateway run --port 18790 --bind 127.0.0.1 --force
```

### 6. 一键启动所有服务

#### `start_all_openclaw.ps1`
```powershell
Write-Host "========================================" -ForegroundColor Magenta
Write-Host "OpenClaw 柬埔寨多开环境启动" -ForegroundColor Magenta
Write-Host "========================================" -ForegroundColor Magenta

# 1. 检查 Ollama
Write-Host "`n[1/4] 检查 Ollama..." -ForegroundColor Cyan
try {
    $ollama = Invoke-WebRequest http://127.0.0.1:11434/api/tags -UseBasicParsing
    Write-Host "✅ Ollama 运行正常" -ForegroundColor Green
} catch {
    Write-Host "❌ Ollama 未运行，请先启动 Ollama" -ForegroundColor Red
    exit 1
}

# 2. 检查 Bit Browser 代理端口
Write-Host "`n[2/4] 检查 Bit Browser 代理端口..." -ForegroundColor Cyan
$port10001 = Get-NetTCPConnection -LocalPort 10001 -ErrorAction SilentlyContinue
$port10002 = Get-NetTCPConnection -LocalPort 10002 -ErrorAction SilentlyContinue

if ($port10001) {
    Write-Host "✅ 代理端口 10001 已开启" -ForegroundColor Green
} else {
    Write-Host "⚠️  代理端口 10001 未开启，请检查 Bit Browser 环境A" -ForegroundColor Yellow
}

if ($port10002) {
    Write-Host "✅ 代理端口 10002 已开启" -ForegroundColor Green
} else {
    Write-Host "⚠️  代理端口 10002 未开启，请检查 Bit Browser 环境B" -ForegroundColor Yellow
}

# 3. 启动 OpenClaw 实例 A
Write-Host "`n[3/4] 启动 OpenClaw 实例 A (个人号)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-File", "C:\Users\Administrator\Desktop\AWorld-main\start_openclaw_personal.ps1"
Start-Sleep -Seconds 3

# 4. 启动 OpenClaw 实例 B
Write-Host "`n[4/4] 启动 OpenClaw 实例 B (工作号)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-File", "C:\Users\Administrator\Desktop\AWorld-main\start_openclaw_work.ps1"
Start-Sleep -Seconds 3

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "✅ 所有服务已启动！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host "`n实例 A: http://127.0.0.1:18789" -ForegroundColor Cyan
Write-Host "实例 B: http://127.0.0.1:18790" -ForegroundColor Cyan
Write-Host "`n查看状态: openclaw channels status" -ForegroundColor Yellow
```

## 验证和测试

### 7.1 验证代理分流
```powershell
# 在实例 A 的窗口中测试
$env:OPENCLAW_HOME = "C:\Users\Administrator\.openclaw_personal"
$env:HTTP_PROXY = "http://127.0.0.1:10001"
$env:NO_PROXY = "localhost,127.0.0.1,11434"

# 测试外网访问 (应该走代理)
Invoke-WebRequest https://ipinfo.io/ip

# 测试本地模型 (应该走内网)
Invoke-WebRequest http://127.0.0.1:11434/api/tags
```

### 7.2 验证 OpenClaw 状态
```powershell
# 实例 A
$env:OPENCLAW_HOME = "C:\Users\Administrator\.openclaw_personal"
openclaw channels status --probe

# 实例 B
$env:OPENCLAW_HOME = "C:\Users\Administrator\.openclaw_work"
openclaw channels status --probe
```

### 7.3 测试对话
```powershell
# 通过 API 测试
Invoke-WebRequest http://127.0.0.1:18789/api/chat `
    -Method POST `
    -ContentType "application/json" `
    -Body '{"message":"你好，测试一下"}'
```

## 柬埔寨特定优化

### 8.1 DNS 优化
如果遇到 DNS 污染问题，在每个启动脚本中添加：
```powershell
$env:NODE_OPTIONS = "--dns-result-order=ipv4first --max-old-space-size=4096"
```

### 8.2 代理超时设置
在 `openclaw.json` 中添加：
```json
{
  "gateway": {
    "timeout": 30000,
    "keepAlive": true
  }
}
```

### 8.3 Session 冲突避免
⚠️ **重要**：不要同时在 Bit Browser 和 OpenClaw 中操作同一个 WhatsApp 账号！

## 故障排除

### 问题 1: 代理不生效
```powershell
# 检查环境变量
Get-ChildItem Env: | Where-Object {$_.Name -match "PROXY"}

# 验证代理端口
Test-NetConnection -ComputerName 127.0.0.1 -Port 10001
```

### 问题 2: Ollama 无法访问
```powershell
# 检查 NO_PROXY 设置
echo $env:NO_PROXY

# 确认 Ollama 进程
Get-Process ollama -ErrorAction SilentlyContinue
```

### 问题 3: 端口冲突
```powershell
# 查找占用端口的进程
Get-NetTCPConnection -LocalPort 18789, 18790 | Select-Object LocalPort, OwningProcess

# 强制停止
Stop-Process -Id <PID> -Force
```

## 进阶：集成 AWorld Nalin MAS

可以将 OpenClaw 作为 AWorld 的前端通道：

```json
{
  "channels": {
    "whatsapp": {
      "enabled": true,
      "backend": "http://localhost:8002/chat"
    }
  }
}
```

这样 OpenClaw 负责 WhatsApp 通道，Nalin MAS 负责 AI 对话逻辑。

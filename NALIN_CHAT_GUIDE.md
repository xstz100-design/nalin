# Nalin 交互式对话测试指南

## 问题诊断与解决

### 问题1: 显示 "Unknown" 而不是用户名
**原因**: 用户名未正确设置
**解决方案**: 
- 启动时会提示输入您的名字
- 如果直接回车，默认使用"朋友"作为称呼
- Nalin会在对话中使用您提供的名字

### 问题2: 回复"Thanks for asking, Unknown!"  
**原因**: Ollama服务未运行，Nalin无法连接LLM模型
**解决方案**:
1. 启动Ollama服务:
   ```powershell
   ollama serve
   ```
2. 或使用自动启动脚本:
   ```powershell
   .\start_nalin_chat.ps1
   ```

### 问题3: 回复内容不合理
**原因**: 
- LLM模型连接失败，使用了fallback消息
- 或者Director/Actor模型输出异常

**解决方案**:
1. 确保Ollama正在运行
2. 检查所需模型是否已安装:
   ```powershell
   ollama list
   ```
3. 如果缺少模型，安装推荐模型:
   ```powershell
   ollama pull llama3
   # 或
   ollama pull qwen2.5
   ```

## 快速启动

### 方法1: 使用启动脚本（推荐）
```powershell
.\start_nalin_chat.ps1
```
脚本会自动:
- 检查Ollama是否运行
- 提示安装缺失的模型
- 启动交互式对话

### 方法2: 手动启动
```powershell
# 步骤1: 启动Ollama（新窗口）
ollama serve

# 步骤2: 启动Nalin（当前窗口）
python nalin_chat_interactive.py
```

## 使用说明

### 基本命令
- **直接输入消息** → 与Nalin对话
- **quit** 或 **exit** → 退出程序
- **clear** → 清除对话历史
- **stats** → 查看对话统计

### 对话示例
```
👤 你: 你好
🌸 Nalin: Hi! I'm Nalin from Bangkok 😊 I sent you our latest event info earlier, did you get it?

👤 你: 还没收到呢
🌸 Nalin: Oh no! What's your email? I'll resend it right away!

👤 你: stats

📊 对话统计:
   - 对话轮数: 2
   - 历史记录: 4 条
   - 当前阶段: ice_breaking
```

## 系统要求

1. **Python 3.11+**
2. **Ollama** 
   - 安装: https://ollama.com/download
   - 启动: `ollama serve`
3. **LLM模型** (至少一个):
   - llama3:latest
   - llama3.1:latest
   - qwen2.5:latest

## 故障排除

### Ollama连接失败
**症状**: `ConnectionRefusedError`, `Failed to generate response`
**解决**:
```powershell
# 检查Ollama是否运行
Get-Process ollama

# 如果没运行，启动它
ollama serve
```

### 模型未找到
**症状**: `model not found`, `pull model first`
**解决**:
```powershell
# 查看已安装模型
ollama list

# 安装推荐模型
ollama pull llama3
```

### 回复太慢
**可能原因**:
- 本地模型太大，推理慢
- CPU性能不足

**解决**:
1. 使用更小的模型:
   ```powershell
   ollama pull llama3:8b
   ```
2. 或使用API模式（需要配置OpenAI/Claude API密钥）

## 两种测试模式对比

| 特性 | 交互式命令行 | API服务器 |
|------|-------------|----------|
| 启动方式 | `python nalin_chat_interactive.py` | `python -m aworld.examples.nalin_chatbot.nalin_api_simple` |
| 适用场景 | 快速测试、调试 | 集成到其他应用 |
| 用户界面 | 命令行输入/输出 | HTTP POST请求 |
| 多用户 | 单用户 | 支持多用户会话 |
| 统计功能 | 输入`stats`查看 | GET `/stats` 端点 |
| 历史管理 | 输入`clear`清除 | DELETE `/session/{user_id}` |

## 下一步

- 查看 [PROMPT_ENGINEERING_GUIDE.md](docs/PROMPT_ENGINEERING_GUIDE.md) 了解提示词优化
- 查看 [INTEGRATION_GUIDE.md](docs/INTEGRATION_GUIDE.md) 了解系统集成
- 查看 [OPTIMIZATION_COMPLETE_REPORT.md](docs/OPTIMIZATION_COMPLETE_REPORT.md) 了解系统优化详情

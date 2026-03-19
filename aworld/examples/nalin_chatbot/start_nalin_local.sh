#!/bin/bash
# Nalin 本地模型增强版启动脚本

echo "╔════════════════════════════════════════════════════════╗"
echo "║           🌸 Nalin AI 助手 - 本地模型版               ║"
echo "║                 启动脚本                              ║"
echo "╚════════════════════════════════════════════════════════╝"

# 检查环境变量
echo "📋 检查环境配置..."

# 设置默认值
export OLLAMA_BASE_URL=${OLLAMA_BASE_URL:-"http://localhost:11434"}
export LOCAL_MODEL=${LOCAL_MODEL:-"llama3.1:8b"}
export PROFILER_MODEL=${PROFILER_MODEL:-"profiler-nalin"}
export DIRECTOR_MODEL=${DIRECTOR_MODEL:-"director-nalin"}

echo "  ✓ Ollama 服务: $OLLAMA_BASE_URL"
echo "  ✓ 本地模型: $LOCAL_MODEL"
echo "  ✓ Profiler 模型: $PROFILER_MODEL"
echo "  ✓ Director 模型: $DIRECTOR_MODEL"

# 检查 Ollama 连接
echo ""
echo "🔗 检查 Ollama 连接..."
if curl -s "$OLLAMA_BASE_URL/api/tags" > /dev/null 2>&1; then
    echo "  ✅ Ollama 服务可用"
else
    echo "  ⚠️  Ollama 服务不可用"
    echo "  💡 请确保 Ollama 正在运行: ollama serve"
fi

# 启动 FastAPI 服务器
echo ""
echo "🚀 启动 Nalin API 服务器..."
echo "   Web UI 地址: http://localhost:8002"
echo "   按 CTRL+C 停止服务"
echo ""

cd "$(dirname "$0")"
python -m uvicorn nalin_api_server_enhanced:app \
    --host 0.0.0.0 \
    --port 8002 \
    --reload \
    --log-level info

echo ""
echo "✋ 服务已停止"

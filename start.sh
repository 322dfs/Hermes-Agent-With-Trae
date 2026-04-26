#!/bin/bash

echo "=========================================="
echo "  Hermes Agent 启动中..."
echo "=========================================="

if [ -z "$OPENAI_API_KEY" ]; then
    echo "警告: OPENAI_API_KEY 未设置"
    echo "请设置环境变量 OPENAI_API_KEY"
    echo ""
    echo "设置方法:"
    echo "  export OPENAI_API_KEY=your_api_key"
    echo ""
fi

if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "警告: ANTHROPIC_API_KEY 未设置"
    echo "请设置环境变量 ANTHROPIC_API_KEY"
    echo ""
fi

if [ -z "$GOOGLE_API_KEY" ]; then
    echo "警告: GOOGLE_API_KEY 未设置"
    echo "请设置环境变量 GOOGLE_API_KEY"
    echo ""
fi

mkdir -p /workspace/hermes-data
mkdir -p /workspace/workspace

echo ""
echo "Hermes Agent 环境信息:"
echo "  - Python: $(python --version)"
echo "  - 工作目录: /workspace"
echo "  - 数据目录: /workspace/hermes-data"
echo ""
echo "=========================================="
echo "  启动完成！"
echo "=========================================="

exec /bin/bash
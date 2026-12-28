#!/bin/bash

echo "╔════════════════════════════════════════╗"
echo "║  TrendRadar MCP Server (HTTP 模式)    ║"
echo "╚════════════════════════════════════════╝"
echo ""

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo "❌ [错误] 虚拟环境未找到"
    echo "请先运行 ./setup-mac.sh 进行部署"
    echo ""
    exit 1
fi

# 默认只监听本机。需要远程访问时设置 MCP_HOST=0.0.0.0，并且必须设置 MCP_AUTH_TOKEN
MCP_HOST="${MCP_HOST:-127.0.0.1}"

echo "[模式] HTTP (监听 ${MCP_HOST})"
echo "[地址] http://localhost:3333/mcp"
echo "[提示] 按 Ctrl+C 停止服务"
echo ""

uv run python -m mcp_server.server --transport http --host "$MCP_HOST" --port 3333

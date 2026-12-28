@echo off
chcp 65001 >nul

echo ============================================================
echo   TrendRadar MCP Server (HTTP 模式)
echo ============================================================
echo.

REM 检查虚拟环境
if not exist ".venv\Scripts\python.exe" (
    echo ❌ [错误] 虚拟环境未找到
    echo 请先运行 setup-windows.bat 或 setup-windows-en.bat 进行部署
    echo.
    pause
    exit /b 1
)

REM 默认只监听本机。需要远程访问时设置 MCP_HOST=0.0.0.0，并且必须设置 MCP_AUTH_TOKEN
if "%MCP_HOST%"=="" set "MCP_HOST=127.0.0.1"

echo [模式] HTTP (监听 %MCP_HOST%)
echo [地址] http://localhost:3333/mcp
echo [提示] 按 Ctrl+C 停止服务
echo.

uv run python -m mcp_server.server --transport http --host %MCP_HOST% --port 3333

pause

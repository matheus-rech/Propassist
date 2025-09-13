@echo off
echo 启动 MCP 服务器...

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 直接使用 mcp 命令运行
mcp dev websearch_server.py

pause
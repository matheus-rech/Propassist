@echo off
echo Starting MCP server...

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run using mcp command directly
mcp dev websearch_server.py

pause
@echo off
echo Installing MCP dependencies...

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install MCP with CLI support
echo Installing MCP with CLI features...
pip install "mcp[cli]"

REM Install additional required dependencies
echo Installing additional dependencies...
pip install typer rich shellingham

echo Installation completed successfully!
echo You can now run: mcp dev websearch_server.py
pause
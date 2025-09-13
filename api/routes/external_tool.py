from fastapi import APIRouter
import json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from model.response import ApiResponse

router = APIRouter(
    prefix="/tool",
    tags=["tool"],
)

session = None

async def initialize_mcp_session():
    """初始化 MCP 服务器连接"""
    global session
    try:
        http_transport = await streamablehttp_client(url="http://localhost:8000")
        read, write, _ = http_transport
        session = ClientSession(read, write)
        await session.initialize()
        print("MCP 服务器连接成功")
        return session
    except Exception as e:
        print(f"MCP 服务器连接失败: {e}")
        return None

@router.on_event("startup")
async def startup_event():
    """启动时连接 MCP 服务器"""
    await initialize_mcp_session()

@router.post("/list_external_tools")
async def list_external_tools():
    """列出所有可用的外部工具"""
    if not session:
        return {"error": "MCP 服务器未连接"}
    
    try:
        tools = await session.list_tools()
        return {"tools": [{"name": t.name, "description": t.description} for t in tools]}
    except Exception as e:
        return {"error": f"获取工具列表失败: {str(e)}"}

@router.post("/call_external_tool")
async def call_external_tool(tool_name: str, arguments: str):
    """调用外部工具"""
    if not session:
        return {"error": "MCP 服务器未连接"}
    
    try:
        args_dict = json.loads(arguments)
        
        result = await session.call_tool(tool_name, args_dict)
        
        text_result = ""
        for content in result.content:
            if hasattr(content, 'text'):
                text_result += content.text + "\n"
        
        return {"result": text_result.strip()}
        
    except Exception as e:
        return {"error": f"工具调用失败: {str(e)}"}

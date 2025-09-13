from fastapi import APIRouter

from model.response import ApiResponse

router = APIRouter(
    prefix="/tool",
    tags=["tool"],
)

# 在这里初始化 MCP 服务器

@router.post("/list_external_tools")
async def list_external_tools():
    pass

@router.post("/call_external_tool")
async def call_external_tool(tool_name: str, arguments: str):
    pass


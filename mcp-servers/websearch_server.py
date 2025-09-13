import os
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

#读取密钥
BOCHAAI_API_KEY = os.getenv("BOCHAAI_API_KEY")
if not BOCHAAI_API_KEY:
    raise ValueError("请设置 BOCHAAI_API_KEY 环境变量")

mcp = FastMCP("websearch-bochaai")

BOCHAAI_SEARCH_URL = "https://api.bochaai.com/v1/web-search"

@mcp.tool()
async def web_search(
    query: str, 
    count: int = 10, 
    freshness: str = "noLimit", 
    summary: bool = False
) -> str:
    """使用BochaAI搜索引擎在互联网上搜索查询。
    
    Args:
        query: 要搜索的查询词
        count: 返回结果的数量，范围1-50，默认10
        freshness: 时间范围：noLimit(默认), oneDay, oneWeek, oneMonth, oneYear
        summary: 是否显示文本摘要，默认false
    """
    return await search_web_via_bochaai(query, count, freshness, summary)

async def search_web_via_bochaai(query: str, count: int = 10, freshness: str = "noLimit", include_summary: bool = False) -> str:
    """调用 BochaAI 搜索 API"""
    headers = {
        "Authorization": f"Bearer {BOCHAAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 构建请求体
    payload = {
        "query": query,
        "count": count,
        "freshness": freshness,
        "summary": include_summary
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                BOCHAAI_SEARCH_URL, 
                headers=headers, 
                json=payload, 
                timeout=30.0
            )
            
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("code") != 200:
                error_msg = data.get("msg", "未知错误")
                return f"API错误: {error_msg} (代码: {data.get('code')})"
                
            search_data = data.get("data", {})
            return format_bochaai_results(search_data, query)
            
    except httpx.HTTPStatusError as e:
        return f"HTTP错误: {e.response.status_code} - {e.response.text}"
    except Exception as e:
        return f"请求失败: {str(e)}"

def format_bochaai_results(data: dict, query: str) -> str:
    """格式化 BochaAI API 的响应"""
    output = []
    
    query_context = data.get("queryContext", {})
    original_query = query_context.get("originalQuery", query)
    output.append(f"🔍 搜索查询: {original_query}")
    output.append("")
    
    web_pages = data.get("webPages", {})
    if web_pages:
        total_matches = web_pages.get("totalEstimatedMatches", 0)
        output.append(f"找到约 {total_matches} 条结果")
        output.append("")
        
        items = web_pages.get("value", [])
        if items:
            output.append("🌐 网页结果:")
            for idx, item in enumerate(items[:5], 1):  # 只显示前5个结果
                title = item.get("name", "无标题")
                url = item.get("url", "#")
                snippet = item.get("snippet", "无摘要")
                site_name = item.get("siteName")
                date_published = item.get("datePublished")
                
                output.append(f"{idx}. **{title}**")
                output.append(f"   📍 {url}")
                if site_name:
                    output.append(f"   🏢 来源: {site_name}")
                if date_published:
                    output.append(f"   📅 发布时间: {date_published}")
                output.append(f"   📝 {snippet}")
                
                summary = item.get("summary")
                if summary and summary != snippet:
                    output.append(f"   🔍 详细摘要: {summary}")
                
                output.append("")  
        
            # # 处理图片结果
            # images = data.get("images", {})
            # if images:
            #     image_items = images.get("value", [])
            #     if image_items:
            #         output.append("🖼️ 图片结果:")
            #         for idx, item in enumerate(image_items[:3], 1):  # 只显示前3个图片结果
            #             content_url = item.get("contentUrl")
            #             name = item.get("name", f"图片 {idx}")
            #             host_page = item.get("hostPageUrl")
                        
            #             if content_url:
            #                 output.append(f"{idx}. {name}")
            #                 output.append(f"   📷 [查看图片]({content_url})")
            #                 if host_page:
            #                     output.append(f"   🌐 [来源网页]({host_page})")
            #                 output.append("") 
    
    if len(output) <= 3: 
        output.append(f"未找到关于 '{query}' 的搜索结果。")
    
    return "\n".join(output)

server = mcp

if __name__ == "__main__":
    import asyncio
    from mcp.server.stdio import stdio_server
    
    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await mcp.run(read_stream, write_stream)
    
    asyncio.run(main())
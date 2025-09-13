import json
import logging
import sys
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from typing import Any
from urllib.parse import quote
import requests
import re

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stdout
)

load_dotenv()

#读取密钥
BOCHAAI_API_KEY = "sk-09b3bcd7f7e648efa2e36d5883004d05" #os.getenv("BOCHAAI_API_KEY")
if not BOCHAAI_API_KEY:
    raise ValueError("请设置 BOCHAAI_API_KEY 环境变量")

mcp = FastMCP("websearch-bochaai", port=9000)

BOCHAAI_SEARCH_URL = "https://api.bochaai.com/v1/web-search"

@mcp.tool()
async def web_search(
    query: str, 
    count: int = 10, 
    freshness: str = "noLimit", 
    summary: bool = False
) -> str:
    """使用BochaAI搜索引擎在互联网上搜索查询。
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
            logging.info(response.text)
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

COMMON_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    # "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0",
}

class Result:
    def __init__(self, isErr: bool = False, error: Any = None, result: Any = None):
        self.result = f"错误：{error}" if isErr else result
        self.error = error
        self.isErr = isErr
        pass

def get_dict_baike(keyword: str) -> Result:
    Tries = 3
    while(Tries > 0):
        res = requests.get(f"https://baike.baidu.com/api/openapi/BaikeLemmaCardApi?appid=379020&bk_key={quote(keyword)}", headers=COMMON_HEADERS)
        if (res.status_code != 200):
            return Result(isErr=True, error=f"status_code {res.status_code}")
        json = res.json()
        if (not isinstance(json, dict)):
            return Result(isErr=True, error=f"data error")
        if (json.get("abstract") == None):
            Tries -= 1
            continue
        return Result(result=json.get("abstract"))
    return Result(isErr=True, error=f"no data")

def get_dict_youdao(keyword: str) -> Result:
    res = requests.get(f"https://dict.youdao.com/jsonapi?q={quote(keyword)}", headers=COMMON_HEADERS)
    if (res.status_code != 200):
        return Result(isErr=True, error=f"status_code {res.status_code}")
    json = res.json()
    try:
        word = json['ce']['word']
        eng_seg = word[0]['trs'][0]['tr'][0]['l']['i']
        eng = ""
        for seg in eng_seg:
            if (isinstance(seg, str)):
                eng += seg
            elif (isinstance(seg, dict)):
                eng += seg['#text']
        tran = word[0]['trs'][0]['tr'][0]['l']['#tran']
        return Result(result=f"{eng}\n{tran}")
    except Exception as ex:
        return Result(isErr=True, error=f"{ex}")

def get_dict_termonline(keyword: str) -> Result:
    token_res = requests.get("https://umini.shujupie.com/eg.js", headers=COMMON_HEADERS)
    token = re.compile("[0-9a-f]{32}").findall(token_res.text)[0]
    res = requests.get(f"https://api.termonline.cn/main-serve/business/tm/tmWord/allSearch?term={quote(keyword)}&match=2&sources=&pubYears=&pageSize=10&pageNo=1", headers={**COMMON_HEADERS, "cookie": f"cna={token}"})
    if (res.status_code != 200):
        return Result(isErr=True, error=f"status_code {res.status_code}")
    json = res.json()
    try:
        wordList = json['result']['searchResult'][0]['result']['tmWordList']
        resultList=[]
        for word in wordList:
            resultList.append({
                "definition": word['definition'],
                "source": word['source'],
                "publishYear": word['publishYear'],
                "cn": word['cn'],
                "en": word['en'],
            })
        resultList.sort(key=lambda x : x['publishYear'])
        def render(item: dict):
            res = f"{item.get("cn")}：\n"
            if (item.get("en")):
                res += f"- 英文：{item.get("en")}\n"
            if (item.get("definition")):
                res += f"- 定义：{item.get("definition")}\n"
            if (item.get("source")):
                res += f"- 来源：{item.get("source")}\n"
            return res
        result = "\n".join([render(item) for item in resultList])
        return Result(result=result)
    except Exception as ex:
        return Result(isErr=True, error=f"{ex}")

def get_dict_unterm(keyword: str) -> Result:
    res = requests.post(f"https://conferences.unite.un.org/untermapi/api/term/search?query={quote(keyword)}&page=0", headers=COMMON_HEADERS, json={"searchTerm":keyword,"searchType":0,"searchLanguages":["en","zh"],"languagesDisplay":["en","zh"],"datasets":[],"bodies":[],"subjects":[],"recordTypes":[],"acronymSearch":True,"localDBSearch":True,"termTitleSearch":True,"phraseologySearch":False,"footnoteSearch":False,"fullTextSearch":False,"facetedSearch":False,"buildSubjectList":True})
    if (res.status_code != 200):
        return Result(isErr=True, error=f"status_code {res.status_code}")
    json = res.json()
    try:
        res = ""
        for result in json['results']:
            if (result['chinese'] is None):
                chn = "（暂无中文）"
            else:
                chn_def = result['chinese']['definition']
                chn = result['chinese']['terms']
                if (len(chn) > 0):
                    chn = chn[0]['term']
                else:
                    chn = "（暂无中文）"
            if (result['english'] is None):
                eng = None
            else:
                eng = result['english']['terms']
                if (len(eng) > 0):
                    eng = eng[0]['term']
            res += f"{chn}：\n"
            if (eng):
                res += f"- 英文：{eng}\n"
            if (chn_def):
                res += f"- 定义：{chn_def}\n"
            res += "\n"
        return Result(result=res)
    except Exception as ex:
        return Result(isErr=True, error=f"{ex}")

@mcp.tool()
def lookup_dictionary(
    query: str
) -> list:
    """使用聚合字典搜索在互联网上搜索词语。
    """
    funcs = [
        {
            "source": "百度百科",
            "func": get_dict_baike
        }, 
        {
            "source": "有道词典",
            "func": get_dict_youdao
        }, 
        {
            "source": "术语在线",
            "func": get_dict_termonline
        }, 
        {
            "source": "联合国术语数据库",
            "func": get_dict_unterm
        }
    ]
    results = []
    for func in funcs:
        tmp = func['func'](query)
        results.append({
            "source": func['source'],
            "isError": tmp.isErr,
            "content": tmp.result
        })
    logging.info(json.dumps(results))
    return results

if __name__ == "__main__":
    mcp.run(transport="streamable-http") 
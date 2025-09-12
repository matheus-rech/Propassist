import base64
from typing import Any
import urllib
from urllib.parse import quote
import requests
import re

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

if (__name__ == "__main__"):
    keyword = "DEI"
    print("【百度百科】")
    print(get_dict_baike(keyword).result)
    print("【有道词典】")
    print(get_dict_youdao(keyword).result)
    print("【术语在线】")
    print(get_dict_termonline(keyword).result)
    print("【联合国术语数据库】")
    print(get_dict_unterm(keyword).result)
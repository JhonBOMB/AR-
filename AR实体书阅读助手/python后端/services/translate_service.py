"""
翻译服务模块 - 百度翻译API
"""

import requests
import hashlib
import time
from utils.cache import cached

try:
    from config import (
        TRANSLATE_APP_ID,
        TRANSLATE_APP_KEY,
    )
except ImportError:
    TRANSLATE_APP_ID = None
    TRANSLATE_APP_KEY = None


@cached(ttl=None)  # 永久缓存翻译结果
def translate(word, from_lang="en", to_lang="zh"):
    """
    百度翻译API
    
    参数:
        word: 要翻译的单词
        from_lang: 源语言，默认"en"（英语）
        to_lang: 目标语言，默认"zh"（中文）
    
    返回:
        dict: {
            "word": "magic",
            "translation": "魔法，魔力",
            "phonetic": ""  # 百度翻译API不提供音标，需要其他服务
        }
    """
    if not all([TRANSLATE_APP_ID, TRANSLATE_APP_KEY]):
        raise ValueError("请先配置百度翻译的APP_ID和APP_KEY")
    
    url = "https://fanyi-api.baidu.com/api/trans/vip/translate"
    
    # 生成签名
    salt = str(int(time.time() * 1000))
    sign_str = f"{TRANSLATE_APP_ID}{word}{salt}{TRANSLATE_APP_KEY}"
    sign = hashlib.md5(sign_str.encode("utf-8")).hexdigest()
    
    params = {
        "q": word,
        "from": from_lang,
        "to": to_lang,
        "appid": TRANSLATE_APP_ID,
        "salt": salt,
        "sign": sign,
    }
    
    try:
        # 禁用代理，直接连接
        proxies = {
            'http': None,
            'https': None,
        }
        
        # 增加重试机制
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get(url, params=params, timeout=30, proxies=proxies)
                response.raise_for_status()
                break
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError, requests.exceptions.SSLError) as e:
                if attempt == max_retries - 1:
                    raise Exception(f"连接翻译服务器失败 (重试{max_retries}次): {str(e)}")
                time.sleep(1)  # 失败后等待1秒
                continue
                
        result = response.json()
        
        if "error_code" in result:
            raise Exception(f"翻译失败: {result.get('error_msg', '未知错误')}")
        
        # 解析结果
        trans_result = result.get("trans_result", [])
        if trans_result:
            translation = trans_result[0].get("dst", "")
            return {
                "word": word,
                "translation": translation,
                "phonetic": "",  # 百度翻译不提供音标
            }
        else:
            raise Exception("翻译结果为空")
            
    except requests.RequestException as e:
        raise Exception(f"调用翻译API失败: {str(e)}")


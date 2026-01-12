"""
AI 伴读服务
调用大模型进行书籍内容对话
"""
import requests
import json
try:
    from config import LLM_API_KEY, LLM_API_BASE_URL, LLM_MODEL_NAME
except ImportError:
    LLM_API_KEY = ""
    LLM_API_BASE_URL = ""
    LLM_MODEL_NAME = ""

def chat_with_book(book_info, messages):
    """
    与书籍对话
    
    Args:
        book_info (dict): 书籍信息 {title, author, summary...}
        messages (list): 对话历史 [{"role": "user", "content": "..."}]
        
    Returns:
        generator: 流式返回回答
    """
    if not LLM_API_KEY:
        return "请先在后端 config.py 中配置 LLM_API_KEY"

    # 构造 System Prompt
    system_prompt = f"""你现在是书籍《{book_info.get('title', '未知')}》的智能伴读。
作者是：{book_info.get('author', '未知')}。
简介：{book_info.get('summary', '暂无')}。

请你扮演这本书的"书灵"或书中主角，与读者进行对话。
你需要：
1. 深入浅出地解答读者关于本书内容的疑问。
2. 引导读者发现书中的精彩细节。
3. 语气要符合书籍的风格（例如：如果是科幻小说，语气可以理性、神秘；如果是童话，语气要亲切、活泼）。
4. 始终保持沉浸感，不要跳出角色。

现在，读者向你提问了。"""

    # 组合为完整 prompt
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    
    url = f"{LLM_API_BASE_URL}/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LLM_API_KEY}"
    }
    payload = {
        "model": LLM_MODEL_NAME,
        "messages": full_messages,
        "stream": False,  # 关闭流式响应，提高稳定性
        "temperature": 0.7
    }
    
    
    from requests.adapters import HTTPAdapter
    from requests.packages.urllib3.util.retry import Retry
    
    try:
        # 使用 Session 并配置重试策略
        session = requests.Session()
        retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
        session.mount('https://', HTTPAdapter(max_retries=retries))
        
        # verify=False 解决SSL握手失败，timeout=60 防止超时
        response = session.post(url, headers=headers, json=payload, timeout=60, verify=False)
        
        if response.status_code != 200:
            return f"AI 服务响应错误: {response.text}"

        result = response.json()
        content = result['choices'][0]['message']['content']
        return content
                        
    except Exception as e:
        error_msg = str(e)
        if "handshake" in error_msg or "EOF" in error_msg:
             return f"连接 AI 服务失败: 网络不稳定或代理异常 ({error_msg})。请检查 VPN/代理设置。"
        return f"连接 AI 服务失败: {error_msg}"

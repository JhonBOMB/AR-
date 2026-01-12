"""
缓存工具模块
"""

from functools import wraps
import time


# 简单的内存缓存（生产环境建议使用Redis）
_cache = {}
_cache_expiry = {}


def cached(ttl=300):
    """
    缓存装饰器
    
    参数:
        ttl: 缓存过期时间（秒），默认300秒
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存key
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # 检查缓存是否有效
            if cache_key in _cache:
                expiry_time = _cache_expiry.get(cache_key, 0)
                if time.time() < expiry_time:
                    return _cache[cache_key]
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            _cache[cache_key] = result
            # 如果 ttl 为 None，设置一个非常大的过期时间（永久缓存）
            if ttl is None:
                _cache_expiry[cache_key] = time.time() + (365 * 24 * 3600 * 10)  # 10年
            else:
                _cache_expiry[cache_key] = time.time() + ttl
            
            return result
        
        return wrapper
    return decorator


def clear_cache(pattern=None):
    """
    清除缓存
    
    参数:
        pattern: 缓存key模式，如果为None则清除所有缓存
    """
    if pattern is None:
        _cache.clear()
        _cache_expiry.clear()
    else:
        keys_to_delete = [k for k in _cache.keys() if pattern in k]
        for key in keys_to_delete:
            _cache.pop(key, None)
            _cache_expiry.pop(key, None)


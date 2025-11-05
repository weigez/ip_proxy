# utils/redis_client.py
import redis
import json
import time


class RedisClient:
    def __init__(self, host='localhost', port=6379, db=0, password=None):
        self.redis_client = redis.Redis(
            host=host,
            port=port,
            db=db,
            password=password,
            decode_responses=True
        )

    def save_proxy(self, proxy_item):
        """保存代理到Redis"""
        proxy_key = f"proxy:{proxy_item['ip']}:{proxy_item['port']}"

        # 使用Hash存储代理详细信息
        proxy_data = {
            'ip': proxy_item['ip'],
            'port': proxy_item['port'],
            'anonymity': proxy_item.get('anonymity', ''),
            'protocol': proxy_item.get('protocol', ''),
            'location': proxy_item.get('location', ''),
            'speed': proxy_item.get('speed', ''),
            'validate_time': proxy_item.get('validate_time', ''),
            'source': proxy_item.get('source', ''),
            'created_time': proxy_item.get('created_time', time.time())
        }

        # 保存到Hash
        self.redis_client.hset(proxy_key, mapping=proxy_data)

        # 添加到有序集合，分数为时间戳（用于排序和清理）
        self.redis_client.zadd('proxies:all', {proxy_key: time.time()})

        # 按协议分类
        protocol = proxy_item.get('protocol', '').lower()
        if 'http' in protocol:
            self.redis_client.zadd('proxies:http', {proxy_key: time.time()})
        if 'https' in protocol:
            self.redis_client.zadd('proxies:https', {proxy_key: time.time()})

    def get_proxy_count(self):
        """获取代理总数"""
        return self.redis_client.zcard('proxies:all')

    def clear_old_proxies(self, hours=24):
        """清理指定小时前的代理"""
        cutoff_time = time.time() - hours * 3600
        old_proxies = self.redis_client.zrangebyscore('proxies:all', 0, cutoff_time)

        for proxy_key in old_proxies:
            # 从所有集合中删除
            self.redis_client.zrem('proxies:all', proxy_key)
            self.redis_client.zrem('proxies:http', proxy_key)
            self.redis_client.zrem('proxies:https', proxy_key)
            # 删除Hash数据
            self.redis_client.delete(proxy_key)

        return len(old_proxies)
# pipelines.py
from scrapy_proxy.utils.redis_client import RedisClient
import logging

logger = logging.getLogger(__name__)


class RedisPipeline:
    def __init__(self, redis_host, redis_port, redis_db, redis_password):
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_db = redis_db
        self.redis_password = redis_password
        self.redis_client = None

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            redis_host=crawler.settings.get('REDIS_HOST', 'localhost'),
            redis_port=crawler.settings.get('REDIS_PORT', 6379),
            redis_db=crawler.settings.get('REDIS_DB', 0),
            redis_password=crawler.settings.get('REDIS_PASSWORD', None)
        )

    def open_spider(self, spider):
        """Spider开启时初始化Redis连接"""
        self.redis_client = RedisClient(
            host=self.redis_host,
            port=self.redis_port,
            db=self.redis_db,
            password=self.redis_password
        )
        logger.info("Redis连接已建立")

    def close_spider(self, spider):
        """Spider关闭时清理旧代理"""
        cleaned_count = self.redis_client.clear_old_proxies(hours=24)
        logger.info(f"清理了 {cleaned_count} 个过期代理")

        total_count = self.redis_client.get_proxy_count()
        logger.info(f"当前Redis中共有 {total_count} 个有效代理")

    def process_item(self, item, spider):
        """处理每个Item"""
        try:
            self.redis_client.save_proxy(dict(item))
            logger.debug(f"保存代理: {item['ip']}:{item['port']}")
        except Exception as e:
            logger.error(f"保存代理失败: {e}")

        return item
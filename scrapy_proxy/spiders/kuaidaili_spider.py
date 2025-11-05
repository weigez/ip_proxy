# spiders/kuaidaili_spider.py
import scrapy
import json
import requests
from scrapy_proxy.items import ProxyItem
import time


class KuaidailiSpider(scrapy.Spider):
    name = 'kuaidaili'
    allowed_domains = ['kdlapi.com']

    def __init__(self, secret_id=None, signature=None, *args, **kwargs):
        super(KuaidailiSpider, self).__init__(*args, **kwargs)
        self.secret_id = secret_id or 'opj5dpj9qjto63ovz48j'
        self.signature = signature or 'jtyhs2p8k50wnzt2jpupvjo149oociki'
        self.api_url = 'https://dps.kdlapi.com/api/getdps/'

    def start_requests(self):
        """使用API获取代理，不再爬取网页"""
        self.logger.info("开始通过API获取快代理...")

        # 一次性获取多个代理
        params = {
            'secret_id': self.secret_id,
            'signature': self.signature,
            'num': 1,  # 一次获取50个，根据你的套餐调整
            'format': 'json',
            'sep': 1
        }

        yield scrapy.Request(
            url=self.build_api_url(params),
            callback=self.parse_api,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )

    def build_api_url(self, params):
        """构建API URL"""
        from urllib.parse import urlencode
        return f"{self.api_url}?{urlencode(params)}"

    def parse_api(self, response):
        """解析API响应"""
        try:
            data = json.loads(response.text)

            if data['code'] == 0:
                proxy_list = data['data']['proxy_list']
                order_left_count = data['data']['order_left_count']

                self.logger.info(f"API返回 {len(proxy_list)} 个代理，剩余次数: {order_left_count}")

                for proxy in proxy_list:
                    item = ProxyItem()
                    ip, port = proxy.split(':')

                    item['ip'] = ip
                    item['port'] = port
                    item['anonymity'] = '高匿名'  # 付费代理通常是高匿名
                    item['protocol'] = 'HTTPS'  # 可以根据需要调整
                    item['location'] = '未知'  # API可能不提供位置信息
                    item['speed'] = '未知'
                    item['validate_time'] = time.strftime('%Y-%m-%d %H:%M:%S')
                    item['source'] = 'kuaidaili_api'
                    item['created_time'] = time.time()

                    yield item
            else:
                self.logger.error(f"API返回错误: {data['msg']}")

        except Exception as e:
            self.logger.error(f"解析API响应失败: {e}")
# items.py
import scrapy

class ProxyItem(scrapy.Item):
    ip = scrapy.Field()          # IP地址
    port = scrapy.Field()        # 端口
    anonymity = scrapy.Field()   # 匿名度
    protocol = scrapy.Field()    # 协议类型
    location = scrapy.Field()    # 地理位置
    speed = scrapy.Field()       # 响应速度
    validate_time = scrapy.Field() # 验证时间
    source = scrapy.Field()      # 来源
    created_time = scrapy.Field() # 创建时间
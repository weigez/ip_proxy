# run_spider.py
# 运行脚本
from scrapy.cmdline import execute
import sys
import os


def main():
    # 添加项目路径
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))

    # 运行爬虫
    execute(['scrapy', 'crawl', 'kuaidaili'])


if __name__ == '__main__':
    main()
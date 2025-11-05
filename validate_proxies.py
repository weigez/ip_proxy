#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
代理验证脚本 - 精简优化版
随机抽取Redis中的代理测试可用性，不可用的自动移除
"""

import redis
import requests
import time
import random
from concurrent.futures import ThreadPoolExecutor

# 禁用SSL警告
try:
    from requests.packages.urllib3.exceptions import InsecureRequestWarning

    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
except:
    pass


class ProxyValidator:
    def __init__(self, redis_host='localhost', redis_port=6379, db=0, password=None):
        """初始化代理验证器"""
        self.redis_client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=db,
            password=password,
            decode_responses=True,
            socket_connect_timeout=5
        )

        # 快代理认证信息
        self.kdl_username = "d2612289905"
        self.kdl_password = "2hjc1viq"
        self.test_url = "https://dev.kdlapi.com/testproxy"

    def validate_single_proxy(self, proxy_key):
        """验证单个代理的可用性"""
        try:
            proxy_data = self.redis_client.hgetall(proxy_key)
            if not proxy_data:
                return False

            ip = proxy_data.get('ip', '')
            port = proxy_data.get('port', '')

            if not ip or not port:
                return False

            print(f"测试代理: {ip}:{port}")

            # 构建代理
            proxy_ip_port = f"{ip}:{port}"
            proxies = {
                "http": f"http://{self.kdl_username}:{self.kdl_password}@{proxy_ip_port}",
                "https": f"http://{self.kdl_username}:{self.kdl_password}@{proxy_ip_port}"
            }

            # 测试代理
            start_time = time.time()
            response = requests.get(
                self.test_url,
                proxies=proxies,
                timeout=10,
                verify=False
            )
            response_time = time.time() - start_time

            if response.status_code == 200:
                print(f"✅ 成功: {ip}:{port} 响应时间: {response_time:.2f}s")

                # 更新代理信息
                update_data = {
                    'last_validated': str(time.time()),
                    'response_time': f"{response_time:.2f}s",
                    'status': 'valid'
                }
                self.redis_client.hset(proxy_key, mapping=update_data)
                self.redis_client.zadd('proxies:valid', {proxy_key: time.time()})
                return True
            else:
                print(f"❌ 失败: {ip}:{port} 状态码: {response.status_code}")
                self._remove_invalid_proxy(proxy_key)
                return False

        except Exception as e:
            print(f"❌ 错误: {proxy_key} - {e}")
            self._remove_invalid_proxy(proxy_key)
            return False

    def _remove_invalid_proxy(self, proxy_key):
        """移除无效代理"""
        try:
            self.redis_client.zrem('proxies:all', proxy_key)
            self.redis_client.zrem('proxies:valid', proxy_key)
        except:
            pass

    def get_random_proxies(self, count=20):
        """随机抽取指定数量的代理"""
        try:
            all_proxies = self.redis_client.zrange('proxies:all', 0, -1)

            if not all_proxies:
                print("代理池为空")
                return []

            if count >= len(all_proxies):
                selected_proxies = all_proxies
            else:
                selected_proxies = random.sample(all_proxies, count)

            print(f"从 {len(all_proxies)} 个代理中随机抽取 {len(selected_proxies)} 个")
            return selected_proxies

        except Exception as e:
            print(f"获取代理失败: {e}")
            return []

    def validate_random_proxies(self, count=20, max_workers=10):
        """随机抽取并验证指定数量的代理"""
        print(f"开始验证 {count} 个代理...")
        start_time = time.time()

        proxy_keys = self.get_random_proxies(count)
        if not proxy_keys:
            return 0, 0

        valid_count = 0

        # 使用线程池批量验证
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            results = list(executor.map(self.validate_single_proxy, proxy_keys))
            valid_count = sum(results)

        elapsed_time = time.time() - start_time
        total = len(proxy_keys)
        success_rate = (valid_count / total) * 100 if total > 0 else 0

        print(f"\n验证完成!")
        print(f"耗时: {elapsed_time:.2f}秒")
        print(f"测试代理: {total}个")
        print(f"有效代理: {valid_count}个")
        print(f"无效代理: {total - valid_count}个")
        print(f"成功率: {success_rate:.1f}%")

        return valid_count, total

    def get_stats(self):
        """获取代理统计信息"""
        try:
            total = self.redis_client.zcard('proxies:all')
            # valid = self.redis_client.zcard('proxies:valid')

            return {
                'total': total,
                # 'valid': valid,
                # 'rate': f"{valid / total * 100:.1f}%" if total > 0 else "0%"
            }
        except:
            return {'total': 0, 'valid': 0, 'rate': "0%"}


def main():
    """主函数"""
    print("代理验证工具 - 随机测试模式")
    print("=" * 40)

    try:
        validator = ProxyValidator()
        validator.redis_client.ping()
        print("Redis连接成功")
    except Exception as e:
        print(f"Redis连接失败: {e}")
        return

    # 显示初始统计
    stats = validator.get_stats()
    print(f"初始统计: 总数 {stats['total']}")
    # print(f"初始统计: 总数 {stats['total']}, 有效 {stats['valid']}, 有效率 {stats['rate']}")
    print()

    # 测试参数
    test_count = 20
    max_workers = 10

    # 开始测试
    valid_count, total_tested = validator.validate_random_proxies(
        count=test_count,
        max_workers=max_workers
    )

    # 显示最终统计
    final_stats = validator.get_stats()
    print(f"\n最终统计: 有效数 {final_stats['total']}")
    # print(f"\n最终统计: 总数 {final_stats['total']}, 有效 {final_stats['valid']}, 有效率 {final_stats['rate']}")


if __name__ == '__main__':
    main()
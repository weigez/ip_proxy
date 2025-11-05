# get_proxies_from_api.py - 修正版
import requests
import json
import time
from scrapy_proxy.utils.redis_client import RedisClient


class KuaidailiAPI:
    def __init__(self, secret_id, signature, username, password):
        self.secret_id = secret_id
        self.signature = signature
        self.username = username
        self.password = password
        self.api_url = 'https://dps.kdlapi.com/api/getdps/'
        self.redis_client = RedisClient()

    def get_proxies(self, num=10):
        """从API获取代理"""
        params = {
            'secret_id': self.secret_id,
            'signature': self.signature,
            'num': num,
            'format': 'json',  # 确保返回JSON格式
            'sep': 1
        }

        try:
            response = requests.get(self.api_url, params=params, timeout=10)
            data = response.json()

            if data['code'] == 0:
                proxy_list = data['data']['proxy_list']
                order_left_count = data['data']['order_left_count']

                print(f"成功获取 {len(proxy_list)} 个代理")
                print(f"API剩余次数: {order_left_count}")

                return proxy_list
            else:
                print(f"API错误: {data['msg']}")
                return []

        except Exception as e:
            print(f"请求API失败: {e}")
            return []

    def test_proxy_connection(self, proxy_ip):
        """测试代理连接性"""
        try:
            # 使用用户名密码认证
            proxies = {
                "http": f"http://{self.username}:{self.password}@{proxy_ip}/",
                "https": f"http://{self.username}:{self.password}@{proxy_ip}/"
            }

            test_url = "https://httpbin.org/ip"
            response = requests.get(test_url, proxies=proxies, timeout=10)

            if response.status_code == 200:
                print(f"✅ 代理 {proxy_ip} 连接测试成功")
                return True
            else:
                print(f"❌ 代理 {proxy_ip} 连接测试失败，状态码: {response.status_code}")
                return False

        except Exception as e:
            print(f"❌ 代理 {proxy_ip} 连接测试异常: {e}")
            return False

    def save_proxies_to_redis(self, proxies):
        """保存代理到Redis"""
        saved_count = 0

        for proxy in proxies:
            try:
                ip_port = proxy  # 格式: "42.6.176.61:15120"
                ip, port = ip_port.split(':')

                # 测试代理连接性
                is_connectable = self.test_proxy_connection(ip_port)

                proxy_data = {
                    'ip': ip,
                    'port': port,
                    'anonymity': '高匿名',
                    'protocol': 'HTTP,HTTPS',  # 付费代理通常都支持
                    'location': '未知',
                    'speed': '未知',
                    'validate_time': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'source': 'kuaidaili_api',
                    'created_time': time.time(),
                    'status': 'valid' if is_connectable else 'invalid',
                    'username': self.username,  # 保存认证信息
                    'password': self.password,
                    'last_validated': time.time() if is_connectable else 0
                }

                self.redis_client.save_proxy(proxy_data)
                saved_count += 1

                print(f"保存代理: {ip_port} - {'✅ 可用' if is_connectable else '❌ 不可用'}")

            except Exception as e:
                print(f"保存代理 {proxy} 失败: {e}")

        return saved_count

    def run(self, num=20):
        """运行获取和保存流程"""
        print("=" * 50)
        print("从快代理API获取代理")
        print("=" * 50)

        # 获取代理
        proxies = self.get_proxies(num)

        if not proxies:
            print("获取代理失败")
            return

        # 保存到Redis
        saved_count = self.save_proxies_to_redis(proxies)

        print(f"成功保存 {saved_count} 个代理到Redis")

        # 显示统计
        total_count = self.redis_client.get_proxy_count()
        print(f"当前Redis中总代理数: {total_count}")


def main():
    # 你的API凭证
    SECRET_ID = 'o1lh97ry9ikgn8lymq1f'
    SIGNATURE = 'qysc5ivgfls4lbhps9fhpi4kp69ssloy'
    USERNAME = 'd2934322049'
    PASSWORD = '6psabbsb'

    api_client = KuaidailiAPI(SECRET_ID, SIGNATURE, USERNAME, PASSWORD)

    print("选择获取数量:")
    print("1. 2个代理")
    print("2. 20个代理")
    print("3. 50个代理")

    choice = input("请选择 (1-3): ").strip()

    if choice == '1':
        num = 2
    elif choice == '2':
        num = 20
    elif choice == '3':
        num = 50
    else:
        num = 20
        print("使用默认数量: 20")

    api_client.run(num)

    input("按 Enter 键退出...")


if __name__ == '__main__':
    main()
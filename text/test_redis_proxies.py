# test_redis_proxies.py - 测试Redis代理池中的代理
import redis
import requests
import json
import time


def test_redis_proxies():
    """测试Redis代理池中的代理可用性"""

    # Redis连接配置
    redis_config = {
        'host': 'localhost',
        'port': 6379,
        'db': 0,
        'password': None,  # 如果有密码请填写
        'decode_responses': True  # 返回字符串类型
    }

    # 代理池在Redis中的key名称
    proxy_key = "proxies:all"  # 根据你的实际key名称修改

    print("测试Redis代理池中的代理...")

    try:
        # 连接Redis
        r = redis.Redis(**redis_config)

        # 测试Redis连接
        r.ping()
        print("✅ Redis连接成功")

        # 获取代理总数
        proxy_count = r.zcard(proxy_key)
        print(f"Redis中代理总数: {proxy_count}")

        if proxy_count == 0:
            print("❌ 代理池为空")
            return

        # 获取最新添加的10个代理（分数最高的）
        proxies = r.zrevrange(proxy_key, 0, 9, withscores=True)  # 获取最后10个（最新添加的）

        print(f"\n开始测试最新添加的{len(proxies)}个代理...")

        success_count = 0
        failed_count = 0

        for i, (proxy, score) in enumerate(proxies, 1):
            print(f"\n--- 测试代理 {i}/{len(proxies)} ---")
            print(f"代理: {proxy}, 分数: {score}")

            # 测试代理可用性
            if test_single_proxy(proxy):
                success_count += 1
                print(f"✅ 代理 {proxy} 测试成功")

                # 可以更新代理分数（可选）
                # r.zadd(proxy_key, {proxy: score + 1})
            else:
                failed_count += 1
                print(f"❌ 代理 {proxy} 测试失败")

                # 可以降低代理分数或移除（可选）
                # r.zadd(proxy_key, {proxy: score - 1})
                # 如果分数过低，可以移除
                # if score <= 0:
                #     r.zrem(proxy_key, proxy)

            # 添加延迟，避免请求过快
            time.sleep(1)

        print(f"\n=== 测试结果 ===")
        print(f"总测试代理: {len(proxies)}")
        print(f"成功: {success_count}")
        print(f"失败: {failed_count}")
        print(f"成功率: {success_count / len(proxies) * 100:.2f}%")

    except redis.ConnectionError:
        print("❌ Redis连接失败，请检查配置")
    except Exception as e:
        print(f"❌ 测试失败: {e}")


def test_single_proxy(proxy):
    """测试单个代理的可用性"""
    # 快代理认证信息
    kdl_username = "d2934322049"
    kdl_password = "6psabbsb"
    try:
        # 构建代理字典
        proxies = {
            "http": f"http://{kdl_username}:{kdl_password}@{proxy}",
            "https": f"http://{kdl_username}:{kdl_password}@{proxy}"
        }

        # 测试URL - 可以根据需要修改
        test_urls = [
            "https://dev.kdlapi.com/testproxy",
            "https://www.baidu.com",
            "https://www.google.com"  # 如果需要测试国外代理
        ]

        # 选择测试URL
        test_url = test_urls[0]

        # 设置超时时间
        timeout = 10

        # 发送测试请求
        response = requests.get(test_url, proxies=proxies, timeout=timeout)

        # 检查响应状态
        if response.status_code == 200:
            # 对于httpbin.org/ip，可以验证返回的IP是否与代理IP一致
            if "httpbin.org/ip" in test_url:
                try:
                    response_data = response.json()
                    origin_ip = response_data.get('origin', '')
                    proxy_ip = proxy.split(':')[0]  # 提取代理IP部分

                    # 验证返回的IP是否与代理IP匹配
                    if proxy_ip in origin_ip:
                        print(f"   IP验证成功: {origin_ip}")
                    else:
                        print(f"   IP不匹配: 代理IP={proxy_ip}, 返回IP={origin_ip}")
                except:
                    pass

            return True
        else:
            return False

    except requests.exceptions.ConnectTimeout:
        print("   ⏰ 连接超时")
        return False
    except requests.exceptions.ProxyError:
        print("   🔌 代理错误")
        return False
    except requests.exceptions.SSLError:
        print("   🔐 SSL错误")
        return False
    except Exception as e:
        print(f"   请求失败: {e}")
        return False


def get_and_test_random_proxy():
    """获取并测试随机代理"""
    redis_config = {
        'host': 'localhost',
        'port': 6379,
        'db': 0,
        'password': None,
        'decode_responses': True
    }

    proxy_key = "proxy_pool"

    try:
        r = redis.Redis(**redis_config)

        # 获取随机代理
        proxies = r.zrevrange(proxy_key, 0, 1)  # 获取最高分代理
        if not proxies:
            print("❌ 没有可用的代理")
            return None

        proxy = proxies[0]
        print(f"测试随机代理: {proxy}")

        if test_single_proxy(proxy):
            print("✅ 代理可用")
            return proxy
        else:
            print("❌ 代理不可用")
            return None

    except Exception as e:
        print(f"❌ 获取代理失败: {e}")
        return None


if __name__ == '__main__':
    # 测试所有代理
    test_redis_proxies()

    print("\n" + "=" * 50)

    # 测试单个随机代理
    # get_and_test_random_proxy()
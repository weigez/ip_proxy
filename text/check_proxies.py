# check_proxies.py
# 查看Redis中的代理数据
import redis


def check_redis_proxies():
    r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

    # 获取所有代理
    proxy_keys = r.zrange('proxies:all', 0, -1)

    print(f"总代理数: {len(proxy_keys)}")
    print("\n前10个代理:")

    for i, key in enumerate(proxy_keys[:10]):
        proxy_data = r.hgetall(key)
        print(
            f"{i + 1}. {proxy_data.get('ip')}:{proxy_data.get('port')} - {proxy_data.get('protocol')} - {proxy_data.get('location')}")


if __name__ == '__main__':
    check_redis_proxies()
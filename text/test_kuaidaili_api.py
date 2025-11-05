# test_kuaidaili_api.py - 测试快代理API
import requests
import json


def test_kuaidaili_api():
    """测试快代理API连接"""
    # API参数
    secret_id = "opj5dpj9qjto63ovz48j"
    signature = "jtyhs2p8k50wnzt2jpupvjo149oociki"
    username = "d2612289905"
    password = "2hjc1viq"

    # 构建API URL
    api_url = f"https://dps.kdlapi.com/api/getdps/?secret_id={secret_id}&signature={signature}&num=1&format=json&sep=1"

    print("测试快代理API...")
    print(f"API URL: {api_url}")

    try:
        # 获取代理
        response = requests.get(api_url, timeout=10)
        data = response.json()

        print("API响应:")
        print(json.dumps(data, indent=2, ensure_ascii=False))

        if data['code'] == 0:
            proxy_ip = data['data']['proxy_list'][0]
            print(f"获取到代理: {proxy_ip}")

            # 测试代理连接
            proxies = {
                "http": f"http://{username}:{password}@{proxy_ip}/",
                "https": f"http://{username}:{password}@{proxy_ip}/"
            }

            test_url = "https://www.douyin.com/video/7544692293959617828"
            print(f"测试代理连接: {test_url}")

            test_response = requests.get(test_url, proxies=proxies, timeout=10)

            if test_response.status_code == 200:
                print("✅ 代理测试成功!")
                print(f"响应内容: {test_response.text}")
            else:
                print(f"❌ 代理测试失败，状态码: {test_response.status_code}")

        else:
            print(f"❌ API错误: {data['msg']}")

    except Exception as e:
        print(f"❌ 测试失败: {e}")


if __name__ == '__main__':
    test_kuaidaili_api()
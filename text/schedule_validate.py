# schedule_validate.py
# 定时验证
import schedule
import time
from validate_proxies import ProxyValidator


def simple_validate():
    """简单的验证任务"""
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 开始验证代理...")
    try:
        validator = ProxyValidator()

        # 使用正确的方法名
        valid_count, total_tested = validator.validate_random_proxies(count=20, max_workers=10)
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 验证完成，测试 {total_tested} 个代理，有效代理: {valid_count}")

        # 显示统计信息
        stats = validator.get_stats()
        print(
            f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 当前统计: 总数 {stats['total']}, 有效 {stats['valid']}, 有效率 {stats['rate']}")

    except Exception as e:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 验证失败: {e}")


# 设置定时任务
schedule.every(30).minutes.do(simple_validate)  # 每30分钟
# schedule.every().hour.do(simple_validate)       # 每小时
# schedule.every().day.at("10:30").do(simple_validate)  # 每天10:30

print("定时验证程序已启动...")
print("每30分钟验证一次代理")

# 立即执行一次
simple_validate()

# 主循环
while True:
    schedule.run_pending()
    time.sleep(1)
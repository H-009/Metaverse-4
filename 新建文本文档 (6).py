import requests
import json

# 你的完整 URL
url = "https://restapi.amap.com/v3/ip?key=95661ed0ae3acb646242cb6d7f22ca92&output=JSON"

print("测试完整URL:", url)
print("=" * 80)

try:
    # 发送请求
    response = requests.get(url, timeout=10)

    print(f"响应状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    print("-" * 80)

    # 尝试解析响应
    if response.status_code == 200:
        try:
            data = response.json()
            print("JSON响应内容:")
            print(json.dumps(data, indent=2, ensure_ascii=False))

            # 分析结果
            if data.get("status") == "1":
                print("\n✅ 请求成功！")
                print(f"省份: {data.get('province')}")
                print(f"城市: {data.get('city')}")
                print(f"区域编码: {data.get('adcode')}")
                print(f"范围: {data.get('rectangle')}")
            else:
                print(f"\n❌ 请求失败: {data.get('info')}")
                print(f"错误码: {data.get('infocode')}")

        except json.JSONDecodeError:
            print("响应不是JSON格式:")
            print(response.text)
    else:
        print(f"HTTP错误: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"请求异常: {type(e).__name__}: {e}")
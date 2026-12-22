import requests
from lxml import html


def get_weather_cma(city_pinyin):
    """
    从中国气象局网站获取天气数据
    网站：http://www.weather.com.cn/
    """
    try:
        # 构建城市页面URL
        url = f"http://www.weather.com.cn/weather1d/{city_pinyin}.shtml"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(url, headers=headers)
        response.encoding = 'utf-8'

        tree = html.fromstring(response.text)

        # 解析数据（示例解析逻辑）
        weather_info = {
            'city': '',
            'temperature': '',
            'weather': '',
            'high_temp': '',
            'low_temp': '',
            'wind': '',
            'humidity': '',
            'aqi': ''
        }

        # 使用XPath提取数据（需要根据实际页面结构调整）
        weather_info['city'] = tree.xpath('//div[@class="crumbs fl"]/a[2]/text()')[0]
        weather_info['temperature'] = tree.xpath('//div[@class="tem"]/span/text()')[0]

        return weather_info

    except Exception as e:
        print(f"获取数据失败: {e}")
        return None


# 使用示例
weather_data = get_weather_cma("101120901")  # 临沂的城市编码
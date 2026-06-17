# weather_service.py
import requests

class WeatherService:
    def __init__(self, api_key):
        """
        初始化WeatherService对象。
        :param api_key: 外部天气API的访问密钥。
        """
        self.api_key = api_key

    def fetch_weather_data(self, city):
        """
        调用外部天气API获取指定城市的天气数据。
        :param city: 城市名称。
        :return: API返回的JSON数据。
        :raises ConnectionError: 如果API请求失败。
        """
        url = f"https://api.weatherapi.com/v1/current.json?key={self.api_key}&q={city}"
        response = requests.get(url)
        if response.status_code != 200:
            raise ConnectionError(f"Failed to fetch weather data for {city}. Status code: {response.status_code}")
        return response.json()

    def get_weather_summary(self, city):
        """
        获取指定城市的天气摘要信息。
        :param city: 城市名称。
        :return: 包含温度和湿度的天气摘要信息。
        :raises ValueError: 如果API返回的数据格式不正确。
        """
        try:
            data = self.fetch_weather_data(city)
            temperature = data["current"]["temp_c"]
            humidity = data["current"]["humidity"]
            return {
                "city": city,
                "temperature": temperature,
                "humidity": humidity
            }
        except KeyError:
            raise ValueError("Invalid data format received from the weather API.")
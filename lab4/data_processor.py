import requests

class DataProcessor:
    def __init__(self, calculator):
        self.calculator = calculator

    def fetch_data(self, url):
        """从指定URL获取数据"""
        response = requests.get(url)
        if response.status_code != 200:
            raise ConnectionError("Failed to fetch data from the URL.")
        return response.json()

    def process_data(self, url):
        """获取数据并计算总和"""
        data = self.fetch_data(url)
        total = 0
        for item in data:
            total = self.calculator.add(total, item)
        return total
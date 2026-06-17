# test_weather_service.py
import pytest
from weather_service import WeatherService


@pytest.fixture
def weather_service():
    """Fixture: 提供WeatherService实例"""
    return WeatherService(api_key="test-api-key")


def test_fetch_weather_data_success(mocker, weather_service):
    """
    测试fetch_weather_data方法在成功获取数据时的行为
    """
    # Mock requests.get方法
    mock_get = mocker.patch('weather_service.requests.get')
    mock_response = mocker.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "current": {"temp_c": 25.0, "humidity": 60}
    }
    mock_get.return_value = mock_response

    # 调用被测方法
    result = weather_service.fetch_weather_data("Beijing")

    # 验证结果
    assert result == {"current": {"temp_c": 25.0, "humidity": 60}}
    mock_get.assert_called_once_with(
        "https://api.weatherapi.com/v1/current.json?key=test-api-key&q=Beijing"
    )


def test_fetch_weather_data_failure(mocker, weather_service):
    """
    测试fetch_weather_data方法在无法获取数据时的行为
    """
    # Mock requests.get方法
    mock_get = mocker.patch('weather_service.requests.get')
    mock_response = mocker.MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    # 调用被测方法并捕获异常
    with pytest.raises(
        ConnectionError,
        match="Failed to fetch weather data for Beijing. Status code: 404"
    ):
        weather_service.fetch_weather_data("Beijing")


def test_get_weather_summary_success(mocker, weather_service):
    """
    测试get_weather_summary方法在成功获取数据时的行为
    """
    # Mock requests.get方法
    mock_get = mocker.patch('weather_service.requests.get')
    mock_response = mocker.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "current": {"temp_c": 25.0, "humidity": 60}
    }
    mock_get.return_value = mock_response

    # 调用被测方法
    result = weather_service.get_weather_summary("Beijing")

    # 验证结果
    assert result == {
        "city": "Beijing",
        "temperature": 25.0,
        "humidity": 60
    }
    mock_get.assert_called_once_with(
        "https://api.weatherapi.com/v1/current.json?key=test-api-key&q=Beijing"
    )


def test_get_weather_summary_failure(mocker, weather_service):
    """
    测试get_weather_summary方法在无法获取数据时的行为
    """
    # Mock requests.get方法
    mock_get = mocker.patch('weather_service.requests.get')
    mock_response = mocker.MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    # 调用被测方法并捕获异常
    with pytest.raises(
        ConnectionError,
        match="Failed to fetch weather data for Beijing. Status code: 404"
    ):
        weather_service.get_weather_summary("Beijing")


def test_get_weather_summary_invalid_data_format(mocker, weather_service):
    """
    测试get_weather_summary方法在API返回数据格式不正确时的行为
    """
    # Mock requests.get方法
    mock_get = mocker.patch('weather_service.requests.get')
    mock_response = mocker.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"invalid": "data"}
    mock_get.return_value = mock_response

    # 调用被测方法并捕获异常
    with pytest.raises(
        ValueError,
        match="Invalid data format received from the weather API."
    ):
        weather_service.get_weather_summary("Beijing")

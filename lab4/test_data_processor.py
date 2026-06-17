# test_data_processor.py
import pytest
from calculator import Calculator
from data_processor import DataProcessor

@pytest.fixture
def calculator():
    """Fixture: 提供Calculator实例"""
    return Calculator()

@pytest.fixture
def data_processor(calculator):
    """Fixture: 提供DataProcessor实例"""
    return DataProcessor(calculator)

def test_process_data_success(mocker, data_processor):
    """
    测试process_data方法在成功获取数据时的行为
    """
    # Mock requests.get方法
    mock_get = mocker.patch('data_processor.requests.get')
    mock_response = mocker.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [1, 2, 3, 4]
    mock_get.return_value = mock_response

    # 调用被测方法
    result = data_processor.process_data("http://example.com/data")

    # 验证结果
    assert result == 10  # 1 + 2 + 3 + 4 = 10
    mock_get.assert_called_once_with("http://example.com/data")  # 验证URL是否正确调用

def test_process_data_failure(mocker, data_processor):
    """
    测试process_data方法在无法获取数据时的行为
    """
    # Mock requests.get方法
    mock_get = mocker.patch('data_processor.requests.get')
    mock_response = mocker.MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    # 调用被测方法并捕获异常
    with pytest.raises(ConnectionError, match="Failed to fetch data from the URL."):
        data_processor.process_data("http://example.com/data")
class Calculator:
    def add(self, a, b):
        """返回 a + b"""
        return a + b

    def subtract(self, a, b):
        """返回 a - b"""
        return a - b

    def multiply(self, a, b):
        """返回 a * b"""
        return a * b

    def divide(self, a, b):
        """返回 a / b，如果除数为 0，抛出异常"""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
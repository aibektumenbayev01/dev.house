class ExternalAPIError(Exception):
    def __init__(self, detail: str, status_code: int = 502):
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)

class CityNotFoundError(Exception):
    def __init__(self, city: str):
        self.city = city
        super().__init__(f"City '{city}' not found")
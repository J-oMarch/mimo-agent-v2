"""A well-structured example module for code review testing."""


def calculate_fibonacci(n: int) -> list[int]:
    """Calculate the first n Fibonacci numbers.

    Args:
        n: How many numbers to generate.

    Returns:
        A list of Fibonacci numbers.
    """
    if n <= 0:
        return []
    if n == 1:
        return [0]

    result = [0, 1]
    for _ in range(2, n):
        result.append(result[-1] + result[-2])
    return result


class DataProcessor:
    """Processes data records with validation."""

    def __init__(self, records: list[dict]):
        self.records = records
        self._validated = False

    def validate(self) -> bool:
        """Validate all records have required fields."""
        required = {"id", "name", "value"}
        for record in self.records:
            if not required.issubset(record.keys()):
                return False
        self._validated = True
        return True

    def get_summary(self) -> dict:
        """Return summary statistics of validated records."""
        if not self._validated:
            raise RuntimeError("Must call validate() first")
        values = [r["value"] for r in self.records]
        return {
            "count": len(values),
            "sum": sum(values),
            "average": sum(values) / len(values) if values else 0,
        }


if __name__ == "__main__":
    fib = calculate_fibonacci(10)
    print(f"Fibonacci: {fib}")

    processor = DataProcessor([
        {"id": 1, "name": "Alice", "value": 100},
        {"id": 2, "name": "Bob", "value": 200},
    ])
    if processor.validate():
        print(f"Summary: {processor.get_summary()}")

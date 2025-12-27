from abc import ABC, abstractmethod
from typing import Any, List


# =========================
# Abstract Base Class
# =========================
class DataProcessor(ABC):
    @abstractmethod
    def process(self, data: Any) -> str:
        pass

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    def format_output(self, result: str) -> str:
        return f"Output: {result}"


# =========================
# Numeric Processor
# =========================
class NumericProcessor(DataProcessor):
    def process(self, data: Any) -> str:
        if not self.validate(data):
            raise ValueError("Invalid numeric data")

        total = sum(data)
        avg = total / len(data)
        return self.format_output(
            f"Processed {len(data)} numeric values, sum={total}, avg={avg}"
        )

    def validate(self, data: Any) -> bool:
        return (
            isinstance(data, list)
            and len(data) > 0
            and all(isinstance(x, (int, float)) for x in data)
        )


# =========================
# Text Processor
# =========================
class TextProcessor(DataProcessor):
    def process(self, data: Any) -> str:
        if not self.validate(data):
            raise ValueError("Invalid text data")

        char_count = len(data)
        word_count = len(data.split())
        return self.format_output(
            f"Processed text: {char_count} characters, {word_count} words"
        )

    def validate(self, data: Any) -> bool:
        return isinstance(data, str)


# =========================
# Log Processor
# =========================
class LogProcessor(DataProcessor):
    def process(self, data: Any) -> str:
        if not self.validate(data):
            raise ValueError("Invalid log entry")

        level, message = data.split(":", 1)
        level = level.strip().upper()
        message = message.strip()

        return self.format_output(
            f"[{level}] {level} level detected: {message}"
        )

    def validate(self, data: Any) -> bool:
        return isinstance(data, str) and ":" in data


# =========================
# Polymorphic Demo
# =========================
def main() -> None:
    processors: List[DataProcessor] = [
        NumericProcessor(),
        TextProcessor(),
        LogProcessor(),
    ]

    data_samples = [
        [1, 2, 3],
        "Hello Code Nexus",
        "INFO: System ready",
    ]

    print("=== CODE NEXUS - DATA PROCESSOR FOUNDATION ===")

    for processor, data in zip(processors, data_samples):
        try:
            result = processor.process(data)
            print(result)
        except ValueError as e:
            print(f"Error: {e}")

    print("Foundation systems online. Nexus ready for advanced streams.")


if __name__ == "__main__":
    main()

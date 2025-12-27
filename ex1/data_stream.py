from abc import ABC, abstractmethod
from typing import Any, List, Dict, Union, Optional


# =========================
# Abstract Base Stream
# =========================
class DataStream(ABC):
    def __init__(self, stream_id: str) -> None:
        self.stream_id = stream_id
        self.processed_count = 0

    @abstractmethod
    def process_batch(self, data_batch: List[Any]) -> str:
        pass

    def filter_data(self, data_batch: List[Any], criteria: Optional[str] = None) -> List[Any]:
        # デフォルト：何もしない（全通し）
        return data_batch

    def get_stats(self) -> Dict[str, Union[str, int]]:
        return {
            "stream_id": self.stream_id,
            "processed_count": self.processed_count,
        }


# =========================
# Sensor Stream
# =========================
class SensorStream(DataStream):
    def process_batch(self, data_batch: List[Any]) -> str:
        data = self.filter_data(data_batch)
        self.processed_count += len(data)

        avg = sum(data) / len(data) if data else 0
        return f"SensorStream({self.stream_id}): {len(data)} readings, avg={avg}"

    def filter_data(
        self, data_batch: List[Any], criteria: Optional[str] = None
    ) -> List[Any]:
        # 数値だけをセンサーデータとして扱う
        return [x for x in data_batch if isinstance(x, (int, float))]


# =========================
# Transaction Stream
# =========================
class TransactionStream(DataStream):
    def process_batch(self, data_batch: List[Any]) -> str:
        data = self.filter_data(data_batch)
        self.processed_count += len(data)

        net = sum(data)
        return f"TransactionStream({self.stream_id}): {len(data)} ops, net={net}"

    def filter_data(
        self, data_batch: List[Any], criteria: Optional[str] = None
    ) -> List[Any]:
        # 数値を取引量として扱う
        return [x for x in data_batch if isinstance(x, int)]


# =========================
# Event Stream
# =========================
class EventStream(DataStream):
    def process_batch(self, data_batch: List[Any]) -> str:
        data = self.filter_data(data_batch)
        self.processed_count += len(data)

        error_count = sum(1 for x in data if "error" in x.lower())
        return (
            f"EventStream({self.stream_id}): "
            f"{len(data)} events, {error_count} errors"
        )

    def filter_data(
        self, data_batch: List[Any], criteria: Optional[str] = None
    ) -> List[Any]:
        # 文字列だけをイベントとして扱う
        return [x for x in data_batch if isinstance(x, str)]


# =========================
# Stream Processor (Manager)
# =========================
class StreamProcessor:
    def __init__(self) -> None:
        self.streams: List[DataStream] = []

    def register(self, stream: DataStream) -> None:
        self.streams.append(stream)

    def process_all(self, batches: List[List[Any]]) -> None:
        for stream, batch in zip(self.streams, batches):
            try:
                result = stream.process_batch(batch)
                print(result)
            except Exception as e:
                print(f"Error in {stream.stream_id}: {e}")


# =========================
# Demo
# =========================
def main() -> None:
    sensor = SensorStream("SENSOR_001")
    transaction = TransactionStream("TRANS_001")
    event = EventStream("EVENT_001")

    processor = StreamProcessor()
    processor.register(sensor)
    processor.register(transaction)
    processor.register(event)

    batches = [
        [22.5, 23.0, "bad", 21.8],
        [100, -50, 25.5, "invalid"],
        ["login", "ERROR: timeout", "logout"],
    ]

    print("=== CODE NEXUS - POLYMORPHIC STREAM SYSTEM ===")
    processor.process_all(batches)

    print("=== Stream Stats ===")
    for stream in processor.streams:
        print(stream.get_stats())


if __name__ == "__main__":
    main()

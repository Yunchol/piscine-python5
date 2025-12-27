from abc import ABC, abstractmethod
from typing import Any, List, Dict, Union, Protocol
import time


# =========================
# Processing Stage Protocol
# =========================
class ProcessingStage(Protocol):
    def process(self, data: Any) -> Any:
        ...


# =========================
# Pipeline Base (ABC)
# =========================
class ProcessingPipeline(ABC):
    def __init__(self, pipeline_id: str) -> None:
        self.pipeline_id = pipeline_id
        self.stages: List[ProcessingStage] = []
        self.processed_count = 0

    def add_stage(self, stage: ProcessingStage) -> None:
        self.stages.append(stage)

    def run_stages(self, data: Any) -> Any:
        for stage in self.stages:
            data = stage.process(data)
        self.processed_count += 1
        return data

    @abstractmethod
    def process(self, data: Any) -> Any:
        pass

    def stats(self) -> Dict[str, Union[str, int]]:
        return {
            "pipeline_id": self.pipeline_id,
            "processed_count": self.processed_count,
        }


# =========================
# Stages (Duck Typing)
# =========================
class InputStage:
    def process(self, data: Any) -> Any:
        if data is None:
            raise ValueError("Input data is None")
        return data


class TransformStage:
    def process(self, data: Any) -> Any:
        if isinstance(data, dict):
            data["processed_at"] = time.time()
        return data


class OutputStage:
    def process(self, data: Any) -> Any:
        return f"Output: {data}"


# =========================
# Adapters (Override process)
# =========================
class JSONAdapter(ProcessingPipeline):
    def process(self, data: Any) -> Any:
        if not isinstance(data, dict):
            raise ValueError("JSONAdapter expects dict input")
        return self.run_stages(data)


class CSVAdapter(ProcessingPipeline):
    def process(self, data: Any) -> Any:
        if not isinstance(data, str):
            raise ValueError("CSVAdapter expects string input")

        # very simple CSV parse
        keys = data.split(",")
        parsed = {k: "value" for k in keys}
        return self.run_stages(parsed)


class StreamAdapter(ProcessingPipeline):
    def process(self, data: Any) -> Any:
        if not isinstance(data, list):
            raise ValueError("StreamAdapter expects list input")

        summary = {
            "count": len(data),
            "avg": sum(data) / len(data) if data else 0,
        }
        return self.run_stages(summary)


# =========================
# Nexus Manager
# =========================
class NexusManager:
    def __init__(self) -> None:
        self.pipelines: List[ProcessingPipeline] = []

    def register(self, pipeline: ProcessingPipeline) -> None:
        self.pipelines.append(pipeline)

    def execute_all(self, data_list: List[Any]) -> None:
        for pipeline, data in zip(self.pipelines, data_list):
            try:
                result = pipeline.process(data)
                print(result)
            except Exception as e:
                print(f"[ERROR] Pipeline {pipeline.pipeline_id}: {e}")


# =========================
# Demo
# =========================
def build_pipeline(pipeline: ProcessingPipeline) -> None:
    pipeline.add_stage(InputStage())
    pipeline.add_stage(TransformStage())
    pipeline.add_stage(OutputStage())


def main() -> None:
    json_pipeline = JSONAdapter("JSON_PIPELINE")
    csv_pipeline = CSVAdapter("CSV_PIPELINE")
    stream_pipeline = StreamAdapter("STREAM_PIPELINE")

    for p in [json_pipeline, csv_pipeline, stream_pipeline]:
        build_pipeline(p)

    manager = NexusManager()
    manager.register(json_pipeline)
    manager.register(csv_pipeline)
    manager.register(stream_pipeline)

    inputs = [
        {"sensor": "temp", "value": 23.5},
        "user,action,timestamp",
        [22.5, 23.0, 21.8],
    ]

    print("=== CODE NEXUS - ENTERPRISE PIPELINE SYSTEM ===")
    manager.execute_all(inputs)

    print("=== Pipeline Stats ===")
    for p in manager.pipelines:
        print(p.stats())


if __name__ == "__main__":
    main()

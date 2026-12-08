from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Protocol

DEFAULT_FAKE_STAGE_OUTPUT: tuple[dict, ...] = (
    {
        "x1": 240.0,
        "y1": 120.0,
        "x2": 400.0,
        "y2": 360.0,
        "detector_score": 0.9,
        "label": "NOMBO",
        "confidence": 0.9,
    },
)


class ModelGateway(Protocol):
    def ensure_model_loaded(self) -> Any: ...

    def predict(self, image_array: Any) -> Any: ...


class FakeModelGateway:
    """Deterministic gateway so tests and smoke runs need no PyTorch weights."""

    def __init__(self, raw_output: Sequence[dict] = DEFAULT_FAKE_STAGE_OUTPUT) -> None:
        self.raw_output = list(raw_output)
        self.loaded = False
        self.last_image_array: Any | None = None

    def ensure_model_loaded(self) -> Any:
        self.loaded = True
        return self

    def predict(self, image_array: Any) -> list[dict]:
        self.ensure_model_loaded()
        self.last_image_array = image_array
        return [dict(row) for row in self.raw_output]

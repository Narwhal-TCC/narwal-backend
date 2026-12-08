import pytest

from app.core.errors import UnknownModelError
from app.services.model_registry import (
    DEFAULT_MODEL_ID,
    REGISTRY,
    list_models,
    resolve_model_id,
)


def test_registry_lists_three_models_in_catalog_order():
    models = list_models()
    assert len(models) == 3
    assert [entry.id for entry in models] == [
        "yolo-fusion-v3",
        "yolo-fusion-mobilevit",
        "yolo-g5v2-convnext-mobilevit",
    ]
    fusion_v3 = models[0]
    assert fusion_v3.label == "YOLO A + fusão ConvNeXt/EdgeNeXt (v3)"
    assert fusion_v3.is_default is False
    mobilevit = models[1]
    assert mobilevit.label == "YOLO A + fusão ConvNeXt/MobileViTv2"
    g5v2 = models[2]
    assert g5v2.is_default is True
    assert g5v2.label == "YOLO G5 v2 + ConvNeXt/MobileViT"
    assert sum(1 for entry in models if entry.is_default) == 1
    assert REGISTRY[2].id == "yolo-g5v2-convnext-mobilevit"


def test_default_model_id_is_g5v2_pipeline():
    assert DEFAULT_MODEL_ID == "yolo-g5v2-convnext-mobilevit"


@pytest.mark.parametrize(
    "raw,expected",
    [
        (None, "yolo-g5v2-convnext-mobilevit"),
        ("", "yolo-g5v2-convnext-mobilevit"),
        ("yolo-fusion-v3", "yolo-fusion-v3"),
        ("yolo-fusion-mobilevit", "yolo-fusion-mobilevit"),
        ("yolo-g5v2-convnext-mobilevit", "yolo-g5v2-convnext-mobilevit"),
    ],
)
def test_resolve_model_id_accepts_default_and_exact_id(raw, expected):
    assert resolve_model_id(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "yolo-fusion-v3 ",
        "Yolo-Fusion-V3",
        " yolo-fusion-v3",
        "yolo-convnext-balanced",
        "yolo-convnext-recall",
        "two-stage-pt",
        "not-a-model",
    ],
)
def test_resolve_model_id_rejects_unknown_without_trimming(raw):
    with pytest.raises(UnknownModelError):
        resolve_model_id(raw)

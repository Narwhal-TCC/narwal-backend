import pytest

from app.core.config import get_settings
from app.core.errors import ModelUnavailableError
from app.services.gateway_pool import (
    YOLO_G5V2_MOBILEVIT_ID,
    GatewayPool,
)
from app.services.model_gateway import FakeModelGateway
from app.services.yolo_convnext import YoloConvnextGateway
from app.services.yolo_fusion_v3 import YoloFusionV3Gateway


class NoLoadWeights:
    def ensure_loaded(self) -> None:
        return None


class UnavailableGateway:
    def ensure_model_loaded(self):
        raise ModelUnavailableError("unavailable")

    def predict(self, _image_array):
        raise AssertionError("predict must not run")


def test_one_unavailable_gateway_does_not_break_another():
    good = FakeModelGateway()
    pool = GatewayPool(
        gateway_factories={
            "yolo-fusion-v3": lambda: UnavailableGateway(),
            YOLO_G5V2_MOBILEVIT_ID: lambda: good,
        }
    )

    with pytest.raises(ModelUnavailableError):
        pool.get("yolo-fusion-v3").ensure_model_loaded()

    assert pool.get(YOLO_G5V2_MOBILEVIT_ID).predict(None)[0]["label"] == "NOMBO"


def test_pool_builds_fusion_v3_gateway():
    pool = GatewayPool(fusion_v3_weights=NoLoadWeights())  # type: ignore[arg-type]
    gateway = pool.get("yolo-fusion-v3")
    assert isinstance(gateway, YoloFusionV3Gateway)


def test_pool_builds_g5v2_gateway_with_fusion_conf():
    pool = GatewayPool(g5v2_weights=NoLoadWeights())  # type: ignore[arg-type]
    gateway = pool.get(YOLO_G5V2_MOBILEVIT_ID)

    assert isinstance(gateway, YoloConvnextGateway)
    assert gateway.fusion_conf == 0.4
    assert gateway.weights is pool._shared_g5v2_weights()


def test_pool_builds_mobilevit_fusion_gateway_with_own_classifier(monkeypatch):
    monkeypatch.setenv(
        "YOLO_FUSION_MOBILEVIT_CLASSIFIER_S3_URI", "s3://narwal/models/v3/mvit.pt"
    )
    get_settings.cache_clear()
    pool = GatewayPool(fusion_v3_weights=NoLoadWeights())  # type: ignore[arg-type]
    gateway = pool.get("yolo-fusion-mobilevit")
    try:
        assert isinstance(gateway, YoloFusionV3Gateway)
        assert gateway.weights is not pool.get("yolo-fusion-v3").weights
        assert gateway.weights._classifier_s3_uri() == "s3://narwal/models/v3/mvit.pt"
    finally:
        get_settings.cache_clear()

"""Profile sprzętowe w config.toml (pomiar na GPU)."""

import pytest

from conftest import CFG


def test_gpu_profile_overrides_only_hardware_settings():
    cpu, gpu = CFG.system("whisper"), CFG.system("whisper", "gpu")
    assert "profiles" not in cpu
    assert (cpu["device"], cpu["compute_type"]) == ("cpu", "int8")
    assert (gpu["device"], gpu["compute_type"]) == ("cuda", "int8_float16")
    # model i dekodowanie bez zmian — porównywalność z przebiegiem CPU
    for key in ("model", "language", "beam_size", "vad_filter", "condition_on_previous_text"):
        assert gpu[key] == cpu[key], key


def test_parakeet_gpu_profile_uses_cuda_with_same_weights():
    cpu, gpu = CFG.system("parakeet"), CFG.system("parakeet", "gpu")
    assert gpu["providers"][0] == "CUDAExecutionProvider"
    assert gpu["onnx_model"] == cpu["onnx_model"] and gpu.get("quantization") is None


def test_unknown_profile_is_rejected():
    with pytest.raises(SystemExit):
        CFG.system("whisper", "tpu")

from src.classification import classify_model, publisher_from_model_id


def test_official_publisher_is_separate_from_family():
    assert publisher_from_model_id("meta-llama/Llama-3.1-8B") == "meta-llama"
    assert classify_model("meta-llama/Llama-3.1-8B") == ("Llama", True)


def test_community_model_is_not_official():
    assert classify_model("bartowski/Llama-3.1-8B-GGUF") == ("Llama", False)


def test_requested_family_handles_indirect_derivative_name():
    assert classify_model("someone/custom-chat", "Qwen") == ("Qwen", False)


"""Hugging Face model loading and inference helpers."""

from .config import MAX_NEW_TOKENS, MODEL_NAME

_model = None
_tokenizer = None


def _load_hugging_face_components():
    """Download and build the model and tokenizer. Returns (model, tokenizer)."""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    # GPT-2 has no padding token of its own; reuse the end-of-sequence token.
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
    model.eval()
    return model, tokenizer


def load_model():
    """Load the tokenizer and model once for application lifetime."""
    global _model, _tokenizer

    if _model is None or _tokenizer is None:
        _model, _tokenizer = _load_hugging_face_components()
    return _model


def predict(text: str) -> str:
    """Generate a response for input text."""
    if _model is None or _tokenizer is None:
        load_model()

    inputs = _tokenizer(text, return_tensors="pt")
    output_ids = _model.generate(
        **inputs,
        max_new_tokens=MAX_NEW_TOKENS,
        do_sample=False,
    )
    decoded = _tokenizer.decode(output_ids[0], skip_special_tokens=True)

    # The model echoes the prompt back, so return only what it added.
    if decoded.startswith(text):
        decoded = decoded[len(text):]
    return decoded.strip()

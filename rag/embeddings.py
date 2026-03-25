from sentence_transformers import SentenceTransformer
from config import MODEL_NAME

# Load model once at module level — shared across all calls.
# The UNEXPECTED embeddings.position_ids warning on load is harmless;
# it just means the checkpoint has an extra key that this architecture ignores.
_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def get_embedding(text: str) -> list:
    """Return a normalised embedding vector for the given text."""
    model = _get_model()
    return model.encode(text, normalize_embeddings=True).tolist()
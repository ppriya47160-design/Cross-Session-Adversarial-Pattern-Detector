"""
Wraps sentence-transformers so it loads once (module-level) and can be
mocked easily in tests without downloading the model.
"""
import json
import os

_model = None
_USE_REAL_MODEL = os.getenv("USE_REAL_EMBEDDINGS", "true").lower() == "true"


def _get_model():
    global _model
    if _model is None and _USE_REAL_MODEL:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed_text(text: str) -> str:
    """Returns embedding as a JSON string (for DB storage)."""
    if not _USE_REAL_MODEL:
        # deterministic fake embedding for fast tests / no internet
        import hashlib
        h = hashlib.md5(text.lower().encode()).hexdigest()
        vec = [int(h[i:i+2], 16) / 255.0 for i in range(0, 32, 2)]
        return json.dumps(vec)

    model = _get_model()
    vec = model.encode(text).tolist()
    return json.dumps(vec)

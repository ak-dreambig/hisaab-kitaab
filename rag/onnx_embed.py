"""ONNX Runtime query encoder for the KPRA RAG.

Encodes a question with sentence-transformers/all-MiniLM-L6-v2 exported
to ONNX (rag/onnx/model.onnx), so blend/dense retrieval works on the
Render free tier without torch (torch needs about 800 MB RAM, the tier
has 512 MB; ONNX Runtime adds about 100 MB). The 384-dim vectors match
the chunk embeddings in rag/embeddings.npz, which were computed with
the same model: tokenize, mean-pool with the attention mask, L2
normalise. If the model or the tokenizer cannot be loaded, the encoder
is None and the retriever falls back to TF-IDF only.
"""
import pathlib

import numpy as np

BASE = pathlib.Path(__file__).parent
ONNX_DIR = BASE / "onnx"
MODEL_PATH = ONNX_DIR / "model.onnx"
TOKENIZER_PATH = ONNX_DIR / "tokenizer.json"
MAX_LEN = 256
DIM = 384

_ENCODER = None
_ENCODER_TRIED = False


class OnnxEncoder:
    """MiniLM query encoder backed by ONNX Runtime."""

    def __init__(self, model_path=None, tokenizer_path=None):
        # Paths resolve here, not as default arguments, so a test can
        # point the encoder at another model file by setting the
        # module globals before constructing it.
        import onnxruntime as ort
        from tokenizers import Tokenizer

        model_path = MODEL_PATH if model_path is None else model_path
        tokenizer_path = TOKENIZER_PATH if tokenizer_path is None else tokenizer_path
        self.session = ort.InferenceSession(
            str(model_path), providers=["CPUExecutionProvider"])
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))
        self.tokenizer.enable_padding(length=MAX_LEN)
        self.tokenizer.enable_truncation(max_length=MAX_LEN)

    def encode(self, texts):
        """List of texts -> (n, 384) float32 array, L2-normalised."""
        if isinstance(texts, str):
            texts = [texts]
        enc = self.tokenizer.encode_batch(texts)
        ids = np.array([e.ids for e in enc], dtype=np.int64)
        mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
        types = np.array([e.type_ids for e in enc], dtype=np.int64)
        out = self.session.run(
            ["last_hidden_state"],
            {"input_ids": ids, "attention_mask": mask,
             "token_type_ids": types})[0]
        # Mean pooling with the attention mask, then L2 normalise,
        # exactly as sentence-transformers does for this model.
        mask_f = mask.astype(np.float32)
        summed = (out * mask_f[:, :, None]).sum(axis=1)
        counts = mask_f.sum(axis=1, keepdims=True)
        counts = np.maximum(counts, 1.0)
        mean = summed / counts
        norms = np.linalg.norm(mean, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-12)
        return (mean / norms).astype(np.float32)


def get_onnx_encoder():
    """Cached encoder, or None when the model cannot be loaded."""
    global _ENCODER, _ENCODER_TRIED
    if _ENCODER_TRIED:
        return _ENCODER
    _ENCODER_TRIED = True
    try:
        if not MODEL_PATH.exists() or not TOKENIZER_PATH.exists():
            return None
        _ENCODER = OnnxEncoder()
    except Exception as e:  # noqa: BLE001 - encoder is optional, log and fall back
        print(f"ONNX encoder unavailable ({type(e).__name__}: {e}), "
              "blend/dense will fall back to TF-IDF.")
        _ENCODER = None
    return _ENCODER

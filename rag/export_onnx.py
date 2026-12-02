#!/usr/bin/env python3
"""Export sentence-transformers/all-MiniLM-L6-v2 to ONNX for the Render
free tier (512 MB RAM: torch needs about 800 MB, ONNX Runtime about
100 MB). Runs once, offline, from the Hugging Face cache. Output:
rag/onnx/model.onnx (about 23 MB) plus the tokenizer files the
runtime loader needs. The model is a BertModel with mean pooling;
the runtime (rag/onnx_embed.py) tokenizes, mean-pools with the
attention mask and L2-normalises, exactly matching
SentenceTransformer.encode(normalize_embeddings=True).
"""
import os
import pathlib
import shutil

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["no_proxy"] = "localhost,127.0.0.1,::1,198.19.0.1,198.19.0.2"
os.environ["NO_PROXY"] = "localhost,127.0.0.1,::1,198.19.0.1,198.19.0.2"

import torch  # noqa: E402
from transformers import AutoModel  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent
OUT = BASE / "onnx"
OUT.mkdir(exist_ok=True)

MODEL = "sentence-transformers/all-MiniLM-L6-v2"

model = AutoModel.from_pretrained(MODEL, local_files_only=True)
model.eval()


class BertWrapper(torch.nn.Module):
    """Keyword-only call into BertModel: passing the three tensors
    positionally to torch.onnx.export trips over the model's
    use_cache keyword in transformers 5.x."""

    def __init__(self, inner):
        super().__init__()
        self.model = inner

    def forward(self, input_ids, attention_mask, token_type_ids):
        out = self.model(input_ids=input_ids, attention_mask=attention_mask,
                         token_type_ids=token_type_ids)
        return out.last_hidden_state


wrapped = BertWrapper(model)

dummy_ids = torch.ones(1, 8, dtype=torch.long)
dummy_mask = torch.ones(1, 8, dtype=torch.long)
dummy_types = torch.zeros(1, 8, dtype=torch.long)

torch.onnx.export(
    wrapped,
    (dummy_ids, dummy_mask, dummy_types),
    str(OUT / "model.onnx"),
    input_names=["input_ids", "attention_mask", "token_type_ids"],
    output_names=["last_hidden_state"],
    dynamic_axes={
        "input_ids": {0: "batch", 1: "seq"},
        "attention_mask": {0: "batch", 1: "seq"},
        "token_type_ids": {0: "batch", 1: "seq"},
        "last_hidden_state": {0: "batch", 1: "seq"},
    },
    opset_version=14,
    dynamo=False,
)

# Tokenizer files for the runtime loader (tokenizers.Tokenizer reads
# tokenizer.json directly; the rest are kept for completeness).
snap = next(
    p for p in pathlib.Path(
        os.path.expanduser("~/.cache/huggingface/hub")
    ).glob("models--sentence-transformers--all-MiniLM-L6-v2/snapshots/*")
    if p.is_dir()
)
for name in ("tokenizer.json", "tokenizer_config.json",
             "vocab.txt", "special_tokens_map.json", "config.json"):
    src = snap / name
    if src.exists():
        shutil.copy(src, OUT / name)

size = (OUT / "model.onnx").stat().st_size
print(f"Exported {OUT / 'model.onnx'} ({size / 1e6:.1f} MB)")
print("Tokenizer files:", sorted(p.name for p in OUT.iterdir()))

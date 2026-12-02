"""Build embeddings for KPRA chunks.
Primary: sentence-transformers all-MiniLM-L6-v2 (local, free, no API key).
Fallback: TF-IDF vectors (already built by retriever) recorded as the
embedding model, so retrieval still works offline.
Outputs in rag/:
  embeddings.npz  - vectors (float32, L2-normalised), chunk_ids, model, dim
  tfidf_vectorizer.pkl + tfidf_matrix.npz - TF-IDF index (always built)
  embeddings-meta.json - which model was used, counts, fallback reason
"""
import json, pathlib, numpy as np
from retriever import load_chunks, build_tfidf, BASE

MODEL = "sentence-transformers/all-MiniLM-L6-v2"

def main():
    chunks = load_chunks()
    print(f"{len(chunks)} chunks")
    vec, mat = build_tfidf(chunks)
    print(f"TF-IDF matrix: {mat.shape}")
    meta = {"n_chunks": len(chunks), "tfidf_shape": list(mat.shape),
            "model": None, "dim": None, "fallback": None}
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(MODEL)
        texts = [c["search_text"] for c in chunks]
        vecs = model.encode(texts, batch_size=32, normalize_embeddings=True,
                            show_progress_bar=True)
        vecs = np.asarray(vecs, dtype=np.float32)
        np.savez_compressed(BASE / "embeddings.npz",
                            vectors=vecs,
                            chunk_ids=np.array([c["id"] for c in chunks]),
                            model=np.array(MODEL), dim=np.array(vecs.shape[1]))
        meta.update({"model": MODEL, "dim": int(vecs.shape[1])})
        print(f"Dense embeddings saved: {vecs.shape}")
    except Exception as e:
        meta.update({"model": "tfidf-fallback", "dim": int(mat.shape[1]),
                     "fallback": f"{type(e).__name__}: {e}"[:500]})
        # Save TF-IDF as the "embeddings" so loaders have one artefact
        np.savez_compressed(BASE / "embeddings.npz",
                            vectors=np.asarray(mat.todense(), dtype=np.float32),
                            chunk_ids=np.array([c["id"] for c in chunks]),
                            model=np.array("tfidf-fallback"),
                            dim=np.array(mat.shape[1]))
        print(f"Dense embeddings FAILED, TF-IDF fallback saved: {e}")
    (BASE / "embeddings-meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))

if __name__ == "__main__":
    main()

import os
import requests
from typing import List
import chromadb
from chromadb.api.models import Collection
from chromadb.utils.embedding_functions import EmbeddingFunction
from app.config import BASE_DIR
from app.config import settings

KB_DIR = BASE_DIR / "data" / "kb"
CHROMA_DIR = BASE_DIR / "data" / "chroma"

# ========== 硅基流动配置 ==========
SILICONFLOW_API_KEY = settings.SILICONFLOW_API_KEY
SILICONFLOW_EMBED_MODEL = "BAAI/bge-m3"  # 硅基流动上的中文向量模型
SILICONFLOW_URL = "https://api.siliconflow.cn/v1/embeddings"

class SiliconFlowEmbeddingFunction(EmbeddingFunction):
    def __call__(self, input: List[str]) -> List[List[float]]:
        headers = {
            "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": SILICONFLOW_EMBED_MODEL,
            "input": input,
            "encoding_format": "float"
        }
        resp = requests.post(SILICONFLOW_URL, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        embeddings = [item["embedding"] for item in data["data"]]
        return embeddings

_embedding_fn = SiliconFlowEmbeddingFunction()
_collection: Collection | None = None


def get_collection() -> Collection:
    global _collection
    if _collection is not None:
        return _collection

    KB_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    col = client.get_or_create_collection(
        name="lab_kb",
        embedding_function=_embedding_fn
    )

    if col.count() == 0:
        ids = []
        docs = []
        metas = []
        for path in sorted(KB_DIR.glob("*.md")):
            text = path.read_text(encoding="utf-8").strip()
            if not text:
                continue
            docs.append(text)
            ids.append(path.stem)
            metas.append({"source": path.name})
        if docs:
            col.add(ids=ids, documents=docs, metadatas=metas)

    _collection = col
    return col


def search(query: str):
    col = get_collection()
    if col.count() == 0:
        return ""
    limit = min(3, col.count())
    res = col.query(query_texts=[query], n_results=limit)
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    distances = (res.get("distances") or [[]])[0]
    score_parts = []
    for doc, meta, dist in zip(docs, metas, distances):
        score = 1 / (1 + dist)
        if score < 0.5:
            continue
        name = meta.get("source") or ""
        score_parts.append({"score": score, "content": f"[{name}]\n{doc}"})
    print(f"{score_parts} score parts")
    score_parts.sort(key=lambda x: x["score"], reverse=True)
    final_parts = [item["content"] for item in score_parts[:2]]
    return "\n\n".join(final_parts)

import json
import os
from pathlib import Path
import numpy as np
import faiss
from django.conf import settings
from openai import OpenAI

INDEX_DIR = Path('vectorstore')
INDEX_FILE = INDEX_DIR / 'index.faiss'
META_FILE = INDEX_DIR / 'meta.json'

_client = None
_index = None
_meta = None

EMBED_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"


def get_client():
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


def load_index():
    global _index, _meta
    if _index is None and INDEX_FILE.exists():
        _index = faiss.read_index(str(INDEX_FILE))
        _meta = json.loads(META_FILE.read_text())
    return _index, _meta


def save_index(index, meta):
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_FILE))
    META_FILE.write_text(json.dumps(meta))


def embed_texts(texts):
    client = get_client()
    vecs = client.embeddings.create(model=EMBED_MODEL, input=texts).data
    return np.array([v.embedding for v in vecs], dtype='float32')


def retrieve(query, k=4):
    index, meta = load_index()
    if index is None:
        return []
    qv = embed_texts([query])
    D, I = index.search(qv, k)
    results = []
    for idx in I[0]:
        if idx == -1:
            continue
        results.append(meta[str(idx)])
    return results


def generate_answer(query, retrieved_snippets):
    client = get_client()
    context = "\n\n".join([f"[Source {i+1}] {r['title']}: {r['chunk']}" for i,r in enumerate(retrieved_snippets)])
    system = "You are a helpful assistant. When context is provided, cite it as [Source n]. If no context is relevant, answer briefly and say you didn't find matches."
    messages = [
        {"role":"system","content":system},
        {"role":"user","content":f"Context:\n{context}\n\nUser question: {query}"}
    ]
    resp = client.chat.completions.create(model=CHAT_MODEL, messages=messages, temperature=0.2)
    return resp.choices[0].message.content



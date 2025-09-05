import json
import os
from pathlib import Path
from django.core.management.base import BaseCommand
from core.rag import embed_texts, save_index
import faiss

class Command(BaseCommand):
    help = 'Ingest .txt/.md files from a folder into FAISS index.'

    def add_arguments(self, parser):
        parser.add_argument('--kb', type=str, default='knowledge_base')
        parser.add_argument('--chunk', type=int, default=400)
        parser.add_argument('--overlap', type=int, default=80)

    def handle(self, *args, **opts):
        folder = Path(opts['kb'])
        files = list(folder.glob('**/*.txt')) + list(folder.glob('**/*.md'))
        docs = []
        for p in files:
            text = p.read_text(encoding='utf-8', errors='ignore')
            title = p.stem
            chunks = []
            c, o = opts['chunk'], opts['overlap']
            for i in range(0, len(text), c - o):
                chunk = text[i:i+c]
                if chunk.strip():
                    chunks.append(chunk.strip())
            for ch in chunks:
                docs.append({
                    'title': title,
                    'chunk': ch,
                    'source': str(p)
                })
        if not docs:
            self.stdout.write(self.style.WARNING('No docs found.'))
            return
        vectors = embed_texts([d['chunk'] for d in docs])
        dim = vectors.shape[1]
        index = faiss.IndexFlatIP(dim)
        faiss.normalize_L2(vectors)
        index.add(vectors)
        meta = {str(i): docs[i] for i in range(len(docs))}
        save_index(index, meta)
        self.stdout.write(self.style.SUCCESS(f'Ingested {len(docs)} chunks into FAISS.'))
        
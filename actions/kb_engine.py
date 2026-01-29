import os
import glob
from typing import List, Optional, Text
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from openai import OpenAI
import hashlib

class KBEngine:
    def __init__(self, collection_name: str = "rasa_docs_collection"):
        self.collection_name = collection_name
        
        # Initialize clients
        qdrant_host = os.getenv("QDRANT_HOST", "localhost")
        qdrant_port = int(os.getenv("QDRANT_PORT", 6333))
        
        print(f"Connecting to Qdrant at {qdrant_host}:{qdrant_port}...")
        self.client = QdrantClient(host=qdrant_host, port=qdrant_port)
        
        # Initialize OpenAI
        self.openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            self.client.get_collection(self.collection_name)
        except Exception:
            print(f"Creating collection {self.collection_name}...")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
            )

    def get_embedding(self, text: str) -> List[float]:
        response = self.openai_client.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding

    def ingest_text(self, text: str, source: str):
        chunks = text.split("\n\n")
        
        points = []
        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                continue
                
            content_hash = hashlib.md5(chunk.encode()).hexdigest()
            embedding = self.get_embedding(chunk)
            
            points.append(PointStruct(
                id=content_hash,
                vector=embedding,
                payload={
                    "content": chunk,
                    "source": source,
                    "chunk_index": i
                }
            ))
            
        if points:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            print(f"Ingested {len(points)} chunks from {source}")

    def ingest_folder(self, folder_path: str):
        files = glob.glob(os.path.join(folder_path, "*.txt"))
        print(f"Found {len(files)} text files in {folder_path}")
        for file_path in files:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                filename = os.path.basename(file_path)
                print(f"Ingesting {filename}...")
                self.ingest_text(content, source=filename)

    def search(self, query: str, limit: int = 3) -> List[dict]:
        query_vector = self.get_embedding(query)
        
        try:
            # Try newer API method first
            hits = self.client.query_points(
                collection_name=self.collection_name,
                query=query_vector,
                limit=limit
            ).points
        except AttributeError:
            # Fallback for older clients or if structure differs
            print("Warning: query_points failed, attempting search...")
            hits = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit
            )
        
        results = []
        for hit in hits:
            results.append({
                "content": hit.payload["content"],
                "source": hit.payload["source"],
                "score": hit.score
            })
        return results

    def generate_answer(self, query: str) -> str:
        search_results = self.search(query)
        
        if not search_results:
            return "I couldn't find any relevant information in the knowledge base."
        
        context = "\n\n".join([f"source: {r['source']}\ncontent: {r['content']}" for r in search_results])
        
        system_prompt = "You are a helpful assistant for the Rasa Pro Developer Level II exam. Use the provided context to answer the user's question accurately."
        user_message = f"Context:\n{context}\n\nQuestion: {query}"
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        )
        
        return response.choices[0].message.content

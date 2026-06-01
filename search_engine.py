import os

from dotenv import load_dotenv
from fastembed import TextEmbedding
from qdrant_client import QdrantClient

load_dotenv()

EMBED_MODEL = "jinaai/jina-embeddings-v3"

QDRANT_PATH = os.getenv("QDRANT_PATH")
COLLECTION = os.getenv("QDRANT_COLLECTION")

SCORE_THRESHOLD = 0.35


class SearchEngine:

    def __init__(self):
        self.client = QdrantClient(path=QDRANT_PATH)

        self.embedding_model = TextEmbedding(
            model_name=EMBED_MODEL
        )

    def embed_query(self, query: str):
        embedding = list(
            self.embedding_model.embed(
                [query],
                task="retrieval.query"
            )
        )[0]

        return embedding.tolist()

    def search(self, query: str, limit: int = 30):
        query_embedding = self.embed_query(query)

        response = self.client.query_points(
            collection_name=COLLECTION,
            query=query_embedding,
            limit=limit
        )

        results = []

        for hit in response.points:
            if hit.score < SCORE_THRESHOLD:
                continue

            payload = hit.payload or {}

            path = payload.get("path")

            if not path or not os.path.exists(path):
                continue

            results.append(
                {
                    "path": path,
                    "caption": payload.get("caption", ""),
                    "score": round(hit.score, 4)
                }
            )

        return results

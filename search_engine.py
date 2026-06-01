import os
from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from dotenv import load_dotenv

load_dotenv()

EMBED_MODEL = "jinaai/jina-embeddings-v3"
QDRANT_PATH = os.getenv("QDRANT_PATH")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION")
SCORE_THRESHOLD = 0.55

class SearchEngine:

    def __init__(self):
        self.client = QdrantClient(
            path=QDRANT_PATH
        )

        self.embedding_model = TextEmbedding(
            model_name=EMBED_MODEL
        )

    def embed_query(self, query: str):
        embedding = list(
            self.embedding_model.embed([query])
        )[0]

        return embedding.tolist()

    def search(self, query: str, limit: int = 30):
        query_embedding = self.embed_query(query)

        print({'collection': COLLECTION_NAME, 'path': QDRANT_PATH})

        response = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_embedding,
            limit=limit
        )

        points = response.points

        formatted_results = []

        for hit in points:
            if hit.score < SCORE_THRESHOLD:
                continue

            payload = hit.payload or {}

            path = payload.get("path")

            if not path:
                continue

            if not os.path.exists(path):
                continue

            formatted_results.append(
                {
                    "path": path,
                    "caption": payload.get("caption", ""),
                    "score": round(hit.score, 4)
                }
            )

        print(formatted_results)

        return formatted_results
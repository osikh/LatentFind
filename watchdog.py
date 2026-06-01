import os
import uuid

from pathlib import Path

import torch

from dotenv import load_dotenv
from fastembed import TextEmbedding
from PIL import Image
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from transformers import AutoModelForCausalLM, AutoProcessor
from watchfiles import watch

load_dotenv()

IMG_EXT = {
    ".jpg", ".jpeg", ".png", ".webp",
    ".bmp", ".gif", ".tif", ".tiff",
    ".avif", ".heic"
}

SEARCH_PATHS = [
    x.strip()
    for x in os.getenv("SEARCH_PATHS", "").split(",")
    if x.strip()
]

QDRANT_PATH = os.getenv("QDRANT_PATH", "./downloads/qdrant")
COLLECTION = os.getenv("QDRANT_COLLECTION", "images")

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

processor = AutoProcessor.from_pretrained(
    "microsoft/Florence-2-base",
    trust_remote_code=True
)

caption_model = AutoModelForCausalLM.from_pretrained(
    "microsoft/Florence-2-base",
    trust_remote_code=True,
    torch_dtype=torch.float32,
    attn_implementation="sdpa"
).to(DEVICE)

embedder = TextEmbedding(
    model_name="jinaai/jina-embeddings-v3"
)

qdrant = QdrantClient(path=QDRANT_PATH)

collections = [
    x.name
    for x in qdrant.get_collections().collections
]

if COLLECTION not in collections:
    qdrant.create_collection(
        collection_name=COLLECTION,
        vectors_config=VectorParams(
            size=1024,
            distance=Distance.COSINE
        )
    )


def is_img(p: str):
    return Path(p).suffix.lower() in IMG_EXT


def caption(p: str):
    try:
        img = Image.open(p).convert("RGB")

        inputs = processor(
            text="Describe this image in rich detail including people, clothing, colors, environment, actions, objects, mood, and setting.",
            images=img,
            return_tensors="pt"
        ).to(DEVICE)

        ids = caption_model.generate(
            input_ids=inputs["input_ids"],
            pixel_values=inputs["pixel_values"],
            max_new_tokens=128
        )

        txt = processor.batch_decode(
            ids,
            skip_special_tokens=True
        )[0]

        return txt.strip()

    except Exception as e:
        print("caption err:", e)
        return ""


def embedding(txt: str):
    return list(
        embedder.embed(
            [txt],
            task="retrieval.passage"
        )
    )[0].tolist()


def upsert(p: str):
    if not os.path.exists(p):
        return

    if not is_img(p):
        return

    cap = caption(p)

    if not cap:
        return

    print()
    print("IMAGE :", p)
    print("CAPTION :", cap)

    qdrant.upsert(
        collection_name=COLLECTION,
        points=[
            PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding(cap),
                payload={
                    "path": p,
                    "caption": cap
                }
            )
        ]
    )

    print("SYNCED")
    print("-" * 60)


def scan():
    for base in SEARCH_PATHS:
        for root, _, files in os.walk(base):
            for file in files:
                upsert(
                    os.path.join(root, file)
                )


def live():
    for changes in watch(*SEARCH_PATHS, recursive=True):
        for _, p in changes:
            upsert(p)


if __name__ == "__main__":
    scan()
    live()

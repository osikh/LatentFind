# LatentFind

AI powered local image search using:

* Florence-2
* jina-embeddings-v3
* Qdrant
* Tkinter

Search your entire image collection using natural language.

---

# Screenshots

<p align="center">
<img src="sample_imgs/(1).png" width="32%"> 
<img src="sample_imgs/(2).png" width="32%"> 
<img src="sample_imgs/(3).png" width="32%"> 
</p> 
<p align="center"> 
<img src="sample_imgs/(4).png" width="32%"> 
<img src="sample_imgs/(5).png" width="32%"> 
<img src="sample_imgs/(6).png" width="32%"> 
</p>

---

# Features

* local/offline
* semantic image search
* live folder watching
* auto indexing
* masonry UI
* portrait + landscape aware layout
* realtime confidence threshold
* instant image preview
* Windows spotlight style launcher

---

# Stack

* Florence-2 → captions
* jina-embeddings-v3 → embeddings
* Qdrant → vector db
* Tkinter → UI
* watchfiles → live sync

---

# Install

```bash
conda create -n latentfind python=3.11
conda activate latentfind

pip install -r requirements.txt
```

---

# Run

### Initial indexing

```bash
python run.py
```

### Launch app

```bash
python main.py
```

---

# .env

```env
SEARCH_SHORTCUT=alt+/

QDRANT_PATH=./qdrant_data
QDRANT_COLLECTION=images

SEARCH_PATHS=C:/Users/SEXYUSER/Pictures,C:/Downloads/sample_imgs
```

---

# Sample Queries

* girl in airplane
* anime character
* red dress
* white cat sleeping
* cyberpunk city
* indian wedding
* rainy street at night

---

# Flow

```text
image
↓
Florence-2 captioning
↓
caption text
↓
jina-v3 embedding
↓
Qdrant vector storage
↓
user search
↓
query embedding
↓
semantic similarity search
↓
UI results
```

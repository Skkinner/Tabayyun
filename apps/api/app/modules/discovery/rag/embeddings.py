import hashlib
import logging
import os
import re

import numpy as np

LOGGER = logging.getLogger("talia.discovery.rag")
MODEL_NAME = "intfloat/multilingual-e5-small"
HASH_NAME = "hash-ngrams-v1"
HASH_DIMENSIONS = 1024
ALEF = re.compile("[أإآ]")


class HashEmbedder:
    name = HASH_NAME
    dimensions = HASH_DIMENSIONS

    def vector(self, text):
        text = ALEF.sub("ا", (text or "").lower()).replace("ة", "ه").replace("ى", "ي")
        words = re.findall(r"\w+", text)
        vector = np.zeros(self.dimensions, dtype="float32")
        for word in words:
            padded = "#" + word + "#"
            grams = [padded]
            for size in (3, 4):
                for start in range(0, max(1, len(padded) - size + 1)):
                    grams.append(padded[start : start + size])
            for gram in grams:
                digest = hashlib.md5(gram.encode("utf-8")).digest()
                vector[int.from_bytes(digest[:4], "little") % self.dimensions] += 1.0
        norm = float(np.linalg.norm(vector))
        if norm > 0:
            vector = vector / norm
        return vector

    def embed_passages(self, texts):
        return np.array([self.vector(text) for text in texts], dtype="float32")

    def embed_query(self, text):
        return self.vector(text).reshape(1, -1)


class E5Embedder:
    name = MODEL_NAME

    def __init__(self):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(MODEL_NAME)
        self.dimensions = int(self.model.get_sentence_embedding_dimension())

    def embed_passages(self, texts):
        prefixed = ["passage: " + text for text in texts]
        vectors = self.model.encode(
            prefixed, batch_size=32, normalize_embeddings=True, show_progress_bar=False
        )
        return np.asarray(vectors, dtype="float32")

    def embed_query(self, text):
        vector = self.model.encode(["query: " + text], normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(vector, dtype="float32")


_loaded = {}


def get_embedder():
    choice = os.getenv("DISCOVERY_EMBEDDER", "e5").strip().lower()
    if choice in _loaded:
        return _loaded[choice]
    if choice == "hash":
        embedder = HashEmbedder()
    else:
        try:
            embedder = E5Embedder()
        except Exception as error:
            LOGGER.warning("Could not load %s (%s); using the %s fallback.", MODEL_NAME, error, HASH_NAME)
            embedder = HashEmbedder()
    _loaded[choice] = embedder
    return embedder


def embed_passages(texts):
    return get_embedder().embed_passages(texts)


def embed_query(text):
    return get_embedder().embed_query(text)

from __future__ import annotations

import hashlib
import uuid
from abc import ABC, abstractmethod
from typing import Iterable
from urllib.parse import urlparse

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import FAISS

from app.core.config import settings


class HashEmbeddings(Embeddings):
    """Deterministic local embeddings to keep scaffold runnable without model downloads."""

    def __init__(self, dimensions: int = 64):
        self.dimensions = dimensions

    def _text_to_vec(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values = [b / 255.0 for b in digest]
        repeats = (self.dimensions // len(values)) + 1
        return (values * repeats)[: self.dimensions]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._text_to_vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._text_to_vec(text)


class VectorBackend(ABC):
    @abstractmethod
    def index_texts(self, texts: Iterable[str], source: str = "research") -> None:
        pass

    @abstractmethod
    def search(self, query: str, k: int = 4) -> list[str]:
        pass


class FaissBackend(VectorBackend):
    def __init__(self, embeddings: Embeddings):
        self.embeddings = embeddings
        self._index: FAISS | None = None

    def index_texts(self, texts: Iterable[str], source: str = "research") -> None:
        docs = [Document(page_content=t, metadata={"source": source}) for t in texts if t]
        if not docs:
            return
        if self._index is None:
            self._index = FAISS.from_documents(docs, self.embeddings)
        else:
            self._index.add_documents(docs)

    def search(self, query: str, k: int = 4) -> list[str]:
        if self._index is None:
            return []
        docs = self._index.similarity_search(query, k=k)
        return [d.page_content for d in docs]


class OpenSearchBackend(VectorBackend):
    def __init__(self, embeddings: Embeddings):
        try:
            from opensearchpy import OpenSearch
        except Exception as exc:
            raise RuntimeError("OpenSearch backend requires opensearch-py package") from exc

        self.embeddings = embeddings

        parsed = urlparse(settings.opensearch_url)
        scheme = parsed.scheme or "http"
        host = parsed.hostname or "localhost"
        port = parsed.port or (443 if scheme == "https" else 80)

        auth = None
        if settings.opensearch_username and settings.opensearch_password:
            auth = (settings.opensearch_username, settings.opensearch_password)

        self.client = OpenSearch(
            hosts=[{"host": host, "port": port, "scheme": scheme}],
            http_auth=auth,
            use_ssl=(scheme == "https"),
            verify_certs=False,
        )
        self.index_name = settings.opensearch_index
        self._ensure_index()

    def _ensure_index(self) -> None:
        if self.client.indices.exists(index=self.index_name):
            return
        body = {
            "settings": {
                "index": {
                    "number_of_shards": 1,
                    "number_of_replicas": 0,
                    "knn": True,
                }
            },
            "mappings": {
                "properties": {
                    "source": {"type": "keyword"},
                    "content": {"type": "text"},
                    "vector": {
                        "type": "knn_vector",
                        "dimension": 64,
                        "method": {
                            "name": "hnsw",
                            "space_type": "cosinesimil",
                            "engine": "nmslib",
                        },
                    },
                }
            },
        }
        self.client.indices.create(index=self.index_name, body=body)

    def index_texts(self, texts: Iterable[str], source: str = "research") -> None:
        for text in texts:
            if not text:
                continue
            vector = self.embeddings.embed_query(text)
            self.client.index(
                index=self.index_name,
                id=str(uuid.uuid4()),
                body={"source": source, "content": text, "vector": vector},
                refresh=True,
            )

    def search(self, query: str, k: int = 4) -> list[str]:
        query_vec = self.embeddings.embed_query(query)
        body = {
            "size": k,
            "query": {
                "knn": {
                    "vector": {
                        "vector": query_vec,
                        "k": k,
                    }
                }
            },
            "_source": ["content"],
        }
        result = self.client.search(index=self.index_name, body=body)
        return [hit.get("_source", {}).get("content", "") for hit in result.get("hits", {}).get("hits", [])]


class ResearchVectorStore:
    def __init__(self):
        embeddings = HashEmbeddings(dimensions=64)
        if settings.vector_backend.lower() == "opensearch":
            self.backend: VectorBackend = OpenSearchBackend(embeddings)
        else:
            self.backend = FaissBackend(embeddings)

    def index_texts(self, texts: Iterable[str], source: str = "research") -> None:
        self.backend.index_texts(texts, source=source)

    def search(self, query: str, k: int = 4) -> list[str]:
        return self.backend.search(query, k=k)

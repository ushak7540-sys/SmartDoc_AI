import faiss
import numpy as np


class FAISSVectorStore:

    def __init__(self, dimension=384):

        self.dimension = dimension

        # Inner product on normalized vectors
        # gives cosine similarity
        self.index = faiss.IndexFlatIP(dimension)

        self.chunks = []

    def add_embeddings(self, embeddings, chunks):

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        # Normalize document embeddings
        faiss.normalize_L2(embeddings)

        self.index.add(embeddings)

        self.chunks.extend(chunks)

    def search(self, query_embedding, top_k=3):

        if not self.chunks:
            return []

        query_embedding = np.asarray(
            [query_embedding],
            dtype="float32"
        )

        # Normalize question embedding
        faiss.normalize_L2(query_embedding)

        # FAISS returns similarity scores first,
        # followed by the matching indices
        similarities, indices = self.index.search(
            query_embedding,
            min(top_k, len(self.chunks))
        )

        results = []

        for index, score in zip(
            indices[0],
            similarities[0]
        ):

            if index != -1:

                result = self.chunks[int(index)].copy()

                result["similarity"] = float(score)

                results.append(result)

        return results
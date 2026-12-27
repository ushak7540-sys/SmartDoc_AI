from src.embeddings.embedding_model import EmbeddingModel
from src.vector_store.faiss_store import FAISSVectorStore


class RAGRetriever:

    def __init__(self):
        self.embedding_model = EmbeddingModel()
        self.vector_store = FAISSVectorStore()

    def add_documents(self, chunks):

        texts = [chunk["text"] for chunk in chunks]

        embeddings = self.embedding_model.generate_embeddings(
            texts
        )

        self.vector_store.add_embeddings(
            embeddings,
            chunks
        )

    def retrieve(self, question, top_k=5):

        # Generate embedding for the question
        query_embedding = self.embedding_model.generate_embeddings(
            [question]
        )[0]

        # Retrieve the five most relevant chunks
        results = self.vector_store.search(
            query_embedding,
            top_k=top_k
        )

        # Return results without threshold filtering
        return results
from config import *
from langchain_qdrant import QdrantVectorStore,FastEmbedSparse,RetrievalMode
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_cohere import CohereRerank
from rag.ingestion import GOOGLE_KEY
from pydantic import SecretStr

COHERE_KEY=SecretStr(COHERE_API_KEY)

embedding=GoogleGenerativeAIEmbeddings(model=EMBED_MODEL,api_key=GOOGLE_KEY,output_dimensionality=EMBED_DIM)
sparse_embedding=FastEmbedSparse(model_name="Qdrant/bm25")

store=QdrantVectorStore.from_existing_collection(
    embedding=embedding,
    sparse_embedding=sparse_embedding,
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    collection_name=COLLECTION,
    retrieval_mode=RetrievalMode.HYBRID,
    vector_name="dense",
    sparse_vector_name="bm25"
)


reranker = CohereRerank(
    model=COHERE_RERANK_MODEL,
    cohere_api_key=COHERE_KEY,
    top_n=5,
)

def hybrid_search(question,k=20):
    combined_ranking=store.similarity_search(question,k=k)
    return combined_ranking

def rerank(question,combined_ranking):
    reranked_chunks=reranker.compress_documents(combined_ranking,question)
    return reranked_chunks

def retrieve(question):
    combined_rankings=hybrid_search(question,k=20)
    if not combined_rankings:
        return []

    else:
        reranked_chunks=rerank(question,combined_rankings)
        results=[]

        for chunk in reranked_chunks:
         results.append({
            "source":chunk.metadata["source"],
            "chunk_id":chunk.metadata["chunk_id"],
            "text":chunk.page_content,
            "score":chunk.metadata["relevance_score"]

        })
    return results

if __name__ == "__main__":
    questions = [
        "how long do refunds take?",
        "how do I reset my password?",
        "what's the weather in Paris?",
        "Can i get my money back",
        "i want to cancel my subscription",
        "How do i add ssml SSO"
    ]

    for question in questions:
        results = retrieve(question)
        print(question)

        for result in results:
            print("  ", round(result["score"], 3), result["source"])

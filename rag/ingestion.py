from langchain_qdrant.vectorstores import Qdrant

from config import *
from kreuzberg import extract_file_sync
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_qdrant import QdrantVectorStore,FastEmbedSparse,RetrievalMode
from pathlib import Path
from loguru import logger
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pydantic import SecretStr
from qdrant_client.models import Modifier
from qdrant_client import QdrantClient

client=QdrantClient(api_key=QDRANT_API_KEY,url=QDRANT_URL)

GOOGLE_KEY=SecretStr(GEMINI_API_KEY)

KB_DIR=Path("data/kb_docs")

embeddings = GoogleGenerativeAIEmbeddings(
    model=EMBED_MODEL,
    api_key=GOOGLE_KEY,
    output_dimensionality=EMBED_DIM,
)
sparse_embedding=FastEmbedSparse(model_name="Qdrant/bm25")

def load_docs():
    document=[]

    for path in sorted(KB_DIR.iterdir()):

      if path.suffix not in (".pdf",".md",".docx"):
          continue
      try:
          result=extract_file_sync(str(path))
          page_text=result.content

          if not page_text.strip():

              logger.warning("file is empty therefore skipped{}",path.name)
              continue



          doc=Document(page_content=page_text,metadata={"source":path.name})
          document.append(doc)

      except Exception:
         logger.exception("LOADING FAILED{}",path.name)

    return document



splitter=RecursiveCharacterTextSplitter(chunk_size=2000,chunk_overlap=500)

def chunk_docs(docs):
    chunks=splitter.split_documents(docs)

    for i,chunk in enumerate(chunks):
        source=chunk.metadata["source"]
        chunk.metadata["chunk_id"]=f"{source}#c{i}"

    return chunks


def ingest_kb():
    docs = load_docs()
    chunks = chunk_docs(docs)

    if not chunks:
        raise ValueError("NO CHUNKS FOUND")

    QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        sparse_embedding=sparse_embedding,
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        collection_name=COLLECTION,
        retrieval_mode=RetrievalMode.HYBRID,
        vector_name="dense",
        sparse_vector_name="bm25",
        sparse_vector_params={"modifier": Modifier.IDF},
        force_recreate=True
    )

    stored_count = client.count(collection_name=COLLECTION, exact=True).count

    if stored_count != len(chunks):
        raise RuntimeError(f"Sent {len(chunks)} chunks but Qdrant stores {stored_count}")
    else:
        logger.info("Ingested {} chunks (verified in Qdrant)", stored_count)

    return stored_count


if __name__=="__main__":
    ingest_kb()

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import pandas as pd
import os

_script_dir=os.path.dirname(os.path.abspath(__file__))
_df=pd.read_csv(os.path.join(_script_dir, "fitness_reviews.csv"))
_db_location=os.path.join(_script_dir, "chroma_langchain_db")
_add_documents=not os.path.exists(_db_location)

_embeddings=OllamaEmbeddings(model="mxbai-embed-large")
vector_store=Chroma(collection_name="fitness_reviews", persist_directory=_db_location, embedding_function=_embeddings)

if _add_documents:
    _docs=[Document(page_content=row["review"], metadata={"rating": row["rating"], "id": row["review_id"]}, id=str(row["review_id"])) for _,row in _df.iterrows()]
    vector_store.add_documents(documents=_docs, ids=[str(row["review_id"]) for _,row in _df.iterrows()])

retriever=vector_store.as_retriever(search_kwargs={"k": 5})

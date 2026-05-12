from langchain_postgres import PGVector
from langchain_openai import OpenAIEmbeddings
import os

connection = "postgresql+psycopg://beethoven@localhost:5432/visaagent"
embeddings = OpenAIEmbeddings(model="text-embedding-3-large")

def get_vector_store(collection_name: str):
    vector_store = PGVector(
        embeddings=embeddings,
        connection=connection,
        collection_name=collection_name
    )
    return vector_store
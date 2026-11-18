from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers.ensemble import EnsembleRetriever
from langchain_openai import OpenAIEmbeddings
from pathlib import Path
from dotenv import load_dotenv
from create_vectorstore import get_chunks
import os
load_dotenv()
os.getenv("OPENAI_API_KEY")


BASE_DIR = Path(__file__).resolve().parent

INDX = BASE_DIR / "faiss_index"

vector_store = FAISS.load_local(str(INDX),  OpenAIEmbeddings(model='text-embedding-3-small'), allow_dangerous_deserialization=True)
chunks = get_chunks()
dense =  vector_store.as_retriever(search_kwargs={"k": 5})
sparse = BM25Retriever.from_documents(chunks)


reteriver = EnsembleRetriever(retrievers=[dense, sparse],
            weights=[0.4, 0.6]
        )
def retervie(query):

    return reteriver.invoke(query)

if __name__ == "__main__":
    print(retervie("What is DOM?"))
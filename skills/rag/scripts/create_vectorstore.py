from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pathlib import Path
from dotenv import load_dotenv
import os
load_dotenv()
os.getenv("OPENAI_API_KEY")



BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "documents"

def get_chunks():
    chunker = RecursiveCharacterTextSplitter(chunk_size = 200, chunk_overlap=20)

    Primer = TextLoader(str(DOCS_DIR / "Primer.txt"), encoding="utf-8").load()
    Primer_docs = chunker.split_documents(Primer)

    Meta_data = TextLoader(str(DOCS_DIR / "MetaData.txt"), encoding="utf-8").load()
    Meta_docs = chunker.split_documents(Meta_data)

    chunks = Primer_docs + Meta_docs
    return chunks

if __name__ == '__main__':
    chunks = get_chunks()
    Embedder = OpenAIEmbeddings(model='text-embedding-3-small')
    vectorDB = FAISS.from_documents(chunks, embedding=Embedder)
    vectorDB.save_local("faiss_index")

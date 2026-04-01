import os
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from app.config import OPENAI_API_KEY

VECTOR_DB_PATH = "faiss_index"
KB_FOLDER = "kb"

def build_vectorstore():
    docs = []
    for filename in os.listdir(KB_FOLDER):
        filepath = os.path.join(KB_FOLDER, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            docs.append(f.read())

    splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.create_documents(docs)

    embeddings = OpenAIEmbeddings(api_key=OPENAI_API_KEY)
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(VECTOR_DB_PATH)

def retrieve_context(query: str, k: int = 3):
    embeddings = OpenAIEmbeddings(api_key=OPENAI_API_KEY)
    db = FAISS.load_local(
        VECTOR_DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )
    docs = db.similarity_search(query, k=k)
    return "\n\n".join([d.page_content for d in docs])
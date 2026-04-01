from app.services.rag_service import build_vectorstore

if __name__ == "__main__":
    build_vectorstore()
    print("Vector DB created successfully!")
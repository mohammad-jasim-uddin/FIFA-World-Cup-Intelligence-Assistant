import os
from dotenv import load_dotenv
from src.data import ROOT, load_records, document

load_dotenv(ROOT / '.env')
DB_PATH = ROOT / 'chroma_db'

def get_collection():
    import chromadb
    from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
    model = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
    import hashlib
    name = 'worldcup_v2_' + hashlib.sha256(model.encode()).hexdigest()[:12]
    return chromadb.PersistentClient(path=str(DB_PATH)).get_or_create_collection(name, embedding_function=SentenceTransformerEmbeddingFunction(model_name=model), metadata={'hnsw:space':'cosine'})

def build_db():
    rows = load_records()
    collection = get_collection()
    collection.upsert(ids=[r['year'] for r in rows], documents=[document(r) for r in rows], metadatas=rows)
    return collection

if __name__ == '__main__':
    print(f'Indexed {build_db().count()} tournaments')

import os
import json
import asyncio
import sys
from datetime import datetime

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, root_dir)
sys.path.insert(0, os.path.join(root_dir, "backend"))

from app.database.connection import AsyncSessionLocal, init_db
from app.ingestion.pipeline import ingest_document

async def seed_database():
    await init_db()
    
    metadata_path = os.path.join(root_dir, "data", "documents", "metadata.json")
    if not os.path.exists(metadata_path):
        print(f"Metadata file not found at {metadata_path}")
        return
        
    with open(metadata_path, 'r', encoding='utf-8') as f:
        docs = json.load(f)
        
    async with AsyncSessionLocal() as session:
        for doc in docs:
            file_path = os.path.join(root_dir, "data", "documents", doc["filename"])
            if not os.path.exists(file_path):
                print(f"File not found: {file_path}")
                continue
                
            try:
                pub_date = datetime.strptime(doc["publication_date"], "%Y-%m-%d").date()
                print(f"Ingesting {doc['title']}...")
                res = await ingest_document(
                    session=session,
                    file_path=file_path,
                    title=doc["title"],
                    document_type=doc["type"],
                    department=doc["department"],
                    author=doc["author"],
                    publication_date=pub_date,
                    access_level=doc["access_level"],
                    version=doc["version"],
                    tags=doc["tags"]
                )
                chunks_count = res.get('num_chunks', res.get('chunks_created', 0))
                print(f"Successfully ingested {doc['title']}. Chunks: {chunks_count}")
            except Exception as e:
                print(f"Error ingesting {doc['title']}: {e}")

if __name__ == "__main__":
    asyncio.run(seed_database())

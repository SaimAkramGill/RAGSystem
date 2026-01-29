import os
import sys

# Ensure the current directory is in the python path
sys.path.append(os.getcwd())

# Force localhost for local ingestion
os.environ["QDRANT_HOST"] = "localhost"
os.environ["QDRANT_PORT"] = "6333"

from actions.kb_engine import KBEngine

def main():
    print("Initializing RAG System (KBEngine)...")
    # This will connect to localhost:6333 by default (which works for running from host)
    rag = KBEngine()
    
    data_path = os.path.join("data", "kb")
    if not os.path.exists(data_path):
        print(f"Error: Data directory '{data_path}' not found.")
        return

    print(f"Ingesting data from {data_path}...")
    rag.ingest_folder(data_path)
    print("Ingestion complete.")

if __name__ == "__main__":
    main()

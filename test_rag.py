import os
import sys

# Ensure the current directory is in the python path
sys.path.append(os.getcwd())

# Force localhost for local testing
os.environ["QDRANT_HOST"] = "localhost"
os.environ["QDRANT_PORT"] = "6333"

from actions.kb_engine import KBEngine

def main():
    print("Initializing KB Engine...")
    rag = KBEngine()
    
    query = "What is CALM in Rasa Pro?"
    print(f"\nQuery: {query}")
    
    answer = rag.generate_answer(query)
    print(f"\nAnswer:\n{answer}")

if __name__ == "__main__":
    main()

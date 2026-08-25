from schema_vector_store import load_schema_records

def inspect_vector_store():
    """Loads and displays stored schema entries and their embeddings."""
    stored_data = load_schema_records()

    if stored_data:
        print("✅ Stored Schema Entries:\n")
        for i, record in enumerate(stored_data):
            print(f"🔹 Entry {i+1}:")
            print(record["document"])
            print("\n📌 Embedding Vector (first 5 values):", record["embedding"][:5])
            print("-" * 80)
    else:
        print("❌ No data found in the local vector store.")

if __name__ == "__main__":
    inspect_vector_store()

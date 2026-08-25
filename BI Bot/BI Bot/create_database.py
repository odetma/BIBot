from extract_tmdl_schema import load_all_tmdls
from schema_vector_store import VECTOR_STORE_PATH, save_schema_documents

# ✅ Define Important Key Columns (To Ensure They're Always Embedded)
IMPORTANT_COLUMNS = {
    "DimDate": ["Date", "Year", "Month", "MonthName"],
    "DimCustomer": ["CustomerKey", "FirstName", "LastName", "EmailAddress"],
    "DimProduct": ["ProductKey", "ProductName", "Category"],
    "FactInternetSales": ["OrderDate", "SalesAmount", "CustomerKey", "ProductKey"]
}

def generate_data_store():
    """Loads Power BI schema and saves it to a local vector index."""
    schema = load_all_tmdls("./")  # Load Power BI schema

    documents = []

    for table, columns in schema.items():
        # ✅ Add missing key columns for related tables
        if table in IMPORTANT_COLUMNS:
            for key_col in IMPORTANT_COLUMNS[table]:
                if key_col not in columns:
                    columns.append(key_col)  # Ensure these columns are embedded

        for column in columns:  # Store each column separately
            doc_text = f"{table}, Column: {column}"
            documents.append(doc_text)

    save_to_vector_store(documents)

def save_to_vector_store(documents):
    """Saves schema documents (table + column pairs) to a local JSON vector index."""
    count = save_schema_documents(documents)
    print(f"✅ Saved {count} schema entries (table + column) to {VECTOR_STORE_PATH} using Azure OpenAI Embeddings.")

if __name__ == "__main__":
    generate_data_store()

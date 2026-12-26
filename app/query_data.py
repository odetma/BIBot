from schema_vector_store import load_schema_records, similarity_search_with_scores

# Define relationships between fact and dimension tables
TABLE_RELATIONSHIPS = {
    "FactInternetSales": {
        "DimCustomer": "CustomerKey",
        "DimDate": {"fact_column": "OrderDate", "dim_column": "Date"},
        "DimProduct": "ProductKey"
    },
    "FactSurveyResponse": {
        "DimDate": "Date",
        "DimCustomer": "CustomerKey"
    }
}

def search_schema(query_text, top_k=10, min_score=0.5, max_columns=3):
    """Search the local vector index for relevant schema and related dimension tables."""

    print(f"\n🔍 Searching for: {query_text}\n")

    results = similarity_search_with_scores(query_text, top_k=top_k)

    if not results:
        return "❌ No relevant schema found."

    # Identify the most relevant fact table and its columns
    fact_table = None
    fact_columns = []
    table_scores = {}

    for result in results:
        doc = result["document"]
        score = result["score"]
        if score >= min_score:
            table_column_pair = doc.replace("Table: ", "").split(", Column: ")
            if len(table_column_pair) == 2:
                table, column = table_column_pair
                table_scores[table] = max(table_scores.get(table, 0), score)  # Track highest score

    # Select the best-matching fact table based on the highest score
    sorted_tables = sorted(table_scores, key=table_scores.get, reverse=True)
    for table in sorted_tables:
        if table.startswith("Fact"):  # Prioritize fact tables
            fact_table = table
            break

    if not fact_table:
        return "⚠️ No relevant fact table found."

    # Extract relevant columns for the selected fact table
    fact_column_scores = {}
    for result in results:
        doc = result["document"]
        score = result["score"]
        if score >= min_score and doc.startswith(fact_table):
            _, column = doc.split(", Column: ")
            fact_column_scores[column] = score

    # Get the top N columns for the fact table
    fact_columns = sorted(fact_column_scores, key=fact_column_scores.get, reverse=True)[:max_columns]

    # Retrieve related dimension tables and key columns
    related_tables = {}
    dim_table_columns = {}  # Dictionary to store extracted columns for each dimension table

    if fact_table in TABLE_RELATIONSHIPS:
        for dim_table, mapping in TABLE_RELATIONSHIPS[fact_table].items():
            if isinstance(mapping, dict):  # If dictionary, map columns explicitly
                fact_column = mapping["fact_column"]
                dim_column = mapping["dim_column"]
                related_tables[dim_table] = [f"[{fact_table}]{fact_column} → [{dim_table}]{dim_column}"]
            else:
                related_tables[dim_table] = [mapping]

            # Ensure the dimension table has a list for attributes
            if dim_table not in dim_table_columns:
                dim_table_columns[dim_table] = {}

    stored_documents = [record["document"] for record in load_schema_records()]

    # Create a dictionary to store scores
    dim_column_scores = {table: {} for table in related_tables}

    for doc in stored_documents:
        table_column_pair = doc.replace("Table: ", "").split(", Column: ")
        if len(table_column_pair) == 2:
            stored_table, stored_column = table_column_pair
            if stored_table in related_tables:
                dim_column_scores[stored_table][stored_column] = 0  # Initialize with score 0

    # Update scores based on similarity search
    for result in results:
        doc = result["document"]
        score = result["score"]
        table_column_pair = doc.replace("Table: ", "").split(", Column: ")
        if len(table_column_pair) == 2:
            table, column = table_column_pair
            if table in dim_column_scores:
                dim_column_scores[table][column] = score  # Assign similarity score

    # Limit to top N columns per dimension table
    for table in dim_column_scores.keys():
        sorted_columns = sorted(dim_column_scores[table], key=dim_column_scores[table].get, reverse=True)
        dim_table_columns[table] = sorted_columns[:max_columns]

    # Format schema output
    formatted_schema = f"Fact Table:\n- {fact_table}: {', '.join(fact_columns)}\n\nRelated Dimension Tables:\n"
    for table, columns in related_tables.items():
        formatted_schema += f"- {table}: {', '.join(columns)}\n"
        if table in dim_table_columns:
            formatted_schema += f"  * Attributes: {', '.join(dim_table_columns[table])}\n"

    return formatted_schema

if __name__ == "__main__":
    query = input("🔍 Enter your schema-related query: ")
    print(search_schema(query))

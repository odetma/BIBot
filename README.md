# BI Bot: AI-Powered DAX Query Generator

This project integrates Azure OpenAI, a local JSON vector index, and Streamlit to generate DAX (Data Analysis Expressions) queries based on natural language input. Users can describe their data needs in plain English, and the system will retrieve the most relevant schema and generate an appropriate DAX query to be executed against a Power BI XMLA endpoint.

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [How It Works](#how-it-works)
- [Contributing](#contributing)
- [License](#license)

## Features

- Natural Language to DAX: Converts user queries into DAX using Azure OpenAI (GPT-4o).
- Schema-Based Query Generation: Dynamically selects the most relevant fact and dimension tables using a local vector index.
- Streamlit UI: Provides an intuitive web interface for users to input their queries.
- Power BI XMLA Execution: Runs the generated DAX query against a Power BI dataset and returns the results.

## Prerequisites

Use Windows with Python 3.11, ADOMD.NET (check the DLL directory in [xmla.py](app/xmla.py)), a read-only test model reachable over XMLA, and Azure OpenAI chat and embedding deployments. Check the chat deployment name in [azure_openai.py](app/azure_openai.py).

## Installation

Run these commands in PowerShell from a fresh checkout.

~~~powershell
git clone https://github.com/odetma/BIBot.git
cd BIBot/app
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
~~~

Fill in the local .env with your Azure settings, XMLA workspace endpoint and model name. Keep credentials and generated indexes out of Git. The app folder replaces the older nested BI Bot folders.

Use only schema files and questions you are permitted to send to Azure OpenAI. The app can execute generated DAX against the connected model. Start with synthetic data and least-privilege access. Model calls may incur charges.

## Usage

From the app folder, review the sample TMDL files, then build the local index and launch Streamlit. Rebuild the index whenever the schema changes.

~~~powershell
.venv/Scripts/python.exe create_database.py
.venv/Scripts/python.exe -m streamlit run main_app_streamlit.py
~~~

Try asking for total sales by product. Verify the result against a known measure before relying on it. A valid query can still use the wrong business definition.

[Who defines revenue when AI answers the question?](https://odetma.github.io/who-defines-revenue.html?utm_source=github&utm_medium=referral&utm_campaign=github_to_site&utm_content=bibot_revenue)

## How It Works

### 1. Schema Retrieval
   - The system stores Power BI table and column metadata in `schema_embeddings.json`.
   - When a user enters a query, the system retrieves the most relevant fact and dimension tables based on vector similarity search.

### 2. DAX Query Generation (Azure OpenAI)
   - The system formats the schema and sends it to GPT-4o along with the user query.
   - The AI generates a DAX query in JSON format.

### 3. Query Execution (Power BI XMLA)
   - The generated DAX query is executed against a Power BI dataset using ADOMD.NET.
   - Results are displayed in the Streamlit app.

## Contributing

Feel free to fork this repository, create a feature branch, and submit a pull request if you have improvements or fixes.

## License

This project is open source and licensed under the MIT license.

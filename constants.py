import os
from pathlib import Path

# Get the multisource_rag directory as root
AGENT_ROOT = Path(__file__).parent

# Directory paths
DATA_DIRECTORY = os.path.join(AGENT_ROOT, "data")
EXCEL_DIRECTORY = os.path.join(DATA_DIRECTORY, "excel")
DOCS_DIRECTORY = os.path.join(DATA_DIRECTORY, "docs")
PERSIST_DIRECTORY = os.path.join(DATA_DIRECTORY, "chroma_db")
GRADING_DIRECTORY = os.path.join(DATA_DIRECTORY, "grading")

# Document processing settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Vector store settings
COLLECTION_NAME = "multisource_collection"

# Model settings
MODEL_NAME = "gpt-4"
MODEL_TEMPERATURE = 0.3
EMBEDDING_MODEL = "text-embedding-3-small"

# Retrieval settings
EXCEL_RETRIEVAL_K = 3
DOC_RETRIEVAL_K = 4
PUBLIC_RETRIEVAL_K = 2

# Response grading settings
GRADING_MODEL = "gpt-4"
GRADING_TEMPERATURE = 0.1

# Web search settings
MAX_WEB_RESULTS = 5
WEB_SEARCH_TIMEOUT = 10

# Ensure directories exist
os.makedirs(DATA_DIRECTORY, exist_ok=True)
os.makedirs(EXCEL_DIRECTORY, exist_ok=True)
os.makedirs(DOCS_DIRECTORY, exist_ok=True)
os.makedirs(PERSIST_DIRECTORY, exist_ok=True)
os.makedirs(GRADING_DIRECTORY, exist_ok=True)

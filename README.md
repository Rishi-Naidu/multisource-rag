# Multi-Source RAG System

A comprehensive Retrieval-Augmented Generation (RAG) pipeline that intelligently retrieves information from multiple sources: structured Excel data, document corpus, and public web content, with built-in response grading for accuracy assessment.

## 🌟 Features

### Multi-Source Retrieval
- **Excel Data Processing**: Automatically processes Excel files and creates searchable vector representations
- **Document Corpus**: Handles PDF and DOCX documents with intelligent text extraction
- **Public Corpus**: Integrates web search capabilities for real-time information
- **Intelligent Blending**: Combines results from all sources with source prioritization

### Response Grading System
- **Accuracy Assessment**: Evaluates factual correctness based on provided context
- **Completeness Scoring**: Measures how well the response addresses the question
- **Relevance Analysis**: Assesses focus and relevance to the specific query
- **Source Utilization Tracking**: Monitors which sources were used and their balance

## 🏗️ Architecture

```
Multi-Source RAG System
├── Excel Processor (Structured Data)
├── Document Processor (PDF/DOCX)
├── Public Corpus Processor (Web Search)
├── Response Grading System
└── Orchestration Engine
```

## 📋 Prerequisites

- Python 3.8+
- OpenAI API Key
- Internet connection (for web search)

## 🚀 Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   The system will automatically look for a `.env` file in the root directory (GenAI folder).
   Create or update the `.env` file with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

3. **Create sample data (optional):**
   ```bash
   python data/create_sample_data.py
   ```

## 🎯 Usage

### Option 1: Streamlit Web Interface
```bash
streamlit run frontend/chat.py
```

### Option 2: Demo Script
```bash
python demo.py
```

### Option 3: Direct Python Usage
```python
from agent.multisource_rag import MultiSourceRAG

# Initialize the system
rag = MultiSourceRAG()

# Query the system
result = rag.query("What are the top-selling products?")
print(result['response'])
```

## 📊 Data Sources

### Excel Data
Place your Excel files in `data/excel/` directory. The system supports:
- Multiple sheets per file
- Various data types (text, numbers, dates)
- Automatic metadata extraction
- Row-level and summary-level indexing

### Documents
Place your documents in `data/docs/` directory. Supported formats:
- PDF files (`.pdf`)
- Word documents (`.docx`)
- Text files (`.txt`)
- Automatic text extraction and chunking

### Public Corpus
- Automatic web search integration
- Real-time information retrieval
- Content filtering and relevance scoring

## 🔍 Query Examples

### Structured Data Queries
```
"What are the sales figures for Q1 2024?"
"Which employee has the highest performance score?"
"Show me inventory levels for electronics category"
```

### Document-Based Queries
```
"What are the company policies regarding remote work?"
"Explain the technical specifications of Product X"
"What are the key findings in the market analysis?"
```

### Hybrid Queries
```
"Compare our sales performance with industry trends"
"What do our customer reviews say about Product Y?"
"How does our employee satisfaction compare to market standards?"
```

## 📈 Response Grading

The system automatically grades responses on three dimensions:

### Accuracy (1-10)
- Factual correctness based on provided context
- Source verification and cross-referencing
- Error detection and flagging

### Completeness (1-10)
- Coverage of all aspects of the question
- Depth of information provided
- Missing information identification

### Relevance (1-10)
- Focus on the specific question asked
- Appropriate level of detail
- Contextual appropriateness

## 🛠️ Configuration

### Model Settings (`constants.py`)
```python
MODEL_NAME = "gpt-4"  # LLM model
MODEL_TEMPERATURE = 0.3  # Response creativity
EMBEDDING_MODEL = "text-embedding-3-small"  # Embedding model
```

### Retrieval Settings
```python
EXCEL_RETRIEVAL_K = 3  # Number of Excel results
DOC_RETRIEVAL_K = 4    # Number of document results
PUBLIC_RETRIEVAL_K = 2 # Number of web results
```

## 📁 Project Structure

```
multisource_rag/
├── agent/
│   ├── excel_processor.py      # Excel data processing
│   ├── document_processor.py   # Document processing
│   ├── public_corpus.py        # Web search integration
│   ├── response_grading.py     # Response evaluation
│   └── multisource_rag.py      # Main orchestration
├── data/
│   ├── excel/                  # Excel files directory
│   ├── docs/                   # Document files directory
│   ├── chroma_db/              # Vector database storage
│   ├── grading/                # Grading results storage
│   └── create_sample_data.py   # Sample data generator
├── frontend/
│   └── chat.py                 # Streamlit interface
├── constants.py                # Configuration settings
├── requirements.txt            # Dependencies
├── demo.py                     # Feature demonstration
├── setup.py                    # Environment setup
└── README.md                   # This file
```

## 🔧 Customization

### Adding New Data Sources
1. Create a new processor class following the existing pattern
2. Implement `search_*` and `create_vector_store` methods
3. Integrate with the main `MultiSourceRAG` class
4. Update the frontend to display new source types

### Custom Grading Criteria
1. Modify the grading prompt in `response_grading.py`
2. Add new scoring dimensions
3. Update the frontend to display new metrics

## 🐛 Troubleshooting

### Common Issues

**"No documents found to process"**
- Ensure files are in the correct directories (`data/excel/`, `data/docs/`)
- Check file formats are supported (`.xlsx`, `.pdf`, `.docx`)

**"Error in web search"**
- Install web search dependencies: `pip install duckduckgo-search`
- Check internet connection
- Verify API rate limits

**"Grading system error"**
- Ensure OpenAI API key is valid
- Check API quota and billing
- Verify model availability

## 📄 License

This project is for educational and research purposes.

## 🙏 Acknowledgments

- Built with LangChain and OpenAI
- Vector storage powered by ChromaDB
- Web interface created with Streamlit
- Web search capabilities via DuckDuckGo

---

**Multi-Source RAG System** - Intelligent information retrieval from multiple sources with comprehensive response grading.
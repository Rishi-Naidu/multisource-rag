import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
from datetime import datetime

# Get the current directory and add parent to system path
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.append(str(parent_dir))

# Load .env file from root directory (GenAI folder)
# Go up from agent -> multisource_rag -> agents -> GenAI
root_dir = Path(__file__).parent.parent.parent.parent.resolve()
env_path = root_dir / ".env"
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(env_path)
    print(f"✅ Loaded .env file from: {env_path}")
else:
    print(f"⚠️  .env file not found at: {env_path}")

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser
from langchain.schema.runnable import RunnablePassthrough

from constants import (
    EXCEL_DIRECTORY,
    DOCS_DIRECTORY,
    PERSIST_DIRECTORY,
    COLLECTION_NAME,
    MODEL_NAME,
    MODEL_TEMPERATURE,
    EXCEL_RETRIEVAL_K,
    DOC_RETRIEVAL_K,
    PUBLIC_RETRIEVAL_K,
    GRADING_DIRECTORY
)

from .excel_processor import ExcelProcessor
from .document_processor import DocumentProcessor
from .public_corpus import PublicCorpusProcessor
from .response_grading import ResponseGrading

class MultiSourceRAG:
    """Multi-source RAG system that combines Excel data, documents, and public corpus."""
    
    def __init__(self):
        """Initialize the multi-source RAG system."""
        self.llm = ChatOpenAI(
            model_name=MODEL_NAME,
            temperature=MODEL_TEMPERATURE
        )
        
        # Initialize processors
        self.excel_processor = ExcelProcessor(
            excel_directory=EXCEL_DIRECTORY,
            persist_directory=PERSIST_DIRECTORY,
            collection_name=COLLECTION_NAME
        )
        
        self.document_processor = DocumentProcessor(
            docs_directory=DOCS_DIRECTORY,
            persist_directory=PERSIST_DIRECTORY,
            collection_name=COLLECTION_NAME
        )
        
        self.public_corpus_processor = PublicCorpusProcessor(
            persist_directory=PERSIST_DIRECTORY,
            collection_name=COLLECTION_NAME
        )
        
        self.response_grading = ResponseGrading()
        
        self._setup_chain()
    
    def _setup_chain(self):
        """Set up the RAG chain with prompt template."""
        template = """You are an expert AI assistant that answers questions using information from multiple sources: Excel data, documents, and public web content.

Use the following context from different sources to provide a comprehensive and accurate answer:

EXCEL DATA CONTEXT:
{excel_context}

DOCUMENT CONTEXT:
{document_context}

PUBLIC CORPUS CONTEXT:
{public_context}

Question: {question}

Instructions:
1. Prioritize information from Excel data for structured/factual queries
2. Use document context for detailed explanations and domain-specific knowledge
3. Supplement with public corpus information when needed for current/updated information
4. Clearly indicate which sources you're using in your response
5. If information conflicts between sources, mention the discrepancy
6. If you don't have enough information, say so clearly
7. Provide specific examples and data points when available

Answer: Let me provide you with a comprehensive answer based on the available sources."""

        self.prompt = ChatPromptTemplate.from_template(template)
        
        self.chain = (
            self.prompt
            | self.llm
            | StrOutputParser()
        )
    
    def retrieve_from_all_sources(self, query: str) -> Dict[str, List[Dict[str, Any]]]:
        """Retrieve relevant information from all sources."""
        results = {
            "excel": [],
            "documents": [],
            "public_corpus": []
        }
        
        try:
            # Retrieve from Excel data
            excel_results = self.excel_processor.search_excel_data(query, k=EXCEL_RETRIEVAL_K)
            results["excel"] = excel_results
            
        except Exception as e:
            print(f"Error retrieving Excel data: {e}")
            results["excel"] = []
        
        try:
            # Retrieve from documents
            doc_results = self.document_processor.search_documents(query, k=DOC_RETRIEVAL_K)
            results["documents"] = doc_results
            
        except Exception as e:
            print(f"Error retrieving documents: {e}")
            results["documents"] = []
        
        try:
            # Retrieve from public corpus
            public_results = self.public_corpus_processor.search_public_corpus(query, k=PUBLIC_RETRIEVAL_K)
            results["public_corpus"] = public_results
            
        except Exception as e:
            print(f"Error retrieving public corpus: {e}")
            results["public_corpus"] = []
        
        return results
    
    def format_context_for_prompt(self, results: Dict[str, List[Dict[str, Any]]]) -> Dict[str, str]:
        """Format retrieval results for the prompt."""
        formatted = {
            "excel_context": "",
            "document_context": "",
            "public_context": ""
        }
        
        # Format Excel context
        if results["excel"]:
            excel_text = "Relevant Excel Data:\n"
            for i, result in enumerate(results["excel"], 1):
                excel_text += f"{i}. {result['content'][:500]}...\n"
                excel_text += f"   Source: {result['metadata'].get('source', 'Unknown')}\n"
                excel_text += f"   Score: {result['score']:.3f}\n\n"
            formatted["excel_context"] = excel_text
        else:
            formatted["excel_context"] = "No relevant Excel data found."
        
        # Format document context
        if results["documents"]:
            doc_text = "Relevant Documents:\n"
            for i, result in enumerate(results["documents"], 1):
                doc_text += f"{i}. {result['content'][:500]}...\n"
                doc_text += f"   Source: {result['metadata'].get('source', 'Unknown')}\n"
                doc_text += f"   Score: {result['score']:.3f}\n\n"
            formatted["document_context"] = doc_text
        else:
            formatted["document_context"] = "No relevant documents found."
        
        # Format public corpus context
        if results["public_corpus"]:
            public_text = "Relevant Public Information:\n"
            for i, result in enumerate(results["public_corpus"], 1):
                public_text += f"{i}. {result['content'][:500]}...\n"
                public_text += f"   Source: {result['metadata'].get('source', 'Unknown')}\n"
                public_text += f"   Score: {result['score']:.3f}\n\n"
            formatted["public_context"] = public_text
        else:
            formatted["public_context"] = "No relevant public information found."
        
        return formatted
    
    def query(self, question: str, enable_grading: bool = True) -> Dict[str, Any]:
        """
        Query the multi-source RAG system.
        
        Args:
            question (str): The question to ask
            enable_grading (bool): Whether to grade the response
            
        Returns:
            Dict[str, Any]: Complete response with sources and grading
        """
        # Retrieve from all sources
        retrieval_results = self.retrieve_from_all_sources(question)
        
        # Format context for prompt
        formatted_context = self.format_context_for_prompt(retrieval_results)
        
        # Generate response
        response = self.chain.invoke({
            "question": question,
            **formatted_context
        })
        
        # Prepare result
        result = {
            "question": question,
            "response": response,
            "sources": retrieval_results,
            "timestamp": datetime.now().isoformat(),
            "grading": None
        }
        
        # Grade response if enabled
        if enable_grading:
            try:
                # Combine all sources for grading
                all_sources = []
                for source_type, sources in retrieval_results.items():
                    all_sources.extend(sources)
                
                grading_result = self.response_grading.grade_response(
                    question=question,
                    response=response,
                    context_sources=all_sources
                )
                
                result["grading"] = grading_result
                
                # Save grading result
                self.response_grading.save_grading_result(grading_result, GRADING_DIRECTORY)
                
            except Exception as e:
                print(f"Error in response grading: {e}")
                result["grading"] = {"error": str(e)}
        
        return result
    
    def get_system_summary(self) -> Dict[str, Any]:
        """Get a summary of all data sources in the system."""
        summary = {
            "excel_summary": self.excel_processor.get_excel_summary(),
            "document_summary": self.document_processor.get_document_summary(),
            "public_corpus_summary": self.public_corpus_processor.get_public_corpus_summary(),
            "timestamp": datetime.now().isoformat()
        }
        
        return summary
    
    def initialize_all_sources(self):
        """Initialize all data sources (create vector stores)."""
        print("Initializing Excel data...")
        self.excel_processor.create_vector_store()
        
        print("Initializing document corpus...")
        self.document_processor.create_vector_store()
        
        print("Initializing public corpus...")
        self.public_corpus_processor.create_vector_store()
        
        print("All sources initialized successfully!")

def main():
    """Example usage of the MultiSourceRAG system."""
    # Initialize the system
    rag = MultiSourceRAG()
    
    # Initialize all sources
    rag.initialize_all_sources()
    
    # Get system summary
    summary = rag.get_system_summary()
    print("\nSystem Summary:")
    print(json.dumps(summary, indent=2))
    
    # Example query
    question = "What are the key insights from the data?"
    print(f"\nQuestion: {question}")
    
    result = rag.query(question)
    
    print(f"\nResponse: {result['response']}")
    
    if result['grading']:
        print(f"\nGrading Summary:")
        print(rag.response_grading.get_grading_summary(result['grading']))

if __name__ == "__main__":
    main()

import os
import sys
from pathlib import Path
from typing import List, Dict, Any
import PyPDF2
from docx import Document as DocxDocument

# Get the current directory and add parent to system path
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.append(str(parent_dir))

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from constants import (
    DOCS_DIRECTORY,
    PERSIST_DIRECTORY,
    COLLECTION_NAME,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

class DocumentProcessor:
    """Processes documents (PDF, DOCX) and creates searchable vector representations."""
    
    def __init__(self, docs_directory: str, persist_directory: str, collection_name: str):
        self.docs_directory = docs_directory
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.embeddings = OpenAIEmbeddings()
        self.vector_store = None
        
    def load_pdf_documents(self, directory_path: str) -> List[Document]:
        """Load PDF documents from directory."""
        documents = []
        pdf_files = list(Path(directory_path).glob("*.pdf"))
        
        for pdf_file in pdf_files:
            try:
                with open(pdf_file, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    
                    for page_num, page in enumerate(pdf_reader.pages):
                        page_text = page.extract_text()
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                    
                    if text.strip():
                        metadata = {
                            "source": str(pdf_file),
                            "filename": pdf_file.name,
                            "data_type": "pdf",
                            "total_pages": len(pdf_reader.pages)
                        }
                        documents.append(Document(page_content=text, metadata=metadata))
                        print(f"Loaded PDF: {pdf_file.name} ({len(pdf_reader.pages)} pages)")
                        
            except Exception as e:
                print(f"Error loading PDF {pdf_file}: {e}")
        
        return documents
    
    def load_docx_documents(self, directory_path: str) -> List[Document]:
        """Load DOCX documents from directory."""
        documents = []
        docx_files = list(Path(directory_path).glob("*.docx"))
        
        for docx_file in docx_files:
            try:
                doc = DocxDocument(docx_file)
                text = ""
                
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"
                
                if text.strip():
                    metadata = {
                        "source": str(docx_file),
                        "filename": docx_file.name,
                        "data_type": "docx"
                    }
                    documents.append(Document(page_content=text, metadata=metadata))
                    print(f"Loaded DOCX: {docx_file.name}")
                    
            except Exception as e:
                print(f"Error loading DOCX {docx_file}: {e}")
        
        return documents
    
    def load_txt_documents(self, directory_path: str) -> List[Document]:
        """Load TXT documents from directory."""
        documents = []
        txt_files = list(Path(directory_path).glob("*.txt"))
        
        for txt_file in txt_files:
            try:
                with open(txt_file, 'r', encoding='utf-8') as file:
                    text = file.read()
                    
                if text.strip():
                    doc = Document(
                        page_content=text,
                        metadata={
                            "source": str(txt_file),
                            "filename": txt_file.name,
                            "file_type": "txt"
                        }
                    )
                    documents.append(doc)
                    print(f"Loaded TXT document: {txt_file.name}")
                    
            except Exception as e:
                print(f"Error loading {txt_file}: {e}")
        
        return documents
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into smaller chunks."""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        return text_splitter.split_documents(documents)
    
    def create_vector_store(self):
        """Create vector store from documents."""
        # Load all documents
        pdf_docs = self.load_pdf_documents(self.docs_directory)
        docx_docs = self.load_docx_documents(self.docs_directory)
        txt_docs = self.load_txt_documents(self.docs_directory)
        
        all_documents = pdf_docs + docx_docs + txt_docs
        
        if not all_documents:
            print("No documents found to process")
            return
        
        # Split documents
        split_documents = self.split_documents(all_documents)
        
        # Create vector store
        self.vector_store = Chroma.from_documents(
            documents=split_documents,
            embedding=self.embeddings,
            persist_directory=self.persist_directory,
            collection_name=f"{self.collection_name}_docs"
        )
        
        print(f"Created document vector store with {len(split_documents)} chunks")
    
    def search_documents(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
        """Search documents using vector similarity."""
        if self.vector_store is None:
            self.create_vector_store()
        
        docs = self.vector_store.similarity_search_with_score(query, k=k)
        
        results = []
        for doc, score in docs:
            results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": score,
                "source_type": "document"
            })
        
        return results
    
    def get_document_summary(self) -> Dict[str, Any]:
        """Get summary of all documents."""
        summary = {
            "total_documents": 0,
            "document_types": {"pdf": 0, "docx": 0, "txt": 0},
            "documents": []
        }
        
        # Count PDF files
        pdf_files = list(Path(self.docs_directory).glob("*.pdf"))
        summary["document_types"]["pdf"] = len(pdf_files)
        
        # Count DOCX files
        docx_files = list(Path(self.docs_directory).glob("*.docx"))
        summary["document_types"]["docx"] = len(docx_files)
        
        # Count TXT files
        txt_files = list(Path(self.docs_directory).glob("*.txt"))
        summary["document_types"]["txt"] = len(txt_files)
        
        summary["total_documents"] = len(pdf_files) + len(docx_files) + len(txt_files)
        
        # List all documents
        for pdf_file in pdf_files:
            summary["documents"].append({
                "filename": pdf_file.name,
                "type": "pdf",
                "path": str(pdf_file)
            })
        
        for docx_file in docx_files:
            summary["documents"].append({
                "filename": docx_file.name,
                "type": "docx",
                "path": str(docx_file)
            })
        
        for txt_file in txt_files:
            summary["documents"].append({
                "filename": txt_file.name,
                "type": "txt",
                "path": str(txt_file)
            })
        
        return summary



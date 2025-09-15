import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import os

class ExcelProcessor:
    """Processes Excel files and creates searchable vector representations."""
    
    def __init__(self, excel_directory: str, persist_directory: str, collection_name: str):
        self.excel_directory = excel_directory
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.embeddings = OpenAIEmbeddings()
        self.vector_store = None
        self.excel_data = {}
        
    def load_excel_files(self) -> Dict[str, pd.DataFrame]:
        """Load all Excel files from the directory."""
        excel_files = list(Path(self.excel_directory).glob("*.xlsx")) + \
                     list(Path(self.excel_directory).glob("*.xls"))
        
        for file_path in excel_files:
            try:
                # Read all sheets
                excel_file = pd.ExcelFile(file_path)
                for sheet_name in excel_file.sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    key = f"{file_path.stem}_{sheet_name}"
                    self.excel_data[key] = df
                    print(f"Loaded {key}: {df.shape[0]} rows, {df.shape[1]} columns")
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
                
        return self.excel_data
    
    def dataframe_to_documents(self, df: pd.DataFrame, source: str) -> List[Document]:
        """Convert DataFrame to LangChain documents."""
        documents = []
        
        # Create document for each row
        for idx, row in df.iterrows():
            # Convert row to text representation
            row_text = f"Row {idx + 1}:\n"
            for col, value in row.items():
                if pd.notna(value):
                    row_text += f"{col}: {value}\n"
            
            # Create metadata
            metadata = {
                "source": source,
                "row_index": idx,
                "columns": ", ".join(df.columns),  # Convert list to string
                "data_type": "excel_row"
            }
            
            documents.append(Document(page_content=row_text, metadata=metadata))
        
        # Create summary document for the entire sheet
        summary_text = f"Sheet Summary for {source}:\n"
        summary_text += f"Total rows: {len(df)}\n"
        summary_text += f"Total columns: {len(df.columns)}\n"
        summary_text += f"Columns: {', '.join(df.columns)}\n"
        
        # Add sample data
        if len(df) > 0:
            summary_text += "\nSample data (first 3 rows):\n"
            for idx in range(min(3, len(df))):
                summary_text += f"Row {idx + 1}: "
                row_data = []
                for col in df.columns:
                    if pd.notna(df.iloc[idx][col]):
                        row_data.append(f"{col}={df.iloc[idx][col]}")
                summary_text += ", ".join(row_data) + "\n"
        
        summary_metadata = {
            "source": source,
            "data_type": "excel_summary",
            "total_rows": len(df),
            "total_columns": len(df.columns)
        }
        
        documents.append(Document(page_content=summary_text, metadata=summary_metadata))
        
        return documents
    
    def create_vector_store(self):
        """Create vector store from Excel data."""
        if not self.excel_data:
            self.load_excel_files()
        
        all_documents = []
        
        for source, df in self.excel_data.items():
            documents = self.dataframe_to_documents(df, source)
            all_documents.extend(documents)
        
        # Split documents if they're too long
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100
        )
        
        split_documents = text_splitter.split_documents(all_documents)
        
        # Create vector store
        self.vector_store = Chroma.from_documents(
            documents=split_documents,
            embedding=self.embeddings,
            persist_directory=self.persist_directory,
            collection_name=f"{self.collection_name}_excel"
        )
        
        print(f"Created Excel vector store with {len(split_documents)} documents")
    
    def search_excel_data(self, query: str, k: int = 3) -> List[Dict[str, Any]]:
        """Search Excel data using vector similarity."""
        if self.vector_store is None:
            self.create_vector_store()
        
        docs = self.vector_store.similarity_search_with_score(query, k=k)
        
        results = []
        for doc, score in docs:
            results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": score,
                "source_type": "excel"
            })
        
        return results
    
    def get_excel_summary(self) -> Dict[str, Any]:
        """Get summary of all Excel data."""
        summary = {
            "total_files": len(self.excel_data),
            "files": {}
        }
        
        for source, df in self.excel_data.items():
            summary["files"][source] = {
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": ", ".join(df.columns),  # Convert list to string
                "sample_data": df.head(2).to_dict('records') if len(df) > 0 else []
            }
        
        return summary



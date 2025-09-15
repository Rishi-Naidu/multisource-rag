import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
from pathlib import Path

def create_sample_excel_data():
    """Create sample Excel files with various types of data."""
    
    # Ensure excel directory exists
    excel_dir = Path(__file__).parent / "excel"
    excel_dir.mkdir(exist_ok=True)
    
    # 1. Sales Data
    np.random.seed(42)
    num_records = 90  # Define the number of records first
    sales_data = {
        'Date': pd.date_range(start='2024-01-01', end='2024-03-31', freq='D')[:num_records],
        'Product': np.random.choice(['Laptop', 'Phone', 'Tablet', 'Monitor', 'Keyboard'], num_records),
        'Category': np.random.choice(['Electronics', 'Accessories', 'Computing'], num_records),
        'Sales_Amount': np.random.uniform(100, 2000, num_records),
        'Quantity': np.random.randint(1, 10, num_records),
        'Customer_ID': np.random.randint(1000, 9999, num_records),
        'Region': np.random.choice(['North', 'South', 'East', 'West'], num_records),
        'Sales_Rep': np.random.choice(['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'], num_records)
    }
    
    sales_df = pd.DataFrame(sales_data)
    sales_df['Total_Revenue'] = sales_df['Sales_Amount'] * sales_df['Quantity']
    
    # 2. Employee Data
    num_employees = 50
    employee_data = {
        'Employee_ID': range(1, num_employees + 1),
        'Name': [f'Employee_{i}' for i in range(1, num_employees + 1)],
        'Department': np.random.choice(['Engineering', 'Sales', 'Marketing', 'HR', 'Finance'], num_employees),
        'Position': np.random.choice(['Manager', 'Senior', 'Junior', 'Lead', 'Director'], num_employees),
        'Salary': np.random.uniform(40000, 120000, num_employees),
        'Hire_Date': pd.date_range(start='2020-01-01', end='2024-01-01', periods=num_employees),
        'Performance_Score': np.random.uniform(1, 5, num_employees),
        'Location': np.random.choice(['New York', 'San Francisco', 'Chicago', 'Austin', 'Seattle'], num_employees)
    }
    
    employee_df = pd.DataFrame(employee_data)
    
    # 3. Product Inventory
    num_products = 30
    product_data = {
        'Product_ID': [f'PROD_{i:03d}' for i in range(1, num_products + 1)],
        'Product_Name': [f'Product {i}' for i in range(1, num_products + 1)],
        'Category': np.random.choice(['Electronics', 'Clothing', 'Books', 'Home', 'Sports'], num_products),
        'Price': np.random.uniform(10, 500, num_products),
        'Stock_Quantity': np.random.randint(0, 100, num_products),
        'Supplier': np.random.choice(['Supplier_A', 'Supplier_B', 'Supplier_C', 'Supplier_D'], num_products),
        'Last_Restock': pd.date_range(start='2024-01-01', end='2024-03-31', periods=num_products),
        'Rating': np.random.uniform(1, 5, num_products)
    }
    
    product_df = pd.DataFrame(product_data)
    
    # 4. Customer Feedback
    num_feedback = 100
    feedback_data = {
        'Feedback_ID': range(1, num_feedback + 1),
        'Customer_ID': np.random.randint(1000, 9999, num_feedback),
        'Product_ID': [f'PROD_{i:03d}' for i in np.random.randint(1, num_products + 1, num_feedback)],
        'Rating': np.random.randint(1, 6, num_feedback),
        'Review_Text': [
            f"This is a {'great' if np.random.random() > 0.3 else 'poor'} product. "
            f"I would {'recommend' if np.random.random() > 0.3 else 'not recommend'} it to others."
            for _ in range(num_feedback)
        ],
        'Date': pd.date_range(start='2024-01-01', end='2024-03-31', periods=num_feedback),
        'Sentiment': np.random.choice(['Positive', 'Negative', 'Neutral'], num_feedback)
    }
    
    feedback_df = pd.DataFrame(feedback_data)
    
    # 5. Financial Data
    months_range = pd.date_range(start='2023-01-01', end='2024-03-01', freq='ME')
    num_months = len(months_range)
    financial_data = {
        'Month': months_range,
        'Revenue': np.random.uniform(50000, 150000, num_months),
        'Expenses': np.random.uniform(30000, 100000, num_months),
        'Profit': 0,  # Will be calculated
        'Marketing_Spend': np.random.uniform(5000, 25000, num_months),
        'R&D_Spend': np.random.uniform(10000, 40000, num_months),
        'Employee_Costs': np.random.uniform(20000, 60000, num_months)
    }
    
    financial_df = pd.DataFrame(financial_data)
    financial_df['Profit'] = financial_df['Revenue'] - financial_df['Expenses']
    financial_df['Profit_Margin'] = (financial_df['Profit'] / financial_df['Revenue']) * 100
    
    # Save to Excel files
    with pd.ExcelWriter(excel_dir / 'sales_data.xlsx', engine='openpyxl') as writer:
        sales_df.to_excel(writer, sheet_name='Sales', index=False)
        employee_df.to_excel(writer, sheet_name='Employees', index=False)
    
    with pd.ExcelWriter(excel_dir / 'inventory_data.xlsx', engine='openpyxl') as writer:
        product_df.to_excel(writer, sheet_name='Products', index=False)
        feedback_df.to_excel(writer, sheet_name='Feedback', index=False)
    
    with pd.ExcelWriter(excel_dir / 'financial_data.xlsx', engine='openpyxl') as writer:
        financial_df.to_excel(writer, sheet_name='Financials', index=False)
    
    print(f"Sample Excel files created in: {excel_dir}")
    print("Files created:")
    print("- sales_data.xlsx (Sales, Employees sheets)")
    print("- inventory_data.xlsx (Products, Feedback sheets)")
    print("- financial_data.xlsx (Financials sheet)")

def create_sample_documents():
    """Create sample document files."""
    
    # Ensure docs directory exists
    docs_dir = Path(__file__).parent / "docs"
    docs_dir.mkdir(exist_ok=True)
    
    # Create sample text files that can be converted to PDF/DOCX
    sample_texts = {
        "company_policy.txt": """
        COMPANY POLICY DOCUMENT
        
        Employee Handbook - Version 2.1
        
        Table of Contents:
        1. Introduction
        2. Code of Conduct
        3. Work Hours and Attendance
        4. Benefits and Compensation
        5. Performance Management
        6. Safety Guidelines
        
        Introduction:
        Welcome to our company. This handbook outlines the policies and procedures that govern our workplace.
        
        Code of Conduct:
        All employees are expected to maintain the highest standards of professional conduct.
        This includes treating colleagues with respect, maintaining confidentiality, and following all applicable laws.
        
        Work Hours:
        Standard work hours are 9:00 AM to 5:00 PM, Monday through Friday.
        Flexible work arrangements may be available upon request and approval.
        
        Benefits:
        We offer comprehensive health insurance, retirement plans, and paid time off.
        Additional benefits include professional development opportunities and wellness programs.
        """,
        
        "product_specifications.txt": """
        PRODUCT SPECIFICATIONS
        
        Laptop Pro X1 - Technical Specifications
        
        Display:
        - 15.6-inch 4K OLED display
        - 3840 x 2160 resolution
        - 100% DCI-P3 color gamut
        - Touch screen capability
        
        Performance:
        - Intel Core i7-12700H processor
        - 16GB DDR5 RAM (expandable to 32GB)
        - 1TB NVMe SSD storage
        - NVIDIA RTX 4060 graphics card
        
        Connectivity:
        - Wi-Fi 6E support
        - Bluetooth 5.2
        - USB-C ports (2x)
        - USB-A ports (2x)
        - HDMI 2.1 output
        - 3.5mm audio jack
        
        Battery:
        - 90Wh lithium-ion battery
        - Up to 12 hours of usage
        - Fast charging support (0-80% in 1 hour)
        
        Operating System:
        - Windows 11 Pro
        - Pre-installed productivity software
        """,
        
        "market_analysis.txt": """
        MARKET ANALYSIS REPORT
        
        Q1 2024 Technology Market Analysis
        
        Executive Summary:
        The technology market continues to show strong growth in Q1 2024, with particular strength in AI and cloud computing sectors.
        
        Key Findings:
        1. AI and Machine Learning adoption increased by 35% year-over-year
        2. Cloud computing services grew by 28% compared to Q1 2023
        3. Cybersecurity spending increased by 42% due to rising threats
        4. Mobile device sales remained stable with 2% growth
        
        Market Segments:
        
        Enterprise Software:
        - Strong demand for productivity and collaboration tools
        - Integration with AI capabilities driving adoption
        - Average deal size increased by 15%
        
        Consumer Electronics:
        - Smartphone market showing signs of saturation
        - Wearable devices gaining traction
        - Smart home products seeing increased adoption
        
        Cloud Services:
        - Infrastructure as a Service (IaaS) leading growth
        - Platform as a Service (PaaS) showing strong enterprise adoption
        - Software as a Service (SaaS) continuing steady growth
        
        Recommendations:
        1. Focus on AI-integrated solutions
        2. Invest in cybersecurity capabilities
        3. Develop cloud-native applications
        4. Explore emerging markets for growth opportunities
        """
    }
    
    # Save text files
    for filename, content in sample_texts.items():
        filepath = docs_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
    
    print(f"Sample document files created in: {docs_dir}")
    print("Files created:")
    for filename in sample_texts.keys():
        print(f"- {filename}")

if __name__ == "__main__":
    print("Creating sample data for Multi-Source RAG system...")
    create_sample_excel_data()
    create_sample_documents()
    print("\nSample data creation completed!")
    print("\nNext steps:")
    print("1. Run the Streamlit app: streamlit run frontend/chat.py")
    print("2. Click 'Initialize All Sources' in the sidebar")
    print("3. Start asking questions about your data!")



from typing import Dict, List, Any
import pandas as pd
from datetime import datetime

class DataProcessor:
    """Process and structure data for document generation"""
    
    @staticmethod
    def flatten_nested_dict(data: Dict, parent_key: str = '', sep: str = '.') -> Dict:
        """Flatten nested dictionary"""
        items = []
        for k, v in data.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(DataProcessor.flatten_nested_dict(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)
    
    @staticmethod
    def extract_tables(data: Dict) -> List[Dict]:
        """Extract all table-like structures from data"""
        tables = []
        
        for key, value in data.items():
            # Direct table format
            if isinstance(value, dict) and "headers" in value and "rows" in value:
                tables.append({
                    "name": key,
                    "headers": value["headers"],
                    "rows": value["rows"]
                })
            
            # List of dicts (DataFrame-like)
            elif isinstance(value, list) and value and isinstance(value[0], dict):
                df = pd.DataFrame(value)
                tables.append({
                    "name": key,
                    "headers": list(df.columns),
                    "rows": df.values.tolist()
                })
            
            # Nested tables
            elif isinstance(value, dict):
                nested_tables = DataProcessor.extract_tables(value)
                for table in nested_tables:
                    table["name"] = f"{key}.{table['name']}"
                tables.extend(nested_tables)
        
        return tables
    
    @staticmethod
    def detect_numeric_columns(headers: List[str], rows: List[List]) -> List[int]:
        """Detect which columns contain numeric data"""
        numeric_indices = []
        
        if not rows:
            return numeric_indices
        
        for col_idx in range(len(headers)):
            try:
                # Check first few rows
                sample_values = [row[col_idx] for row in rows[:5] if col_idx < len(row)]
                numeric_count = sum(1 for val in sample_values 
                                  if isinstance(val, (int, float)) or 
                                  (isinstance(val, str) and val.replace('.', '').replace('-', '').isdigit()))
                
                if numeric_count / len(sample_values) > 0.7:  # 70% threshold
                    numeric_indices.append(col_idx)
            except:
                continue
        
        return numeric_indices
    
    @staticmethod
    def calculate_totals(headers: List[str], rows: List[List]) -> Dict:
        """Calculate totals for numeric columns"""
        numeric_indices = DataProcessor.detect_numeric_columns(headers, rows)
        totals = {}
        
        for idx in numeric_indices:
            try:
                values = []
                for row in rows:
                    if idx < len(row):
                        val = row[idx]
                        if isinstance(val, (int, float)):
                            values.append(val)
                        elif isinstance(val, str):
                            try:
                                values.append(float(val.replace(',', '')))
                            except:
                                pass
                
                if values:
                    totals[headers[idx]] = sum(values)
            except:
                continue
        
        return totals
    
    @staticmethod
    def format_metadata_table(metadata: Dict) -> Dict:
        """Format metadata as a 2-column table"""
        return {
            "headers": ["Property", "Value"],
            "rows": [[k.replace('_', ' ').title(), str(v)] for k, v in metadata.items()]
        }
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename by removing invalid characters"""
        invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    @staticmethod
    def format_date(date_str: Any) -> str:
        """Format date string consistently"""
        if isinstance(date_str, datetime):
            return date_str.strftime("%d-%b-%Y")
        if isinstance(date_str, str):
            try:
                dt = pd.to_datetime(date_str)
                return dt.strftime("%d-%b-%Y")
            except:
                return str(date_str)
        return str(date_str)
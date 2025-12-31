"""
Internal Document Formatting Tool
Generates professionally formatted Excel, PDF, and Word documents from JSON data
"""

from typing import Dict, Optional, Literal
from datetime import datetime
import json

from config.settings import Settings
from utils.document_detector import DocumentDetector
from utils.data_processor import DataProcessor
from generators.excel_generator import ExcelGenerator
from generators.pdf_generator import PDFGenerator
from generators.word_generator import WordGenerator


class DocumentFormatter:
    """Main document formatting tool"""
    
    def __init__(self):
        self.detector = DocumentDetector()
        self.excel_gen = ExcelGenerator()
        self.pdf_gen = PDFGenerator()
        self.word_gen = WordGenerator()
    
    def generate_formatted_document(
        self,
        data: Dict,
        metadata: Dict,
        output_format: Literal["excel", "pdf", "word", "auto"] = "auto",
        output_filename: Optional[str] = None
    ) -> Dict:
        """
        Generate formatted document from JSON data
        
        Args:
            data: Document data (JSON structure)
                Examples:
                - {"headers": [...], "rows": [...]}  # Simple table
                - {"section1": {...}, "section2": {...}}  # Multi-section
                - {"table1": {...}, "summary": {...}}  # Mixed content
            
            metadata: Document metadata
                Required keys:
                - document_title: str
                - document_number: str
                - project_name: str (optional)
                - revision: str (default: "0")
                - date: str/datetime (default: now)
                - stage: str (default: "N/A")
                - author: str (default: "System Generated")
                - company_name: str (optional)
                - location: str (optional)
            
            output_format: Output format
                - "auto": Automatically detect best format
                - "excel": Force Excel output
                - "pdf": Force PDF output
                - "word": Force Word output
            
            output_filename: Optional custom filename
        
        Returns:
            Dict with:
                - file_path: str (absolute path to generated file)
                - file_size_bytes: int
                - format: str (actual format used)
                - generated_at: str (ISO timestamp)
                - document_type: str (detected type)
        """
        
        # Validate inputs
        self._validate_inputs(data, metadata)
        
        # Auto-detect format if needed
        if output_format == "auto":
            document_type, detected_format = self.detector.detect_document_type(data, metadata)
            output_format = detected_format
            print(f"Auto-detected: document_type={document_type}, format={output_format}")
        else:
            document_type = metadata.get("document_type", "unknown")
        
        # Set default metadata values
        metadata = self._prepare_metadata(metadata)
        
        # Route to appropriate generator
        if output_format == "excel":
            result = self.excel_gen.generate(data, metadata, output_filename)
        elif output_format == "pdf":
            result = self.pdf_gen.generate(data, metadata, output_filename)
        elif output_format == "word":
            result = self.word_gen.generate(data, metadata, output_filename)
        else:
            raise ValueError(f"Invalid output_format: {output_format}")
        
        # Add document type to result
        result["document_type"] = document_type
        
        print(f"✓ Document generated: {result['file_path']}")
        print(f"  Format: {result['format']}")
        print(f"  Size: {result['file_size_bytes']:,} bytes")
        
        return result
    
    def _validate_inputs(self, data: Dict, metadata: Dict):
        """Validate required inputs"""
        if not isinstance(data, dict):
            raise TypeError("data must be a dictionary")
        
        if not isinstance(metadata, dict):
            raise TypeError("metadata must be a dictionary")
        
        # Check required metadata fields
        required_fields = ["document_title", "document_number"]
        missing = [f for f in required_fields if f not in metadata]
        if missing:
            raise ValueError(f"Missing required metadata fields: {missing}")
    
    def _prepare_metadata(self, metadata: Dict) -> Dict:
        """Prepare metadata with default values"""
        defaults = {
            "revision": "0",
            "date": datetime.now(),
            "stage": "N/A",
            "author": Settings.DEFAULT_AUTHOR,
            "company_name": Settings.COMPANY_NAME
        }
        
        # Merge with defaults
        prepared = {**defaults, **metadata}
        
        # Ensure date is formatted
        if isinstance(prepared["date"], str):
            prepared["date"] = DataProcessor.format_date(prepared["date"])
        
        return prepared


# Convenience function for direct import
def generate_formatted_document(
    data: Dict,
    metadata: Dict,
    output_format: Literal["excel", "pdf", "word", "auto"] = "auto",
    output_filename: Optional[str] = None
) -> Dict:
    """
    Convenience function to generate formatted document
    
    Usage:
        from main import generate_formatted_document
        
        result = generate_formatted_document(
            data={"headers": ["Name", "Value"], "rows": [...]},
            metadata={
                "document_title": "Foundation Schedule",
                "document_number": "CIV-FDN-SCH-001",
                "project_name": "XYZ Plant"
            },
            output_format="auto"
        )
        
        print(result["file_path"])
    """
    formatter = DocumentFormatter()
    return formatter.generate_formatted_document(
        data, metadata, output_format, output_filename
    )


if __name__ == "__main__":
    # Example usage
    print("Document Formatter Tool")
    print("=" * 50)
    
    # Example 1: Simple table (will become Excel)
    sample_data = {
        "headers": ["Footing ID", "Location", "Size (m)", "Concrete (m³)", "Steel (kg)"],
        "rows": [
            ["F1", "A1", "2.0 x 2.0", 1.6, 120],
            ["F2", "A2", "2.5 x 2.5", 2.5, 180],
            ["F3", "B1", "2.0 x 2.0", 1.6, 120],
            ["F4", "B2", "3.0 x 3.0", 3.6, 250]
        ]
    }
    
    sample_metadata = {
        "document_title": "Foundation Schedule",
        "document_number": "CIV-FDN-SCH-001",
        "project_name": "XYZ Industrial Plant",
        "stage": "3B",
        "revision": "0"
    }
    
    result = generate_formatted_document(
        data=sample_data,
        metadata=sample_metadata,
        output_format="auto"
    )
    
    print(f"\n✓ Generated: {result['file_path']}")
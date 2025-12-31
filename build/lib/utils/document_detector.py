import google.generativeai as genai
from typing import Dict, Tuple
import json
from config.settings import Settings

class DocumentDetector:
    """Intelligent document type detection using Gemini"""
    
    def __init__(self):
        if Settings.GEMINI_API_KEY:
            genai.configure(api_key=Settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(Settings.GEMINI_MODEL)
            self.use_ai = True
        else:
            self.use_ai = False
            print("Warning: GEMINI_API_KEY not set. Using rule-based detection.")
    
    def detect_document_type(self, data: Dict, metadata: Dict) -> Tuple[str, str]:
        """
        Detect document type and suggest best output format
        
        Returns:
            (document_type, suggested_format)
        """
        # Try AI detection first if available
        if self.use_ai:
            try:
                return self._ai_detect(data, metadata)
            except Exception as e:
                print(f"AI detection failed: {e}. Falling back to rule-based.")
        
        # Fallback to rule-based detection
        return self._rule_based_detect(data, metadata)
    
    def _ai_detect(self, data: Dict, metadata: Dict) -> Tuple[str, str]:
        """Use Gemini to intelligently detect document type"""
        
        prompt = f"""
You are a document classification expert for engineering documents. Analyze the following data and metadata to determine:
1. The document type
2. The best output format (excel, pdf, or word)

Data structure:
{json.dumps(data, indent=2)[:1000]}...

Metadata:
{json.dumps(metadata, indent=2)}

Possible document types:
- calculation_report: Engineering calculations with formulas and checks
- design_summary: Summary of design decisions and parameters
- schedule: Tabular data with columns and rows (material schedules, equipment lists)
- boq: Bill of Quantities with items, quantities, rates, amounts
- validation_report: Verification and validation results
- meeting_minutes: Meeting discussions and decisions
- register: Tracking register (deliverables, queries, etc.)
- data_table: Generic tabular data

Output format guidelines:
- excel: Best for schedules, BOQs, registers, data tables
- pdf: Best for calculation reports, validation reports, meeting minutes
- word: Best for design summaries, formal reports that may need editing

Respond ONLY with a JSON object:
{{
    "document_type": "type_here",
    "suggested_format": "format_here",
    "confidence": 0.95,
    "reasoning": "brief explanation"
}}
"""
        
        response = self.model.generate_content(prompt)
        result = json.loads(response.text.strip())
        
        return result["document_type"], result["suggested_format"]
    
    def _rule_based_detect(self, data: Dict, metadata: Dict) -> Tuple[str, str]:
        """Rule-based document type detection"""
        
        # Check metadata first
        if "document_type" in metadata:
            doc_type = metadata["document_type"]
            format_map = {
                "calculation_report": "pdf",
                "design_summary": "pdf",
                "schedule": "excel",
                "boq": "excel",
                "validation_report": "pdf",
                "register": "excel",
                "meeting_minutes": "pdf"
            }
            return doc_type, format_map.get(doc_type, "pdf")
        
        # Analyze data structure
        data_str = json.dumps(data).lower()
        
        # BOQ detection
        if any(key in data_str for key in ["boq", "quantity", "rate", "amount", "unit_rate"]):
            return "boq", "excel"
        
        # Schedule detection
        if any(key in data_str for key in ["schedule", "member", "location", "grid"]):
            return "schedule", "excel"
        
        # Calculation report detection
        if any(key in data_str for key in ["calculation", "design", "check", "formula", "load"]):
            return "calculation_report", "pdf"
        
        # Validation report detection
        if any(key in data_str for key in ["validation", "verify", "status", "passed", "failed"]):
            return "validation_report", "pdf"
        
        # Register detection
        if any(key in data_str for key in ["register", "deliverable", "approval", "revision"]):
            return "register", "excel"
        
        # Default: If mostly tabular, use Excel; otherwise PDF
        if isinstance(data, dict):
            if "headers" in data and "rows" in data:
                return "data_table", "excel"
            if all(isinstance(v, (list, dict)) for v in data.values()):
                return "data_table", "excel"
        
        return "design_summary", "pdf"
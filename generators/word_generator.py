from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import Dict
from datetime import datetime
from config.settings import Settings
from utils.data_processor import DataProcessor

class WordGenerator:
    """Generate formatted Word documents"""
    
    def generate(self, data: Dict, metadata: Dict, output_filename: str = None) -> Dict:
        """
        Generate Word document with internal formatting
        
        Args:
            data: Document data
            metadata: Document metadata
            output_filename: Optional custom filename
            
        Returns:
            Dict with file_path, file_size, format info
        """
        doc = Document()
        
        # Set up styles
        self._setup_styles(doc)
        
        # Add header content
        self._add_header(doc, metadata)
        
        # Add content
        self._add_content(doc, data)
        
        # Add footer
        self._add_footer(doc, metadata)
        
        # Generate filename
        if not output_filename:
            doc_num = metadata.get("document_number", "DOC")
            rev = metadata.get("revision", "0")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{doc_num}_Rev{rev}_{timestamp}.docx"
        
        output_filename = DataProcessor.sanitize_filename(output_filename)
        output_path = Settings.get_output_path(output_filename)
        
        # Save document
        doc.save(output_path)
        
        return {
            "file_path": str(output_path),
            "file_size_bytes": output_path.stat().st_size,
            "format": "word",
            "generated_at": datetime.now().isoformat()
        }
    
    def _setup_styles(self, doc):
        """Setup document styles"""
        styles = doc.styles
        
        # Normal style
        style = styles['Normal']
        font = style.font
        font.name = 'Calibri'
        font.size = Pt(11)
    
    def _add_header(self, doc, metadata: Dict):
        """Add document header"""
        # Title
        title = doc.add_paragraph()
        title_run = title.add_run(metadata.get("document_title", "Document"))
        title_run.font.size = Pt(16)
        title_run.font.bold = True
        title_run.font.color.rgb = RGBColor(44, 62, 80)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Project name
        if metadata.get("project_name"):
            project = doc.add_paragraph()
            project_run = project.add_run(f"Project: {metadata['project_name']}")
            project_run.font.size = Pt(12)
            project_run.font.bold = True
            project.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_paragraph()  # Blank line
        
        # Metadata table
        table = doc.add_table(rows=5, cols=2)
        table.style = 'Light Grid Accent 1'
        
        metadata_items = [
            ("Document No:", metadata.get("document_number", "N/A")),
            ("Revision:", metadata.get("revision", "0")),
            ("Date:", DataProcessor.format_date(metadata.get("date", datetime.now()))),
            ("Stage:", metadata.get("stage", "N/A")),
            ("Author:", metadata.get("author", Settings.DEFAULT_AUTHOR))
        ]
        
        for i, (label, value) in enumerate(metadata_items):
            row = table.rows[i]
            row.cells[0].text = label
            row.cells[0].paragraphs[0].runs[0].font.bold = True
            row.cells[1].text = str(value)
        
        doc.add_paragraph()  # Blank line
        
        # Horizontal line
        doc.add_paragraph('_' * 80)
        doc.add_paragraph()
    
    def _add_content(self, doc, data: Dict):
        """Add document content"""
        # Extract tables
        tables = DataProcessor.extract_tables(data)
        
        if tables:
            for table_data in tables:
                self._add_table_section(doc, table_data)
        
        # Add remaining data as sections
        processed_keys = {table["name"] for table in tables}
        for key, value in data.items():
            if key not in processed_keys:
                self._add_data_section(doc, key, value)
    
    def _add_table_section(self, doc, table_data: Dict):
        """Add a table section"""
        # Section heading
        heading = doc.add_heading(table_data["name"].replace('_', ' ').title(), level=2)
        heading.runs[0].font.color.rgb = RGBColor(44, 62, 80)
        
        headers = table_data["headers"]
        rows_data = table_data["rows"]
        
        if not rows_data:
            doc.add_paragraph("No data available")
            return
        
        # Create table
        table = doc.add_table(rows=1, cols=len(headers))
        table.style = 'Light Grid Accent 1'
        
        # Header row
        header_row = table.rows[0]
        for i, header in enumerate(headers):
            cell = header_row.cells[i]
            cell.text = header
            # Make header bold
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
            # Set background color (light blue)
            shading_elm = cell._element.get_or_add_tcPr()
            shading_elm.append(self._create_shading_element('4472C4'))
        
        # Data rows
        for data_row in rows_data:
            row = table.add_row()
            for i, value in enumerate(data_row):
                row.cells[i].text = str(value) if value is not None else ""
        
        # Add totals if applicable
        numeric_cols = DataProcessor.detect_numeric_columns(headers, rows_data)
        if numeric_cols:
            totals = DataProcessor.calculate_totals(headers, rows_data)
            if totals:
                total_row = table.add_row()
                total_row.cells[0].text = "TOTAL"
                for paragraph in total_row.cells[0].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                
                for i, header in enumerate(headers):
                    if header in totals:
                        total_row.cells[i].text = f"{totals[header]:,.2f}"
                        for paragraph in total_row.cells[i].paragraphs:
                            for run in paragraph.runs:
                                run.font.bold = True
        
        doc.add_paragraph()  # Blank line after table
    
    def _add_data_section(self, doc, key: str, value):
        """Add a data section"""
        heading = doc.add_heading(key.replace('_', ' ').title(), level=2)
        heading.runs[0].font.color.rgb = RGBColor(44, 62, 80)
        
        if isinstance(value, dict):
            # Key-value table
            table = doc.add_table(rows=len(value), cols=2)
            table.style = 'Light Grid Accent 1'
            
            for i, (k, v) in enumerate(value.items()):
                row = table.rows[i]
                row.cells[0].text = k.replace('_', ' ').title()
                row.cells[0].paragraphs[0].runs[0].font.bold = True
                row.cells[1].text = str(v) if v is not None else ""
        
        elif isinstance(value, list):
            # Bullet list
            for item in value:
                doc.add_paragraph(str(item), style='List Bullet')
        
        else:
            # Simple paragraph
            doc.add_paragraph(str(value))
        
        doc.add_paragraph()  # Blank line
    
    def _add_footer(self, doc, metadata: Dict):
        """Add document footer"""
        section = doc.sections[0]
        footer = section.footer
        
        # Footer text
        footer_para = footer.paragraphs[0]
        footer_para.text = f"Generated: {datetime.now().strftime('%d-%b-%Y %H:%M')} | " \
                          f"Document: {metadata.get('document_number', 'N/A')}"
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Make footer text small and gray
        for run in footer_para.runs:
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(128, 128, 128)
    
    def _create_shading_element(self, color_hex: str):
        """Create shading element for table cell background"""
        from docx.oxml import parse_xml
        from docx.oxml.ns import nsdecls
        
        shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
        return parse_xml(shading_xml)
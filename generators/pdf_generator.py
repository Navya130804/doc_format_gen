from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from typing import Dict, List
from datetime import datetime
from config.settings import Settings
from utils.data_processor import DataProcessor

class PDFGenerator:
    """Generate formatted PDF documents using ReportLab"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=10,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Metadata style
        self.styles.add(ParagraphStyle(
            name='Metadata',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#34495E')
        ))
        
        # Footer style
        self.styles.add(ParagraphStyle(
            name='Footer',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER
        ))
    
    def generate(self, data: Dict, metadata: Dict, output_filename: str = None) -> Dict:
        """
        Generate PDF document with internal formatting
        
        Args:
            data: Document data
            metadata: Document metadata
            output_filename: Optional custom filename
            
        Returns:
            Dict with file_path, file_size, format info
        """
        # Generate filename
        if not output_filename:
            doc_num = metadata.get("document_number", "DOC")
            rev = metadata.get("revision", "0")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{doc_num}_Rev{rev}_{timestamp}.pdf"
        
        output_filename = DataProcessor.sanitize_filename(output_filename)
        output_path = Settings.get_output_path(output_filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        # Build content
        story = []
        
        # Add header
        story.extend(self._create_header(metadata))
        story.append(Spacer(1, 0.5*cm))
        
        # Add content
        story.extend(self._create_content(data))
        
        # Add footer function
        def add_page_number(canvas, doc):
            canvas.saveState()
            canvas.setFont('Helvetica', 8)
            canvas.setFillColor(colors.grey)
            
            # Footer text
            footer_text = f"Generated: {datetime.now().strftime('%d-%b-%Y %H:%M')} | Document: {metadata.get('document_number', 'N/A')}"
            canvas.drawString(2*cm, 1*cm, footer_text)
            
            # Page number
            page_num = f"Page {canvas.getPageNumber()}"
            canvas.drawRightString(A4[0] - 2*cm, 1*cm, page_num)
            canvas.restoreState()
        
        # Build PDF
        doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
        
        return {
            "file_path": str(output_path),
            "file_size_bytes": output_path.stat().st_size,
            "format": "pdf",
            "generated_at": datetime.now().isoformat()
        }
    
    def _create_header(self, metadata: Dict) -> List:
        """Create document header"""
        elements = []
        
        # Title
        title = Paragraph(metadata.get("document_title", "Document"), self.styles['CustomTitle'])
        elements.append(title)
        
        # Project name
        if metadata.get("project_name"):
            project = Paragraph(
                f"<b>Project:</b> {metadata['project_name']}", 
                self.styles['Normal']
            )
            elements.append(project)
            elements.append(Spacer(1, 0.3*cm))
        
        # Metadata table
        metadata_data = [
            ["Document No:", metadata.get("document_number", "N/A")],
            ["Revision:", metadata.get("revision", "0")],
            ["Date:", DataProcessor.format_date(metadata.get("date", datetime.now()))],
            ["Stage:", metadata.get("stage", "N/A")],
            ["Author:", metadata.get("author", Settings.DEFAULT_AUTHOR)]
        ]
        
        metadata_table = Table(metadata_data, colWidths=[4*cm, 12*cm])
        metadata_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F2F2F2')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        elements.append(metadata_table)
        elements.append(Spacer(1, 0.5*cm))
        
        # Horizontal line
        from reportlab.platypus import HRFlowable
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#4472C4')))
        
        return elements
    
    def _create_content(self, data: Dict) -> List:
        """Create document content"""
        elements = []
        
        # Extract tables
        tables = DataProcessor.extract_tables(data)
        
        if tables:
            for table_data in tables:
                elements.extend(self._create_table_section(table_data))
                elements.append(Spacer(1, 0.5*cm))
        
        # Add remaining data as sections
        processed_keys = {table["name"] for table in tables}
        for key, value in data.items():
            if key not in processed_keys:
                elements.extend(self._create_data_section(key, value))
                elements.append(Spacer(1, 0.5*cm))
        
        return elements
    
    def _create_table_section(self, table_data: Dict) -> List:
        """Create a table section"""
        elements = []
        
        # Section heading
        heading = Paragraph(
            table_data["name"].replace('_', ' ').title(),
            self.styles['CustomHeading']
        )
        elements.append(heading)
        
        headers = table_data["headers"]
        rows_data = table_data["rows"]
        
        if not rows_data:
            elements.append(Paragraph("No data available", self.styles['Normal']))
            return elements
        
        # Prepare table data
        table_content = [headers]
        
        # Add data rows
        for row in rows_data:
            table_content.append([str(cell) if cell is not None else "" for cell in row])
        
        # Add totals if numeric columns exist
        numeric_cols = DataProcessor.detect_numeric_columns(headers, rows_data)
        if numeric_cols:
            totals = DataProcessor.calculate_totals(headers, rows_data)
            if totals:
                total_row = ["TOTAL"] + [""] * (len(headers) - 1)
                for i, header in enumerate(headers):
                    if header in totals:
                        total_row[i] = f"{totals[header]:,.2f}"
                table_content.append(total_row)
        
        # Calculate column widths
        page_width = A4[0] - 4*cm  # Account for margins
        col_width = page_width / len(headers)
        col_widths = [col_width] * len(headers)
        
        # Create table
        table = Table(table_content, colWidths=col_widths, repeatRows=1)
        
        # Style table
        table_style = [
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ]
        
        # Alternate row colors
        for i in range(1, len(table_content)):
            if i % 2 == 0:
                table_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor('#F9F9F9')))
        
        # Align numeric columns to right
        for col_idx in numeric_cols:
            table_style.append(('ALIGN', (col_idx, 1), (col_idx, -1), 'RIGHT'))
        
        # Style total row if exists
        if totals:
            table_style.extend([
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E7E6E6')),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('LINEABOVE', (0, -1), (-1, -1), 2, colors.black)
            ])
        
        table.setStyle(TableStyle(table_style))
        elements.append(table)
        
        return elements
    
    def _create_data_section(self, key: str, value) -> List:
        """Create a data section"""
        elements = []
        
        # Section heading
        heading = Paragraph(
            key.replace('_', ' ').title(),
            self.styles['CustomHeading']
        )
        elements.append(heading)
        
        if isinstance(value, dict):
            # Key-value table
            data = [[k.replace('_', ' ').title(), str(v)] for k, v in value.items()]
            
            table = Table(data, colWidths=[6*cm, 10*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F2F2F2')),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(table)
        
        elif isinstance(value, list):
            # Bullet list
            for item in value:
                para = Paragraph(f"• {str(item)}", self.styles['Normal'])
                elements.append(para)
        
        else:
            # Simple paragraph
            para = Paragraph(str(value), self.styles['Normal'])
            elements.append(para)
        
        return elements
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from typing import Dict, List
from datetime import datetime
from config.styles import EXCEL_STYLES
from config.settings import Settings
from utils.data_processor import DataProcessor

class ExcelGenerator:
    """Generate formatted Excel documents"""
    
    def __init__(self):
        self.styles = EXCEL_STYLES
    
    def generate(self, data: Dict, metadata: Dict, output_filename: str = None) -> Dict:
        """
        Generate Excel document with internal formatting
        
        Args:
            data: Document data (can contain tables, nested structures)
            metadata: Document metadata (project info, doc number, etc.)
            output_filename: Optional custom filename
            
        Returns:
            Dict with file_path, file_size, format info
        """
        wb = Workbook()
        
        # Remove default sheet if we'll create multiple sheets
        if wb.sheetnames:
            wb.remove(wb.active)
        
        # Extract all tables from data
        tables = DataProcessor.extract_tables(data)
        
        if not tables:
            # No structured tables, create a single sheet with key-value pairs
            ws = wb.create_sheet("Summary")
            self._create_summary_sheet(ws, data, metadata)
        else:
            # Create sheet for each table
            for i, table in enumerate(tables):
                sheet_name = self._sanitize_sheet_name(table["name"], i)
                ws = wb.create_sheet(sheet_name)
                self._create_table_sheet(ws, table, metadata)
        
        # Generate filename
        if not output_filename:
            doc_num = metadata.get("document_number", "DOC")
            rev = metadata.get("revision", "0")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{doc_num}_Rev{rev}_{timestamp}.xlsx"
        
        output_filename = DataProcessor.sanitize_filename(output_filename)
        output_path = Settings.get_output_path(output_filename)
        
        # Save workbook
        wb.save(output_path)
        
        return {
            "file_path": str(output_path),
            "file_size_bytes": output_path.stat().st_size,
            "format": "excel",
            "generated_at": datetime.now().isoformat(),
            "sheets": len(wb.sheetnames)
        }
    
    def _create_summary_sheet(self, ws, data: Dict, metadata: Dict):
        """Create summary sheet for non-tabular data"""
        row = 1
        
        # Add header
        row = self._add_header(ws, metadata, row)
        row += 2
        
        # Add metadata section
        ws.cell(row, 1, "DOCUMENT INFORMATION").font = Font(size=12, bold=True)
        row += 1
        
        metadata_table = DataProcessor.format_metadata_table(metadata)
        for label, value in metadata_table["rows"]:
            ws.cell(row, 1, label).font = Font(bold=True)
            ws.cell(row, 2, value)
            row += 1
        
        row += 2
        
        # Add data section
        ws.cell(row, 1, "DATA").font = Font(size=12, bold=True)
        row += 1
        
        flat_data = DataProcessor.flatten_nested_dict(data)
        for key, value in flat_data.items():
            ws.cell(row, 1, key.replace('_', ' ').title()).font = Font(bold=True)
            ws.cell(row, 2, str(value))
            row += 1
        
        # Auto-fit columns
        self._auto_fit_columns(ws)
    
    def _create_table_sheet(self, ws, table: Dict, metadata: Dict):
        """Create sheet with table data"""
        row = 1
        
        # Add header
        row = self._add_header(ws, metadata, row)
        row += 1
        
        # Add table title
        ws.cell(row, 1, table["name"].replace('_', ' ').title()).font = Font(size=12, bold=True)
        row += 2
        
        # Add table headers
        headers = table["headers"]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row, col_idx, header)
            cell.font = self.styles["header"]["font"]
            cell.fill = self.styles["header"]["fill"]
            cell.alignment = self.styles["header"]["alignment"]
            cell.border = self.styles["header"]["border"]
        
        header_row = row
        row += 1
        
        # Add data rows
        rows_data = table["rows"]
        numeric_cols = DataProcessor.detect_numeric_columns(headers, rows_data)
        
        for data_row in rows_data:
            for col_idx, value in enumerate(data_row, 1):
                cell = ws.cell(row, col_idx, value)
                
                # Apply appropriate style
                if col_idx - 1 in numeric_cols:
                    cell.style = self.styles["number_cell"]
                    if isinstance(value, (int, float)):
                        cell.number_format = '#,##0.00' if isinstance(value, float) else '#,##0'
                else:
                    cell.font = self.styles["data_cell"]["font"]
                    cell.alignment = self.styles["data_cell"]["alignment"]
                    cell.border = self.styles["data_cell"]["border"]
            row += 1
        
        # Add totals row if numeric columns exist
        if numeric_cols:
            totals = DataProcessor.calculate_totals(headers, rows_data)
            if totals:
                ws.cell(row, 1, "TOTAL").font = Font(bold=True)
                ws.cell(row, 1).fill = self.styles["total_row"]["fill"]
                
                for col_idx, header in enumerate(headers, 1):
                    if header in totals:
                        cell = ws.cell(row, col_idx, totals[header])
                        cell.font = self.styles["total_row"]["font"]
                        cell.fill = self.styles["total_row"]["fill"]
                        cell.border = self.styles["total_row"]["border"]
                        cell.number_format = '#,##0.00'
        
        # Enable auto-filter
        ws.auto_filter.ref = f"A{header_row}:{get_column_letter(len(headers))}{header_row}"
        
        # Freeze top rows (header + table header)
        ws.freeze_panes = f"A{header_row + 1}"
        
        # Auto-fit columns
        self._auto_fit_columns(ws)
    
    def _add_header(self, ws, metadata: Dict, start_row: int) -> int:
        """Add document header section"""
        row = start_row
        
        # Title
        title = metadata.get("document_title", "Document")
        ws.merge_cells(f"A{row}:E{row}")
        cell = ws.cell(row, 1, title)
        cell.font = self.styles["title"]["font"]
        cell.alignment = self.styles["title"]["alignment"]
        row += 1
        
        # Project info
        project_name = metadata.get("project_name", "")
        if project_name:
            ws.merge_cells(f"A{row}:E{row}")
            cell = ws.cell(row, 1, f"Project: {project_name}")
            cell.font = Font(size=11, bold=True)
            cell.alignment = Alignment(horizontal="center")
            row += 1
        
        # Metadata table (2 columns)
        metadata_items = [
            ("Document No:", metadata.get("document_number", "N/A")),
            ("Revision:", metadata.get("revision", "0")),
            ("Date:", DataProcessor.format_date(metadata.get("date", datetime.now()))),
            ("Stage:", metadata.get("stage", "N/A")),
            ("Author:", metadata.get("author", Settings.DEFAULT_AUTHOR))
        ]
        
        for label, value in metadata_items:
            ws.cell(row, 1, label).font = Font(bold=True, size=9)
            ws.cell(row, 2, value).font = Font(size=9)
            row += 1
        
        return row
    
    def _auto_fit_columns(self, ws):
        """Auto-fit column widths"""
        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            
            for cell in column:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
            
            adjusted_width = min(max_length + 2, 50)  # Max width 50
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _sanitize_sheet_name(self, name: str, index: int) -> str:
        """Sanitize sheet name (Excel has 31 char limit)"""
        invalid_chars = [':', '\\', '/', '?', '*', '[', ']']
        for char in invalid_chars:
            name = name.replace(char, '_')
        
        # Limit to 31 characters
        if len(name) > 28:
            name = name[:28] + f"_{index}"
        
        return name
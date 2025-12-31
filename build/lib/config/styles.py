from openpyxl.styles import Font, PatternFill, Border, Side, Alignment

# Excel Styles Configuration
EXCEL_STYLES = {
    "header": {
        "font": Font(name="Calibri", size=11, bold=True, color="FFFFFF"),
        "fill": PatternFill(patternType="solid", fgColor="4472C4"),
        "alignment": Alignment(horizontal="center", vertical="center", wrap_text=True),
        "border": Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin")
        )
    },
    "title": {
        "font": Font(name="Calibri", size=14, bold=True, color="2C3E50"),
        "alignment": Alignment(horizontal="center", vertical="center")
    },
    "metadata": {
        "font": Font(name="Calibri", size=10, color="34495E"),
        "alignment": Alignment(horizontal="left", vertical="center")
    },
    "data_cell": {
        "font": Font(name="Calibri", size=10, color="000000"),
        "alignment": Alignment(horizontal="left", vertical="center"),
        "border": Border(
            left=Side(style="thin", color="CCCCCC"),
            right=Side(style="thin", color="CCCCCC"),
            top=Side(style="thin", color="CCCCCC"),
            bottom=Side(style="thin", color="CCCCCC")
        )
    },
    "number_cell": {
        "font": Font(name="Calibri", size=10, color="000000"),
        "alignment": Alignment(horizontal="right", vertical="center"),
        "border": Border(
            left=Side(style="thin", color="CCCCCC"),
            right=Side(style="thin", color="CCCCCC"),
            top=Side(style="thin", color="CCCCCC"),
            bottom=Side(style="thin", color="CCCCCC")
        )
    },
    "total_row": {
        "font": Font(name="Calibri", size=10, bold=True, color="000000"),
        "fill": PatternFill(patternType="solid", fgColor="E7E6E6"),
        "alignment": Alignment(horizontal="right", vertical="center"),
        "border": Border(
            left=Side(style="medium"),
            right=Side(style="medium"),
            top=Side(style="medium"),
            bottom=Side(style="double")
        )
    }
}

# PDF/HTML Styles Configuration
HTML_CSS_TEMPLATE = """
@page {
    size: A4;
    margin: 2cm;
    
    @top-left {
        content: "{{ project_name }}";
        font-family: Calibri, sans-serif;
        font-size: 9pt;
        color: #666;
    }
    
    @top-right {
        content: "{{ document_number }}";
        font-family: Calibri, sans-serif;
        font-size: 9pt;
        color: #666;
    }
    
    @bottom-center {
        content: "Page " counter(page) " of " counter(pages);
        font-family: Calibri, sans-serif;
        font-size: 9pt;
        color: #666;
    }
    
    @bottom-left {
        content: "Generated: {{ date }}";
        font-family: Calibri, sans-serif;
        font-size: 8pt;
        color: #999;
    }
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: Calibri, Arial, sans-serif;
    font-size: 11pt;
    color: #000;
    line-height: 1.6;
}

.header {
    text-align: center;
    border-bottom: 2px solid #4472C4;
    padding-bottom: 1cm;
    margin-bottom: 1.5cm;
}

.header h1 {
    font-size: 16pt;
    color: #2C3E50;
    margin-bottom: 0.3cm;
}

.header .metadata {
    display: table;
    width: 100%;
    margin-top: 0.5cm;
    border: 1px solid #ccc;
}

.header .metadata-row {
    display: table-row;
}

.header .metadata-cell {
    display: table-cell;
    padding: 0.2cm;
    border: 1px solid #ccc;
    font-size: 10pt;
}

.header .metadata-label {
    background-color: #F2F2F2;
    font-weight: bold;
    width: 30%;
}

h2 {
    font-size: 14pt;
    color: #2C3E50;
    margin-top: 1cm;
    margin-bottom: 0.5cm;
    border-bottom: 1px solid #4472C4;
    padding-bottom: 0.2cm;
}

h3 {
    font-size: 12pt;
    color: #34495E;
    margin-top: 0.7cm;
    margin-bottom: 0.3cm;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 0.5cm 0;
    page-break-inside: avoid;
}

table th {
    background-color: #4472C4;
    color: white;
    padding: 0.3cm;
    text-align: left;
    font-size: 10pt;
    font-weight: bold;
}

table td {
    padding: 0.25cm;
    border: 1px solid #ccc;
    font-size: 10pt;
}

table tr:nth-child(even) {
    background-color: #F9F9F9;
}

table tr:hover {
    background-color: #F0F0F0;
}

.total-row {
    font-weight: bold;
    background-color: #E7E6E6 !important;
    border-top: 2px solid #000;
}

p {
    margin-bottom: 0.5cm;
    text-align: justify;
}

ul, ol {
    margin-left: 1cm;
    margin-bottom: 0.5cm;
}

.section {
    margin-bottom: 1cm;
}

.note {
    background-color: #FFF9E6;
    border-left: 4px solid #FFC107;
    padding: 0.5cm;
    margin: 0.5cm 0;
}

.warning {
    background-color: #FFE6E6;
    border-left: 4px solid #F44336;
    padding: 0.5cm;
    margin: 0.5cm 0;
}
"""

# Word Styles Configuration
WORD_STYLES = {
    "heading1": {
        "font_name": "Calibri",
        "font_size": 16,
        "bold": True,
        "color": "2C3E50"
    },
    "heading2": {
        "font_name": "Calibri",
        "font_size": 14,
        "bold": True,
        "color": "34495E"
    },
    "normal": {
        "font_name": "Calibri",
        "font_size": 11,
        "color": "000000"
    },
    "table_header": {
        "font_name": "Calibri",
        "font_size": 10,
        "bold": True,
        "color": "FFFFFF",
        "background": "4472C4"
    }
}

INTERNAL_STYLES = {
    "excel": EXCEL_STYLES,
    "html_css": HTML_CSS_TEMPLATE,
    "word": WORD_STYLES
}
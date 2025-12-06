"""
Utility module for converting markdown output to DOCX or PDF format.
"""
import os
from pathlib import Path
from typing import Optional
import markdown2
from docx import Document
from docx.shared import Pt
from xhtml2pdf import pisa
from io import StringIO


def markdown_to_docx(markdown_file: str, output_file: Optional[str] = None) -> str:
    """
    Convert a markdown file to DOCX format.
    
    Args:
        markdown_file: Path to the input markdown file
        output_file: Path to the output DOCX file (optional, defaults to same name with .docx extension)
    
    Returns:
        Path to the created DOCX file
    """
    if output_file is None:
        output_file = str(Path(markdown_file).with_suffix('.docx'))
    
    # Read markdown content
    with open(markdown_file, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Create a new Document
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    # Parse markdown and add to document
    lines = markdown_content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            # Empty line
            doc.add_paragraph()
            i += 1
            continue
        
        # Check for headers
        if line.startswith('# '):
            # H1
            heading = doc.add_heading(line[2:], level=1)
            i += 1
        elif line.startswith('## '):
            # H2
            heading = doc.add_heading(line[3:], level=2)
            i += 1
        elif line.startswith('### '):
            # H3
            heading = doc.add_heading(line[4:], level=3)
            i += 1
        elif line.startswith('#### '):
            # H4
            heading = doc.add_heading(line[5:], level=4)
            i += 1
        elif line.startswith('##### '):
            # H5
            heading = doc.add_heading(line[6:], level=5)
            i += 1
        elif line.startswith('###### '):
            # H6
            heading = doc.add_heading(line[7:], level=6)
            i += 1
        elif line.startswith('- ') or line.startswith('* '):
            # Bullet list
            p = doc.add_paragraph(line[2:], style='List Bullet')
            i += 1
            # Continue adding list items
            while i < len(lines) and (lines[i].strip().startswith('- ') or lines[i].strip().startswith('* ')):
                doc.add_paragraph(lines[i].strip()[2:], style='List Bullet')
                i += 1
        elif line.startswith('1. ') or (line[0].isdigit() and '. ' in line[:5]):
            # Numbered list
            p = doc.add_paragraph(line.split('. ', 1)[1] if '. ' in line else line, style='List Number')
            i += 1
            # Continue adding list items
            while i < len(lines) and (lines[i].strip()[0].isdigit() if lines[i].strip() else False):
                next_line = lines[i].strip()
                if '. ' in next_line[:5]:
                    doc.add_paragraph(next_line.split('. ', 1)[1], style='List Number')
                i += 1
        elif line.startswith('**') and line.endswith('**'):
            # Bold text
            p = doc.add_paragraph()
            run = p.add_run(line[2:-2])
            run.bold = True
            i += 1
        elif line.startswith('*') and line.endswith('*') and not line.startswith('**'):
            # Italic text
            p = doc.add_paragraph()
            run = p.add_run(line[1:-1])
            run.italic = True
            i += 1
        else:
            # Regular paragraph
            # Handle inline formatting
            para = doc.add_paragraph()
            _add_formatted_text(para, line)
            i += 1
    
    # Save document
    doc.save(output_file)
    return output_file


def _add_formatted_text(paragraph, text):
    """Add text with inline formatting (bold, italic) to a paragraph."""
    import re
    
    # Split by markdown formatting
    parts = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', text)
    
    for part in parts:
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            # Bold
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith('*') and part.endswith('*') and not part.startswith('**'):
            # Italic
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        elif part.startswith('`') and part.endswith('`'):
            # Code
            run = paragraph.add_run(part[1:-1])
            run.font.name = 'Courier New'
        else:
            paragraph.add_run(part)


def markdown_to_pdf(markdown_file: str, output_file: Optional[str] = None) -> str:
    """
    Convert a markdown file to PDF format.
    
    Args:
        markdown_file: Path to the input markdown file
        output_file: Path to the output PDF file (optional, defaults to same name with .pdf extension)
    
    Returns:
        Path to the created PDF file
    """
    if output_file is None:
        output_file = str(Path(markdown_file).with_suffix('.pdf'))
    
    # Read markdown content
    with open(markdown_file, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Convert markdown to HTML
    html_content = markdown2.markdown(
        markdown_content,
        extras=['fenced-code-blocks', 'tables', 'break-on-newline']
    )
    
    # Add CSS styling
    html_with_style = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{
                size: A4;
                margin: 2cm;
            }}
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
                font-size: 11pt;
            }}
            h1 {{
                color: #2c3e50;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
                page-break-after: avoid;
            }}
            h2 {{
                color: #34495e;
                border-bottom: 2px solid #95a5a6;
                padding-bottom: 8px;
                margin-top: 30px;
                page-break-after: avoid;
            }}
            h3 {{
                color: #7f8c8d;
                margin-top: 25px;
                page-break-after: avoid;
            }}
            code {{
                background-color: #f4f4f4;
                padding: 2px 6px;
                font-family: 'Courier New', monospace;
                font-size: 10pt;
            }}
            pre {{
                background-color: #f4f4f4;
                padding: 15px;
                overflow-x: auto;
                page-break-inside: avoid;
            }}
            ul, ol {{
                margin-left: 20px;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin: 20px 0;
                page-break-inside: avoid;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }}
            th {{
                background-color: #3498db;
                color: white;
            }}
            p {{
                margin: 10px 0;
            }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    
    # Convert HTML to PDF using xhtml2pdf
    with open(output_file, 'w+b') as result_file:
        pisa_status = pisa.CreatePDF(
            StringIO(html_with_style),
            dest=result_file,
            encoding='utf-8'
        )
    
    # Check for errors
    if pisa_status.err:
        raise Exception(f"Error creating PDF: {pisa_status.err}")
    
    return output_file


def convert_output(markdown_file: str, output_format: str = 'pdf') -> str:
    """
    Convert markdown output to the specified format.
    
    Args:
        markdown_file: Path to the input markdown file
        output_format: Output format ('docx' or 'pdf')
    
    Returns:
        Path to the created output file
    """
    if not os.path.exists(markdown_file):
        raise FileNotFoundError(f"Markdown file not found: {markdown_file}")
    
    output_format = output_format.lower()
    
    if output_format == 'docx':
        return markdown_to_docx(markdown_file)
    elif output_format == 'pdf':
        return markdown_to_pdf(markdown_file)
    else:
        raise ValueError(f"Unsupported output format: {output_format}. Use 'docx' or 'pdf'.")


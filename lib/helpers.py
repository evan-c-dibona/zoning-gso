# lib/documents.py
from pathlib import Path
import fitz

def iter_pdf_lines( paths, skip ):
    for path in paths:
        with fitz.open( path ) as doc:
            lines = []
            for page in doc:
                lines.extend( page.get_text().split('\n')[skip:] )
            for line_no, line in enumerate( lines ):
                yield Path( path ).name, line_no, line, lines

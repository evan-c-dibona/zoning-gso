# lib/documents.py
from pathlib import Path
import fitz

def iter_pdf_lines( paths, skip ):
    for path in paths:
        line_no = 0
        with fitz.open( path ) as doc:
            for page in doc:
                for text in page.get_text().split('\n')[skip:]:
                    line_no += 1
                    yield Path( path ).name, line_no, text

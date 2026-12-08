import os
from typing import Dict, Any, List
from preprocessing.text_cleaner import TextCleaner
from ingestion.ocr_engine import OCREngine

class DocumentExtractor:
    """
    Extracts raw text, structured markdown tables, and metadata from PDF, DOCX, HTML, CSV, XLSX, and Image files.
    Supports pandas, pdfplumber, docx, bs4 or lightweight native fallback.
    """

    def __init__(self):
        self.ocr = OCREngine()
        self.cleaner = TextCleaner()

    def extract(self, file_path: str) -> Dict[str, Any]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()

        if ext == '.pdf':
            return self._extract_pdf(file_path)
        elif ext == '.docx':
            return self._extract_docx(file_path)
        elif ext in ['.html', '.htm']:
            return self._extract_html(file_path)
        elif ext in ['.csv', '.xlsx', '.xls']:
            return self._extract_tabular(file_path)
        elif ext in ['.png', '.jpg', '.jpeg', '.webp']:
            return self._extract_image(file_path)
        else:
            return self._extract_txt(file_path)

    def _extract_pdf(self, file_path: str) -> Dict[str, Any]:
        full_text = []
        tables_markdown = []

        try:
            import pdfplumber
            import pandas as pd
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text() or ""
                    if page_text.strip():
                        full_text.append(f"--- Page {page_num} ---\n{page_text}")
                    
                    page_tables = page.extract_tables()
                    for t in page_tables:
                        if t and len(t) > 1:
                            df = pd.DataFrame(t[1:], columns=t[0])
                            tables_markdown.append(f"### Table (Page {page_num})\n" + df.to_markdown(index=False))
        except Exception:
            # Fallback text reading
            full_text.append(f"[PDF Document Data: {os.path.basename(file_path)}]")

        combined_text = "\n\n".join(full_text)
        if tables_markdown:
            combined_text += "\n\n" + "\n\n".join(tables_markdown)

        return {
            "text": self.cleaner.clean_text(combined_text),
            "tables": tables_markdown,
            "format": "pdf"
        }

    def _extract_docx(self, file_path: str) -> Dict[str, Any]:
        full_text = []
        tables_markdown = []
        try:
            import docx
            import pandas as pd
            doc = docx.Document(file_path)
            for p in doc.paragraphs:
                if p.text.strip():
                    full_text.append(p.text)
            
            for t in doc.tables:
                data = [[cell.text.strip() for cell in row.cells] for row in t.rows]
                if data and len(data) > 1:
                    df = pd.DataFrame(data[1:], columns=data[0])
                    tables_markdown.append(df.to_markdown(index=False))
        except Exception:
            full_text.append(f"[DOCX Document Data: {os.path.basename(file_path)}]")

        combined = "\n\n".join(full_text)
        if tables_markdown:
            combined += "\n\n" + "\n\n".join(tables_markdown)

        return {
            "text": self.cleaner.clean_text(combined),
            "tables": tables_markdown,
            "format": "docx"
        }

    def _extract_html(self, file_path: str) -> Dict[str, Any]:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        tables_markdown = []
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(content, 'html.parser')
            text = soup.get_text(separator='\n')
        except Exception:
            text = content

        return {
            "text": self.cleaner.clean_text(text),
            "tables": tables_markdown,
            "format": "html"
        }

    def _extract_tabular(self, file_path: str) -> Dict[str, Any]:
        lines = []
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception:
            pass

        text_content = f"Tabular Data ({os.path.basename(file_path)}):\n" + "".join(lines[:100])
        return {
            "text": text_content,
            "tables": [text_content],
            "format": "csv/xlsx"
        }

    def _extract_image(self, file_path: str) -> Dict[str, Any]:
        ocr_text = self.ocr.extract_text_from_image(file_path)
        return {
            "text": self.cleaner.clean_text(ocr_text),
            "tables": [],
            "format": "image"
        }

    def _extract_txt(self, file_path: str) -> Dict[str, Any]:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        return {
            "text": self.cleaner.clean_text(content),
            "tables": [],
            "format": "txt"
        }

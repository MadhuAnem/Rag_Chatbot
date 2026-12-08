import re
import html

class TextCleaner:
    """
    Cleans raw extracted text from PDFs, DOCX, HTML, and OCR outputs.
    """

    @staticmethod
    def clean_text(text: str) -> str:
        if not text:
            return ""
        
        # Unescape HTML entities
        text = html.unescape(text)
        
        # Remove non-printable control characters except standard whitespace
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Normalize whitespace (multiple spaces -> single space, excessive newlines -> max double newline)
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove redundant boilerplate footers/headers commonly found in datasheets
        text = re.sub(r'Page \d+ of \d+', '', text, flags=re.IGNORECASE)
        text = re.sub(r'Confidential - Internal Use Only', '', text, flags=re.IGNORECASE)
        
        return text.strip()

    @staticmethod
    def remove_duplicates(texts: list[str]) -> list[str]:
        """Deduplicate lists of text blocks while preserving order."""
        seen = set()
        result = []
        for t in texts:
            cleaned = t.strip()
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                result.append(cleaned)
        return result

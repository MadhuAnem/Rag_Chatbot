import re
from typing import List, Dict, Any

class IntelligentChunker:
    """
    Section-aware document chunker that splits document text by section headers,
    preserves markdown tables without breaking rows, and tags every chunk with section metadata.
    """

    SECTION_HEADERS = [
        r"(?:##+\s*)?Specifications?",
        r"(?:##+\s*)?Features?",
        r"(?:##+\s*)?Performance",
        r"(?:##+\s*)?Installation",
        r"(?:##+\s*)?Maintenance",
        r"(?:##+\s*)?Troubleshooting",
        r"(?:##+\s*)?Warranty",
        r"(?:##+\s*)?Safety",
        r"(?:##+\s*)?Energy\s+Efficiency",
        r"(?:##+\s*)?Power\s+Consumption"
    ]

    def __init__(self, target_chunk_size: int = 700, chunk_overlap: int = 100):
        self.target_chunk_size = target_chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_document(self, content: str, parent_metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not content:
            return []

        # Split content into section blocks based on headers
        pattern = r'(?i)(' + '|'.join(self.SECTION_HEADERS) + r')'
        parts = re.split(pattern, content)

        sections = []
        current_section_title = "Overview"
        current_text = ""

        if len(parts) == 1:
            sections.append(("Overview", content))
        else:
            i = 0
            if parts[0].strip():
                sections.append(("Overview", parts[0]))
            i += 1
            while i < len(parts) - 1:
                sec_header = re.sub(r'^#+\s*', '', parts[i]).strip()
                sec_body = parts[i+1]
                sections.append((sec_header, sec_body))
                i += 2

        chunks = []
        chunk_idx = 0

        for sec_title, sec_body in sections:
            sec_chunks = self._slice_section(sec_body, sec_title, parent_metadata, chunk_idx)
            chunks.extend(sec_chunks)
            chunk_idx += len(sec_chunks)

        return chunks

    def _slice_section(self, text: str, section_title: str, meta: Dict[str, Any], start_idx: int) -> List[Dict[str, Any]]:
        text_clean = text.strip()
        if len(text_clean) <= self.target_chunk_size:
            chunk_meta = meta.copy()
            chunk_meta["section_title"] = section_title
            chunk_meta["chunk_id"] = f"{meta.get('filename', 'doc')}_{start_idx}"
            
            # Format header context
            formatted_text = f"[{meta.get('brand', '')} {meta.get('model', '')} | Section: {section_title}]\n{text_clean}"
            return [{"text": formatted_text, "raw_text": text_clean, "metadata": chunk_meta}]

        # Split by paragraphs or markdown tables
        paragraphs = re.split(r'\n\n+', text_clean)
        chunks = []
        current_block = ""

        for para in paragraphs:
            if len(current_block) + len(para) > self.target_chunk_size and current_block:
                chunk_meta = meta.copy()
                chunk_meta["section_title"] = section_title
                chunk_meta["chunk_id"] = f"{meta.get('filename', 'doc')}_{start_idx + len(chunks)}"
                formatted_text = f"[{meta.get('brand', '')} {meta.get('model', '')} | Section: {section_title}]\n{current_block.strip()}"
                chunks.append({"text": formatted_text, "raw_text": current_block.strip(), "metadata": chunk_meta})
                
                # Overlap
                current_block = current_block[-self.chunk_overlap:] if len(current_block) > self.chunk_overlap else ""
            
            current_block += "\n\n" + para if current_block else para

        if current_block.strip():
            chunk_meta = meta.copy()
            chunk_meta["section_title"] = section_title
            chunk_meta["chunk_id"] = f"{meta.get('filename', 'doc')}_{start_idx + len(chunks)}"
            formatted_text = f"[{meta.get('brand', '')} {meta.get('model', '')} | Section: {section_title}]\n{current_block.strip()}"
            chunks.append({"text": formatted_text, "raw_text": current_block.strip(), "metadata": chunk_meta})

        return chunks

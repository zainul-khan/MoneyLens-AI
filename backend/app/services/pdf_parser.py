import io
from pypdf import PdfReader

class PDFParser:
    @staticmethod
    def extract_text(file_bytes: bytes) -> str:
        """
        Reads bytes of a PDF file and extracts text page by page.
        """
        try:
            pdf_file = io.BytesIO(file_bytes)
            reader = PdfReader(pdf_file)
            
            pages_text = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    pages_text.append(text)
            
            return "\n\n--- Page Break ---\n\n".join(pages_text)
        except Exception as e:
            raise ValueError(f"Failed to parse PDF statement: {str(e)}")

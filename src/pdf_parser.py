import io
import re

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts text content from PDF file bytes."""
    text = ""
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    except Exception as e:
        print(f"Error parsing PDF with pypdf: {e}")
        # Fallback regex clean string if needed
    return text.strip()

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts text content from Word (.docx) file bytes."""
    text = ""
    try:
        import docx
        doc = docx.Document(io.BytesIO(file_bytes))
        for paragraph in doc.paragraphs:
            if paragraph.text:
                text += paragraph.text + "\n"
    except Exception as e:
        print(f"Error parsing DOCX: {e}")
    return text.strip()

def extract_text(file_bytes: bytes, file_name: str) -> str:
    """Main router function to extract text based on file extension."""
    filename_lower = file_name.lower()
    if filename_lower.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif filename_lower.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    else:
        # Fallback to plain text decoding
        try:
            return file_bytes.decode("utf-8", errors="ignore").strip()
        except Exception:
            return str(file_bytes)

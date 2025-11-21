import os
from typing import Optional
from pdfminer.high_level import extract_text
import docx

class CVParser:
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        try:
            text = extract_text(file_path)
            return text
        except Exception as e:
            print(f"Error parsing PDF: {e}")
            return ""

    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        try:
            doc = docx.Document(file_path)
            full_text = []
            for para in doc.paragraphs:
                full_text.append(para.text)
            return "\n".join(full_text)
        except Exception as e:
            print(f"Error parsing DOCX: {e}")
            return ""

    @staticmethod
    def parse_cv(file_path: str) -> str:
        """
        Detects file type and extracts text.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        _, ext = os.path.splitext(file_path)
        ext = ext.lower()

        if ext == ".pdf":
            return CVParser.extract_text_from_pdf(file_path)
        elif ext == ".docx":
            return CVParser.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")

if __name__ == "__main__":
    # Create dummy files for testing
    with open("test_cv.txt", "w") as f:
        f.write("This is a dummy text file, should fail.")
    
    try:
        print(CVParser.parse_cv("test_cv.txt"))
    except ValueError as e:
        print(f"Caught expected error: {e}")


import io

import fitz     #Extracts text from PDF pages
from docx import Document       #python-docx	Extracts paragraphs and tables from DOCX


def extract_resume_text(file_contents: bytes, extension: str) -> str:
    """
    Extract text from PDF or DOCX resume files.
    """

    extracted_text = ""

    if extension == ".pdf":
        with fitz.open(
            stream=file_contents,
            filetype="pdf"
        ) as pdf_document:

            extracted_text = "\n".join(
                page.get_text("text")
                for page in pdf_document
            )

    elif extension == ".docx":
        document = Document(io.BytesIO(file_contents))      #io.BytesIO	Reads DOCX directly from memory

        text_parts = []

        # Extract paragraph text
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Extract text from tables
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)

        extracted_text = "\n".join(text_parts)

    else:
        raise ValueError("Unsupported resume format")

    return extracted_text.strip()


import io
from pypdf import PdfReader
from docx import Document


def extract_text(file_bytes, filename):
    """
    Extract text from PDF or DOCX resumes.
    """

    if not file_bytes:
        raise ValueError("Uploaded file is empty.")

    filename = str(filename).lower().strip()

    try:

        # PDF PROCESSING
        if filename.endswith(".pdf"):

            reader = PdfReader(io.BytesIO(file_bytes))

            if reader.is_encrypted:
                raise ValueError("PDF is password protected.")

            extracted_text = []

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    extracted_text.append(page_text)

            text = "\n".join(extracted_text).strip()

            if not text:
                raise ValueError(
                    "No readable text found in PDF. "
                    "The PDF may be scanned and require OCR."
                )

            return text

        # DOCX PROCESSING
        elif filename.endswith(".docx"):

            document = Document(io.BytesIO(file_bytes))

            extracted_text = []

            # Extract paragraphs
            for paragraph in document.paragraphs:

                if paragraph.text.strip():
                    extracted_text.append(paragraph.text.strip())

            # Extract tables
            for table in document.tables:

                for row in table.rows:

                    row_text = " | ".join(
                        cell.text.strip()
                        for cell in row.cells
                    )

                    if row_text.strip():
                        extracted_text.append(row_text)

            text = "\n".join(extracted_text).strip()

            if not text:
                raise ValueError(
                    "No readable text found in DOCX."
                )

            return text

        else:
            raise ValueError(
                "Unsupported format. Only PDF and DOCX are supported."
            )

    except Exception as error:

        raise ValueError(
            f"Failed to process {filename}: {error}"
        ) from error

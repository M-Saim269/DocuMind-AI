
import fitz


def extract_text_from_pdf(uploaded_file):
    """
    Extract text from an uploaded PDF file.
    """

    try:
        pdf_bytes = uploaded_file.getvalue()

        pdf_document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        extracted_text = ""

        for page_number, page in enumerate(pdf_document):
            page_text = page.get_text()

            extracted_text += (
                f"\n--- Page {page_number + 1} ---\n"
                + page_text
            )

        total_pages = len(pdf_document)

        pdf_document.close()

        return {
            "success": True,
            "text": extracted_text,
            "total_pages": total_pages
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }

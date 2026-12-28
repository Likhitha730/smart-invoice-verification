
from io import BytesIO
from pathlib import Path


def extract_invoice_text(filename: str, content: bytes):
    notes = []
    ext = Path(filename).suffix.lower()

    # -------------------------------------------------
    # PDF: First try normal text extraction.
    # If a page has no selectable text, use OCR.
    # -------------------------------------------------
    if ext == ".pdf":
        try:
            import fitz
            from PIL import Image
            import pytesseract

            doc = fitz.open(stream=content, filetype="pdf")
            extracted_pages = []

            for page_number, page in enumerate(doc, start=1):
                page_text = page.get_text("text").strip()

                # Use normal PDF text if enough text is available.
                if len(page_text) >= 20:
                    extracted_pages.append(page_text)
                    continue

                # Otherwise, render the scanned page as an image.
                notes.append(
                    f"Page {page_number}: Little or no selectable text found. "
                    "Attempting OCR."
                )

                try:
                    pix = page.get_pixmap(
                        matrix=fitz.Matrix(300 / 72, 300 / 72),
                        alpha=False
                    )

                    image = Image.frombytes(
                        "RGB",
                        [pix.width, pix.height],
                        pix.samples
                    )

                    ocr_text = pytesseract.image_to_string(
                        image,
                        lang="eng",
                        config="--psm 6"
                    ).strip()

                    if ocr_text:
                        extracted_pages.append(ocr_text)
                        notes.append(
                            f"Page {page_number}: OCR extraction completed."
                        )
                    else:
                        extracted_pages.append("")
                        notes.append(
                            f"Page {page_number}: OCR did not detect readable text."
                        )

                except Exception as e:
                    extracted_pages.append("")
                    notes.append(
                        f"Page {page_number}: OCR failed: {e}"
                    )

            doc.close()

            final_text = "\n\n".join(
                text for text in extracted_pages if text
            ).strip()

            if not final_text:
                notes.append(
                    "No readable text could be extracted from this PDF."
                )

            return final_text, notes

        except ImportError as e:
            return "", [
                f"Missing dependency: {e}. "
                "Install PyMuPDF, Pillow and pytesseract."
            ]

        except Exception as e:
            return "", [f"PDF extraction failed: {e}"]

    # -------------------------------------------------
    # Images: Use Tesseract OCR.
    # -------------------------------------------------
    if ext in [".png", ".jpg", ".jpeg"]:
        try:
            from PIL import Image
            import pytesseract

            img = Image.open(BytesIO(content)).convert("RGB")

            text = pytesseract.image_to_string(
                img,
                lang="eng",
                config="--psm 6"
            ).strip()

            if not text:
                notes.append("OCR did not detect readable text in this image.")

            return text, notes

        except ImportError:
            return "", [
                "Image OCR dependencies are missing. "
                "Install Pillow and pytesseract, plus the Tesseract application."
            ]

        except Exception as e:
            return "", [
                f"Image OCR failed: {e}. "
                "Check that Tesseract is installed and on PATH."
            ]

    return "", ["Unsupported file type."]

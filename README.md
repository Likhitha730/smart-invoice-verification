# Smart Invoice Verification System: Leela Sai Likhitha

## The problem, in my words

The problem I wanted to solve was how to help an accounts clerk verify incoming invoices before they are processed for payment.

Invoices can arrive in different formats, including digital PDFs, scanned PDFs and images. Manually reviewing every invoice can be time-consuming, and important issues such as missing information, incorrect totals or duplicate invoices may be overlooked.

I built a Smart Invoice Verification System that helps a clerk extract invoice information, check basic consistency and identify potential issues that require further attention.

The application extracts details such as:
- Vendor name
- Invoice number
- Invoice date and due date
- Line items
- Subtotal, tax and grand total

It then performs verification checks, including required-field checks, arithmetic validation, date checks and duplicate detection against locally stored invoice history.

My main design decision was to keep the clerk involved in the final decision. The application identifies potential problems and supports verification, but it never automatically approves or pays an invoice.

## Questions I asked (and the answers), and questions I'd still ask

I considered the following questions while interpreting the challenge:

**1. Should the application support both digital and scanned invoices?**

I designed it to support digital PDFs and image files. I also extended PDF extraction to support scanned PDFs using OCR.

**2. Should extracted information be accepted automatically?**

No. Extracted information can contain errors, especially when OCR is used. The clerk should be able to review and correct the extracted information before relying on the verification results.

**3. How should duplicate invoices be identified?**

For this prototype, I used an exact match of the normalised vendor name and invoice number against the local invoice history.

**4. What should happen when a verification check fails?**

The application should clearly identify the issue and direct the invoice for human review rather than automatically approving it.

**Questions I'd still ask:**

- What invoice formats, languages and document qualities should the production system support?
- Should duplicate detection consider invoices across multiple entities, subsidiaries or accounting periods?
- Are there specific accounting rules or tax regulations that should be applied?
- Should the system integrate with an existing accounting or ERP platform?
- What level of audit logging, data retention and access control is required?
- Should uncertain extraction results be assigned confidence scores and routed to different review queues?

These questions would help define the requirements more precisely before developing a production-ready solution.

## Assumptions I made

Since the challenge allowed reasonable assumptions, I made the following decisions:

1. The initial version would be a lightweight web application that a clerk can use without a complicated setup.
2. PDF, PNG and JPG/JPEG files would be supported.
3. Digital PDFs would be processed using text extraction, while scanned PDFs and images would use OCR.
4. Extracted information would remain editable so that the clerk could correct errors.
5. The prototype would perform basic arithmetic checks between subtotal, tax and grand total.
6. Duplicate detection would use an exact normalised vendor-name and invoice-number match.
7. SQLite would be sufficient for storing invoice history during prototype testing.
8. The application would flag missing or inconsistent information rather than make payment decisions.
9. All extracted values would need to be checked against the original source document before final processing.

These assumptions keep the prototype focused while leaving room for future improvements.

## What I built and how to run it

I developed a web-based Smart Invoice Verification System using Python and Streamlit.

**Technology stack:**

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Web interface |
| PyMuPDF | PDF text extraction and page rendering |
| Tesseract OCR | Text recognition from scanned documents |
| pytesseract | Python integration with Tesseract |
| Pillow | Image processing |
| SQLite | Local invoice history and duplicate detection |
| Pandas | Data handling |

**Application workflow:**

1. The clerk uploads an invoice.
2. The application identifies the document format.
3. For normal PDFs, PyMuPDF extracts the available text.
4. For scanned PDFs and image files, Tesseract OCR extracts the text.
5. The extracted information is passed to the invoice field-extraction process.
6. The clerk can review and edit the extracted information.
7. The application performs verification checks.
8. Potential issues are displayed for human review.
9. Invoice information can be saved in local history, and verification results can be downloaded as JSON.

**How to run locally:**

Requirements:
- Python 3.11 or a compatible Python version
- Tesseract OCR installed separately for scanned-document support

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd smart-invoice-verification
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

`http://localhost:8501`

## How I checked it works

I tested the prototype using different invoice scenarios to check both normal processing and situations requiring human attention.

| Test scenario | What I checked | Result |
|---|---|---|
| Normal PDF invoice | Text extraction and verification | Successfully processed |
| Incorrect total | Subtotal and tax against grand total | Arithmetic mismatch identified |
| Missing invoice number | Required-field validation | Missing field identified |
| Duplicate invoice | Same vendor and invoice number uploaded again | Duplicate identified in local history |
| Invalid dates | Due date earlier than invoice date | Date warning displayed |
| Scanned PDF | OCR extraction using Tesseract | OCR extraction completed |
| JPG/PNG invoice | Image-based text extraction | OCR processing supported |

**Observations and limitations found during testing:**

- The scanned PDF test successfully extracted text using OCR.
- OCR does not guarantee accurate recognition of every number or character.
- Line-item extraction was not consistently successful, so the application warned the clerk when line items were missing.
- Dates in formats such as DD-MM-YYYY may require standardisation to YYYY-MM-DD for reliable validation.
- Duplicate detection currently checks local history and uses exact normalised vendor and invoice-number matching.
- Some extracted fields may need manual correction before verification.

I treated these observations as important findings rather than hiding them. They demonstrate why human verification is necessary.

The prototype is intended to assist invoice review, not replace accounting controls or human judgement.

## How I used AI tools

I used ChatGPT as a development assistant throughout the project.

I used it to:
- Break down the challenge requirements into smaller implementation tasks.
- Explore possible approaches for PDF extraction, OCR and invoice validation.
- Troubleshoot Python environment and dependency issues.
- Review implementation logic and identify potential edge cases.
- Generate synthetic invoice examples for testing different scenarios.
- Improve documentation and organise the verification process.

I did not rely on AI-generated output without checking it. I ran the application, tested different invoice scenarios, reviewed the extracted information against the source documents and checked the validation results.

The implementation uses Python, Streamlit, PyMuPDF, Tesseract OCR and SQLite.

AI assistance was used to accelerate development and problem-solving, while implementation decisions and testing were reviewed as part of the development process.

## What I'd do next with more time

If I had more time, I would focus on improving reliability, accuracy and production readiness.

1. **Improve line-item extraction:** Develop more reliable extraction for descriptions, quantities, unit prices and amounts, including complex invoice tables.
2. **Improve OCR accuracy:** Add image preprocessing, deskewing and better handling of low-quality scans.
3. **Improve date handling:** Support different date formats and normalise them consistently before validation.
4. **Add confidence-based review:** Highlight uncertain extracted fields so that clerks know exactly what needs attention.
5. **Improve duplicate detection:** Explore fuzzy matching to identify possible duplicates with slightly different vendor names or invoice formatting.
6. **Improve security:** Add authentication, access control, secure document handling and audit logs.
7. **Improve storage and scalability:** Move beyond local SQLite for a multi-user production environment.
8. **Add accounting integration:** Explore integration with accounting or ERP systems after defining the required business rules.

My priority would be to improve extraction reliability and make the review process more transparent before introducing more automation.

## Demo

GitHub repository: https://github.com/Likhitha730/smart-invoice-verification

Live application: https://smart-invoice-verification-aqektawybnn2lpqnxtdizh.streamlit.app/

The demonstration will cover:
- Uploading a normal invoice.
- Processing a scanned invoice using OCR.
- Reviewing extracted invoice information.
- Editing extracted information when necessary.
- Running verification checks.
- Identifying an incorrect total, missing information and a duplicate invoice.
- Explaining why the final decision remains with the clerk.

**Final principle:** The purpose of this system is not simply to extract invoice data. It is to help a clerk identify potential problems before an invoice is processed, while keeping verification transparent and human-controlled.

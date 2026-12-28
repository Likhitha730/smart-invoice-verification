# Verification Log

Fill this in after running the application. Do not claim a test passed until you have performed it.

| Test | Input | Expected result | Actual result | What was wrong / how checked |
|---|---|---|---|---|
| 1. Clean invoice | Clear PDF with complete fields | Required fields present; subtotal + tax = total | Pending | Compare every displayed field to the PDF |
| 2. Duplicate | Re-upload the clean invoice after saving it | Possible duplicate warning | Pending | Confirm vendor and invoice number match saved record |
| 3. Missing invoice number | Invoice with invoice number removed | Human review required | Pending | Confirm missing field warning |
| 4. Incorrect total | Subtotal 100 + tax 18, total 125 | Arithmetic mismatch review | Pending | Recalculate independently |
| 5. Scanned/blurred invoice | Image or scanned PDF | OCR result or explicit extraction limitation | Pending | Compare OCR text with visible scan |

## Evidence
Add screenshots or a short screen recording. Include both successful and failed/uncertain cases.

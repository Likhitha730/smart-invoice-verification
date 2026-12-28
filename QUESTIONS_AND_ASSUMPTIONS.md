# Questions & Assumptions

## Questions I would ask the council
1. What invoice file formats, languages, and scan quality do suppliers use?
2. Which currencies and tax rules must be supported?
3. Which invoice fields are mandatory before an invoice can be considered complete?
4. What makes two invoices duplicates in your payment workflow?
5. Can the tool access supplier records, purchase orders, and prior payments?
6. What are the data privacy, retention, hosting, and audit requirements?
7. Are local AI models allowed, or must extraction use an approved provider?
8. Who can correct extracted fields, and how should corrections be audited?

## Assumptions for this prototype
- Input: PDF, PNG, JPG and JPEG.
- Default display currency: INR unless detected; user can edit it.
- Duplicate candidate: same normalized vendor name and invoice number in this prototype's SQLite history.
- Arithmetic: subtotal + tax should equal grand total within 0.02 currency units.
- The application is a local demonstration, not a production payment system.
- Human review is mandatory before any real payment; the application has no payment or approval integration.
- Extracted AI/OCR values are suggestions and must be checked against the original invoice.

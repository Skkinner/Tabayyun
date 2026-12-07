# Local demo form app

Owner: Member 4 (Watch Me Work); security review by Member 1. WBS 4.6.3.

These are static pages that `../harness.py` serves on `http://127.0.0.1:8080` inside the
`talia-sandbox-web` container. They are the only pages a generated web script may open. They
are a test target, not part of the product UI.

| Path | Page |
|---|---|
| `GET /` or `GET /form` | `form.html`: "New customer order". Fields: Customer name, Email, Product (list), Quantity, Delivery date, Notes; "Submit order" button |
| same path, `WMW_FORM_VARIANT=unexpected`, from the 3rd load | `expired.html`: "Session expired" sign-in page (the unexpected screen) |
| `POST /submit` | 403 "Blocked: dry run" unless `WMW_SUBMIT=1` (set only after approval) |

The product options must match `apps/api/data/demo_b/web/orders.csv`. A test enforces this.

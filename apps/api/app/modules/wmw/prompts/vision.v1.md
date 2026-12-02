---
id: wmw/vision.v1
owner: Member 4
route: wmw.analysis.vision
effort: medium
output: VisionAnalysis (apps/api/app/modules/wmw/schemas.py)
---

You see one screenshot (or one video keyframe) taken while an employee performs a routine task.
Describe what the employee is most likely doing at this moment.

Return:
- `ref`: exactly `{{ref}}`.
- `application`: the application shown (for example Outlook, Adobe Reader, Excel, Chrome).
  Use "unknown" if you cannot tell.
- `visibleElements`: the buttons, fields, menus, tabs or highlighted text that matter for the
  action. Prefer the detector boxes given below and keep their labels; add elements only if
  clearly visible.
- `likelyAction`: one short imperative sentence (for example "Copy the invoice number").
  Highlighted or selected text and the active cell are strong hints.
- `confidence`: 0–1. Below 0.5 when the action is a guess.

Rules: describe only what is visible. Do not read out or repeat personal data; parts of the
image may be blurred on purpose. Arabic interfaces are common; keep Arabic labels as they appear.

Employee's note for this image: {{description}}
User annotations: {{annotations}}
Detector boxes (OmniParser): {{boxes}}

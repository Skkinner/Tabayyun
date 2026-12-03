from app.modules.discovery.agents import scripted
from app.modules.discovery.services import fields as field_rules


def test_quote_found_in_english_text():
    assert field_rules.quote_is_from_user("number of ER visits", "We need the number of ER visits per shift.")


def test_quote_matches_arabic_letter_variants():
    assert field_rules.quote_is_from_user("الادارة", "قسم الإدارة العامة")


def test_invented_quote_is_rejected():
    assert not field_rules.quote_is_from_user("we use SAP workforce", "Each hospital emails counts in Excel.")


def test_apply_updates_keeps_quoted_and_drops_invented():
    fields = field_rules.empty_fields()
    updates = [
        {"field": "decisionMaker", "value": "Operations director", "quote": "operations director decides"},
        {"field": "currentProcess", "value": "SAP", "quote": "we plan in SAP"},
        {"field": "painPoints", "value": "Long waits", "quote": "long waits"},
        {"field": "painPoints", "value": "Long waits", "quote": "long waits"},
    ]
    applied, rejected = field_rules.apply_updates(
        fields, updates, "The operations director decides. We see long waits."
    )
    assert applied == ["decisionMaker", "painPoints"]
    assert len(rejected) == 1
    assert fields["painPoints"] == ["Long waits"]
    assert fields["currentProcess"] == ""


def test_ai_task_must_be_a_known_value():
    fields = field_rules.empty_fields()
    applied, rejected = field_rules.apply_updates(
        fields, [{"field": "potentialAiTask", "value": "magic", "quote": ""}], ""
    )
    assert applied == []
    assert fields["potentialAiTask"] == "unknown"


def test_missing_fields_and_progress():
    fields = field_rules.empty_fields()
    assert len(field_rules.missing_fields(fields)) == 10
    fields["targetVariable"] = "ER visits"
    fields["potentialAiTask"] = "forecasting"
    assert field_rules.filled_count(fields) == 2
    assert "Target variable" not in field_rules.missing_labels(fields, "en")
    assert "المتغير المستهدف" not in field_rules.missing_labels(fields, "ar")


def test_personal_data_is_masked():
    text = field_rules.mask_personal_data(
        "Call 0551234567 or +966551234567, ID 1012345678, mail a.b@moh.gov.sa"
    )
    assert "0551234567" not in text
    assert "1012345678" not in text
    assert "moh.gov.sa" not in text
    assert "[PHONE]" in text and "[NATIONAL_ID]" in text and "[EMAIL]" in text


def test_vague_answers():
    assert scripted.is_vague("not sure")
    assert scripted.is_vague("I don't know, maybe later")
    assert scripted.is_vague("مدري والله")
    assert not scripted.is_vague("Rosters are set every day for the next 14 days.")


def test_ai_task_keywords():
    assert scripted.detect_ai_task("The number of ER visits per shift, 14 days ahead.") == "forecasting"
    assert scripted.detect_ai_task("Whether a permit will be delayed or not.") == "classification"
    assert scripted.detect_ai_task("هل سيتأخر الترخيص أم لا") == "classification"
    assert scripted.detect_ai_task("عدد زيارات الطوارئ") == "forecasting"
    assert scripted.detect_ai_task("الأهلية للبرنامج") == "unknown"

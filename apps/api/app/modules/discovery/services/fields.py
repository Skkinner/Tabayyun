import re

REQUIRED_FIELDS = [
    "businessObjective",
    "painPoints",
    "decisionToImprove",
    "decisionMaker",
    "currentProcess",
    "decisionFrequency",
    "targetVariable",
    "potentialAiTask",
    "successCriteria",
    "constraints",
]

OPTIONAL_FIELDS = ["stakeholders", "businessImpact"]

MANDATORY_FOR_APPROVAL = ["businessObjective", "decisionToImprove", "decisionMaker"]

LIST_FIELDS = ["constraints", "successCriteria", "stakeholders", "painPoints"]

AI_TASKS = [
    "forecasting",
    "classification",
    "regression",
    "clustering",
    "rule_based",
    "automation",
    "unknown",
]

FIELD_LABELS = {
    "businessObjective": {"en": "Business objective", "ar": "الهدف من العمل"},
    "decisionMaker": {"en": "Decision maker", "ar": "صاحب القرار"},
    "decisionToImprove": {"en": "Decision to improve", "ar": "القرار المراد تحسينه"},
    "currentProcess": {"en": "Current process", "ar": "الطريقة الحالية"},
    "constraints": {"en": "Constraints", "ar": "القيود"},
    "decisionFrequency": {"en": "Decision frequency", "ar": "تكرار القرار"},
    "successCriteria": {"en": "Success criteria", "ar": "معايير النجاح"},
    "potentialAiTask": {"en": "Potential AI task", "ar": "مهمة الذكاء الاصطناعي المحتملة"},
    "targetVariable": {"en": "Target variable", "ar": "المتغير المستهدف"},
    "stakeholders": {"en": "Stakeholders", "ar": "أصحاب المصلحة"},
    "painPoints": {"en": "Pain points", "ar": "نقاط الألم"},
    "businessImpact": {"en": "Business impact", "ar": "الأثر على العمل"},
}

ARABIC_DIACRITICS = "ًٌٍَُِّْـ"


def empty_fields():
    return {
        "businessObjective": "",
        "decisionMaker": "",
        "decisionToImprove": "",
        "currentProcess": "",
        "constraints": [],
        "decisionFrequency": "",
        "successCriteria": [],
        "potentialAiTask": "unknown",
        "targetVariable": None,
        "stakeholders": [],
        "painPoints": [],
        "businessImpact": "",
    }


def is_filled(fields, name):
    value = fields.get(name)
    if name == "potentialAiTask":
        return value is not None and value != "unknown"
    if name in LIST_FIELDS:
        return value is not None and len(value) > 0
    return value is not None and str(value).strip() != ""


def missing_fields(fields):
    result = []
    for name in REQUIRED_FIELDS:
        if not is_filled(fields, name):
            result.append(name)
    return result


def filled_count(fields):
    return len(REQUIRED_FIELDS) - len(missing_fields(fields))


def missing_labels(fields, locale):
    result = []
    for name in missing_fields(fields):
        result.append(FIELD_LABELS[name][locale])
    return result


def has_arabic(text):
    for letter in text:
        if "؀" <= letter <= "ۿ":
            return True
    return False


def normalize(text):
    text = text.lower()
    clean = ""
    for letter in text:
        if letter in ARABIC_DIACRITICS:
            continue
        if letter in "أإآ":
            letter = "ا"
        if letter == "ة":
            letter = "ه"
        if letter == "ى":
            letter = "ي"
        if letter.isalnum() or letter.isspace():
            clean = clean + letter
        else:
            clean = clean + " "
    return " ".join(clean.split())


def quote_is_from_user(quote, user_text):
    quote_clean = normalize(quote)
    user_clean = normalize(user_text)
    if quote_clean == "":
        return False
    if quote_clean in user_clean:
        return True
    quote_words = quote_clean.split()
    user_words = user_clean.split()
    found = 0
    for word in quote_words:
        if word in user_words:
            found = found + 1
    return found / len(quote_words) >= 0.7


def apply_updates(fields, updates, user_text):
    applied = []
    rejected = []
    for update in updates:
        name = update["field"]
        value = update["value"].strip()
        if value == "":
            continue
        if name == "potentialAiTask":
            if value in AI_TASKS:
                fields[name] = value
                applied.append(name)
            else:
                rejected.append(update)
            continue
        if not quote_is_from_user(update["quote"], user_text):
            rejected.append(update)
            continue
        if name in LIST_FIELDS:
            current = fields.get(name) or []
            if value not in current:
                current.append(value)
            fields[name] = current
        else:
            fields[name] = value
        if name not in applied:
            applied.append(name)
    return applied, rejected


def mask_personal_data(text):
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", text)
    text = re.sub(r"(\+?966|0)5\d{8}", "[PHONE]", text)
    text = re.sub(r"\b[12]\d{9}\b", "[NATIONAL_ID]", text)
    return text

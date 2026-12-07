import re

ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
NUMBER_PATTERN = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")


def western_digits(text):
    result = []
    for char in str(text or ""):
        if char in ARABIC_DIGITS:
            result.append(str(ARABIC_DIGITS.index(char)))
        elif char in PERSIAN_DIGITS:
            result.append(str(PERSIAN_DIGITS.index(char)))
        elif char == "٬":
            result.append(",")
        elif char == "٫":
            result.append(".")
        else:
            result.append(char)
    return "".join(result)


def canonical(token):
    value = token.replace(",", "")
    whole = value
    fraction = ""
    if "." in value:
        whole, fraction = value.split(".", 1)
        fraction = fraction.rstrip("0")
    whole = whole.lstrip("0") or "0"
    if fraction:
        return whole + "." + fraction
    return whole


def numbers_in(text):
    found = []
    for match in NUMBER_PATTERN.finditer(western_digits(text)):
        found.append(canonical(match.group(0)))
    return found


def allowed_numbers(items):
    allowed = set()
    for item in items:
        for part in (item.get("label"), item.get("value"), item.get("source")):
            for number in numbers_in(part):
                allowed.add(number)
    return allowed


def refs_of(section):
    refs = section.get("evidenceRefs")
    if refs is None:
        refs = section.get("evidence_refs")
    return refs or []


def without_ids(text, ids):
    result = str(text or "")
    for item_id in sorted(ids, key=len, reverse=True):
        result = result.replace(item_id, " ")
    return result


def check_grounding(sections, items):
    allowed = allowed_numbers(items)
    ids = set()
    for item in items:
        ids.add(item["id"])
    checked = 0
    grounded = 0
    ungrounded = []
    unknown = []
    without_evidence = []
    for section in sections:
        for number in numbers_in(without_ids(section.get("body"), ids)):
            checked = checked + 1
            if number in allowed:
                grounded = grounded + 1
            elif number not in ungrounded:
                ungrounded.append(number)
        refs = refs_of(section)
        if len(refs) == 0:
            without_evidence.append(section.get("key"))
        for ref in refs:
            if ref not in ids and ref not in unknown:
                unknown.append(ref)
    return {
        "passed": len(ungrounded) == 0 and len(unknown) == 0 and len(without_evidence) == 0,
        "numbersChecked": checked,
        "groundedCount": grounded,
        "ungrounded": ungrounded,
        "unknownRefs": unknown,
        "sectionsWithoutEvidence": without_evidence,
    }

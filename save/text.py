"""A reading as plain text, to keep or
copy."""

import re


def file_name(doc, ext):
    name = doc["for"] or doc["title"]
    clean = re.sub(r"[^A-Za-z0-9 ]", "", name)
    clean = " ".join(clean.split())[:40]
    return f"1611 reading - {clean or 'Bible'}.{ext}"


def to_text(doc):
    lines = ["THE 1611 ORACLE", ""]
    if doc["for"]:
        lines.append(f"For: {doc['for']}")
    if doc["question"]:
        lines.append(f"Question: {doc['question']}")
    if doc["number"] is not None:
        lines.append(f"Number: {doc['number']}")
    lines.append(doc["date"])
    lines += ["", doc["title"].upper(), ""]
    if doc["opening"]:
        lines += [doc["opening"], ""]
    if doc["verse_text"]:
        lines += [doc["verse_ref"] + " (King James)",
                  doc["verse_text"], ""]
    if doc["key_word"]:
        lines += [doc["key_word"], ""]
    for head, body in doc["sections"]:
        if isinstance(body, list):
            body = "\n".join(f"- {x}" for x in body)
        lines += [head.upper(), body, ""]
    if doc["counsel"]:
        lines += ["COUNSEL", doc["counsel"], ""]
    if doc["caution"]:
        lines += [doc["caution"], ""]
    lines.append("For reflection, not prophecy.")
    return "\n".join(lines)

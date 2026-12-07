"""The reading, written by Claude from the
evidence the app gathered."""

from api import client
from api.prompt import READING_TOOL
from api.prompt import SYSTEM
from api.prompt import build_evidence

SENSES = ["literal", "allegorical", "moral",
          "anagogical"]
FIELDS = ["title", "opening", "key_ref",
          "key_word", "counsel", "caution"]


def clean(data):
    """Every field present and a string."""
    data = data if isinstance(data, dict) else {}
    for k in SENSES + FIELDS:
        v = data.get(k)
        data[k] = v.strip() if isinstance(v, str) else ""
    return data


def reading(evidence, api_key,
            model=client.DEFAULT_MODEL):
    """Returns the reading as a dict.
    Raises client.ApiError on failure."""
    body = {
        "model": model,
        "max_tokens": 4000,
        "system": SYSTEM,
        "tools": [READING_TOOL],
        "tool_choice": {"type": "auto"},
        "messages": [{
            "role": "user",
            "content": build_evidence(evidence),
        }],
    }
    reply = client.post(body, api_key)
    found = client.tool_input(reply, "write_reading")
    if found is None:
        found = client.loads(client.text_of(reply))
    return clean(found)

"""Talks to the Anthropic API.

The key comes from Streamlit secrets
(ANTHROPIC_API_KEY). It is never written
into the code or into GitHub.
"""

import json

import requests

URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = "claude-sonnet-5-5"


class ApiError(Exception):
    pass


def post(body, api_key, timeout=180):
    """Sends one request; returns the reply."""
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    try:
        r = requests.post(URL, json=body,
                          headers=headers,
                          timeout=timeout)
    except requests.RequestException as e:
        raise ApiError(str(e)) from e
    if r.status_code != 200:
        raise ApiError(
            f"API error {r.status_code}: {r.text[:300]}"
        )
    return r.json()


def text_of(reply):
    return "".join(
        b.get("text", "")
        for b in reply.get("content", [])
        if b.get("type") == "text"
    )


def tool_input(reply, name):
    for b in reply.get("content", []):
        if b.get("type") == "tool_use" and \
                b.get("name") == name and \
                isinstance(b.get("input"), dict):
            return b["input"]
    return None


def loads(text):
    """Lenient JSON from a text reply."""
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < start:
        raise ApiError("No JSON in the reply.")
    try:
        return json.loads(text[start:end + 1],
                          strict=False)
    except ValueError as e:
        raise ApiError(
            "The reply was cut off. Please try"
            " again."
        ) from e

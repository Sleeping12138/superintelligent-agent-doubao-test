import uuid
import json
import pytest
import httpx
from tests.conftest import parse_sse_events, event_types

@pytest.fixture
def conversation_id():
    return f"test-{uuid.uuid4().hex[:12]}"

def collect_stream(http_client: httpx.Client, endpoint: str, params: dict) -> tuple[list[dict], str]:
    response = http_client.get(endpoint, params=params)
    response.raise_for_status()
    raw = response.text
    events = parse_sse_events(raw)
    return events, raw

def assert_valid_sse_protocol(events: list[dict]):
    types = event_types(events)
    assert len(events) > 0, "SSE stream must not be empty"
    for i, e in enumerate(events):
        assert "type" in e, f"event {i} missing type field"
        assert e["type"] in ("thinking", "text", "reference", "recommend"), \
            f"event {i} invalid type: {e['type']}"
    assert types[0] == "thinking", f"stream must start with thinking, got: {types[0]}"
    first_text = next((i for i, t in enumerate(types) if t == "text"), None)
    if first_text is not None:
        for t in types[first_text:]:
            assert t != "thinking", "thinking must not appear after text"

def assert_reference_valid(reference_events: list[dict]):
    for e in reference_events:
        content_str = e.get("content", "[]")
        refs = json.loads(content_str) if isinstance(content_str, str) else content_str
        assert isinstance(refs, list)
        for ref in refs:
            assert "url" in ref
            assert ref.get("url", "").startswith("http")

def assert_recommend_valid(recommend_events: list[dict]):
    for e in recommend_events:
        content_str = e.get("content", "[]")
        recs = json.loads(content_str) if isinstance(content_str, str) else content_str
        assert isinstance(recs, list)
        for rec in recs:
            assert isinstance(rec, str)

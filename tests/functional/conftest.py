import uuid
import pytest
import httpx
from tests.conftest import parse_sse_events, events_of_type

@pytest.fixture
def deep_conversation_id():
    return f"func-test-{uuid.uuid4().hex[:12]}"

def stream_thinking_text(http_client: httpx.Client, endpoint: str, params: dict) -> str:
    resp = http_client.get(endpoint, params=params)
    resp.raise_for_status()
    events = parse_sse_events(resp.text)
    think = events_of_type(events, "thinking")
    return "".join(e.get("content", "") for e in think)

def stream_text(http_client: httpx.Client, endpoint: str, params: dict) -> str:
    resp = http_client.get(endpoint, params=params)
    resp.raise_for_status()
    events = parse_sse_events(resp.text)
    texts = events_of_type(events, "text")
    return "".join(e.get("content", "") for e in texts)

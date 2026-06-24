import json
import pytest
import yaml
import httpx
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.yaml"

@pytest.fixture(scope="session")
def config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

@pytest.fixture(scope="session")
def base_url(config):
    return config["dodo_agent"]["base_url"]

@pytest.fixture(scope="session")
def endpoints(config):
    return config["dodo_agent"]["endpoints"]

@pytest.fixture(scope="session")
def timeout(config):
    return config["dodo_agent"]["timeout_seconds"]

@pytest.fixture(scope="session")
def http_client(base_url, timeout):
    client = httpx.Client(base_url=base_url, timeout=httpx.Timeout(timeout))
    yield client
    client.close()

def parse_sse_events(text: str) -> list[dict]:
    events = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return events

def event_types(events: list[dict]) -> list[str]:
    return [e.get("type", "") for e in events]

def events_of_type(events: list[dict], type_name: str) -> list[dict]:
    return [e for e in events if e.get("type") == type_name]

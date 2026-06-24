import json
import pytest
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent / "fixtures"
DOCUMENTS_DIR = FIXTURES_DIR / "documents"
GROUND_TRUTH_PATH = FIXTURES_DIR / "ground_truth.json"

@pytest.fixture(scope="session")
def ground_truth():
    if not GROUND_TRUTH_PATH.exists():
        return {}
    with open(GROUND_TRUTH_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

@pytest.fixture(scope="session")
def documents_dir():
    return DOCUMENTS_DIR

@pytest.fixture(scope="session")
def available_documents(documents_dir):
    if not documents_dir.exists():
        return []
    return sorted([p.name for p in documents_dir.iterdir() if p.is_file()])

@pytest.fixture
def rag_conversation_id():
    import uuid
    return f"rag-test-{uuid.uuid4().hex[:12]}"

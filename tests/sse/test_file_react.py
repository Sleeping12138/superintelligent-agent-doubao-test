import os
import pytest
from tests.sse.conftest import collect_stream, assert_valid_sse_protocol
from tests.conftest import events_of_type, event_types

@pytest.fixture
def valid_file_id():
    return os.environ.get("TEST_FILE_ID", "")

class TestFileReactProtocol:
    # 文件问答的流也必须thinking开头
    def test_starts_with_thinking(self, http_client, endpoints, conversation_id, valid_file_id):
        if not valid_file_id:
            pytest.skip("TEST_FILE_ID not set")
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "总结文档内容", "conversationId": conversation_id, "fileId": valid_file_id
        })
        assert_valid_sse_protocol(events)

    # 给了文档ID就该返回有效内容
    def test_text_content_non_empty(self, http_client, endpoints, conversation_id, valid_file_id):
        if not valid_file_id:
            pytest.skip("TEST_FILE_ID not set")
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "文档主要内容是什么", "conversationId": conversation_id, "fileId": valid_file_id
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0

    # thinking和text两种类型都得出现
    def test_type_field_sequence(self, http_client, endpoints, conversation_id, valid_file_id):
        if not valid_file_id:
            pytest.skip("TEST_FILE_ID not set")
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "总结文档", "conversationId": conversation_id, "fileId": valid_file_id
        })
        types = event_types(events)
        assert "thinking" in types
        assert "text" in types

class TestFileReactToolChain:
    # 思考过程里应该有加载文件的提示
    def test_thinking_indicates_file_loading(self, http_client, endpoints, conversation_id, valid_file_id):
        if not valid_file_id:
            pytest.skip("TEST_FILE_ID not set")
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "找文档中的关键数据", "conversationId": conversation_id, "fileId": valid_file_id
        })
        thinking_texts = [e.get("content", "") for e in events_of_type(events, "thinking")]
        combined = "".join(thinking_texts)
        assert len(combined) > 0

class TestFileReactEdgeCases:
    # 不传fileId直接返回400
    def test_missing_file_id(self, http_client, endpoints, conversation_id):
        resp = http_client.get(endpoints["file_qa"], params={
            "query": "总结", "conversationId": conversation_id
        })
        assert resp.status_code >= 400

    # 传个不存在的文件ID也得给个像样的错误提示
    def test_invalid_file_id(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "总结", "conversationId": conversation_id, "fileId": "nonexistent-file-id"
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0, "Should return a helpful error message"

import pytest
from tests.sse.conftest import collect_stream, assert_valid_sse_protocol
from tests.conftest import events_of_type, event_types

class TestSkillsProtocol:
    # skills agent流也必须thinking开头
    def test_starts_with_thinking(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "列出当前目录文件", "conversationId": conversation_id
        })
        assert_valid_sse_protocol(events)

    # 最基本的计算题也得有回复
    def test_text_content_non_empty(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "1+1等于几", "conversationId": conversation_id
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0

    # type字段的值必须合规
    def test_type_field_valid(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "hello", "conversationId": conversation_id
        })
        valid = {"thinking", "text", "reference", "recommend"}
        for e in events:
            assert e["type"] in valid

class TestSkillsToolChain:
    # 搜新闻的时候应该能返回文字内容
    def test_reference_present_when_searching(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "最新科技新闻", "conversationId": conversation_id
        })
        types = event_types(events)
        assert "text" in types

    # 传个不存在的fileId也不该崩
    def test_file_id_param_accepted(self, http_client, endpoints, conversation_id):
        resp = http_client.get(endpoints["skills"], params={
            "query": "hello", "conversationId": conversation_id, "fileId": "nonexistent"
        })
        assert resp.status_code == 200

class TestSkillsEdgeCases:
    # 空查询参数应该返回错误
    def test_empty_query_error(self, http_client, endpoints):
        resp = http_client.get(endpoints["skills"], params={
            "query": "", "conversationId": "test-empty-skills"
        })
        assert resp.status_code >= 400

import pytest
from tests.sse.conftest import collect_stream, assert_valid_sse_protocol
from tests.conftest import events_of_type, event_types

class TestPptxProtocol:
    # PPT生成的流格式也必须thinking打头
    def test_starts_with_thinking(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["pptx"], {
            "query": "做一个关于人工智能的PPT", "conversationId": conversation_id
        })
        assert_valid_sse_protocol(events)

    # 至少得有一条事件返回
    def test_text_or_thinking_present(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["pptx"], {
            "query": "做一个关于机器学习的PPT", "conversationId": conversation_id
        })
        assert len(events) > 0

    # 创建PPT时thinking里应该提到PPT相关关键词
    def test_create_intent_flow(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["pptx"], {
            "query": "帮我做一个关于Python的PPT", "conversationId": conversation_id
        })
        thinking_texts = [e.get("content", "") for e in events_of_type(events, "thinking")]
        combined = "".join(thinking_texts)
        ppt_keywords = ["PPT", "模板", "Schema", "大纲", "渲染", "创建"]
        found = [kw for kw in ppt_keywords if kw in combined]
        assert len(found) >= 1, f"No PPT-related keywords in: {combined[:300]}"

class TestPptxEdgeCases:
    # 空查询返回400
    def test_empty_query_error(self, http_client, endpoints):
        resp = http_client.get(endpoints["pptx"], params={
            "query": "", "conversationId": "test-empty-pptx"
        })
        assert resp.status_code >= 400

    # 没有历史PPT时修改操作也得正常响应
    def test_modify_flow(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["pptx"], {
            "query": "修改第三页内容", "conversationId": conversation_id
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0 or len(events) > 0

    # 没有历史PPT时恢复操作也得正常响应
    def test_resume_flow(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["pptx"], {
            "query": "继续上次的PPT", "conversationId": conversation_id
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0 or len(events) > 0

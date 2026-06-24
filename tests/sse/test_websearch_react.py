import json
import pytest
from tests.sse.conftest import (
    collect_stream, assert_valid_sse_protocol,
    assert_reference_valid, assert_recommend_valid
)
from tests.conftest import events_of_type, event_types

class TestWebSearchProtocol:
    # 检查返回的每一行是不是合法的JSON格式
    def test_every_line_is_json(self, http_client, endpoints, conversation_id):
        _, raw = collect_stream(http_client, endpoints["websearch"], {
            "query": "今天天气怎么样", "conversationId": conversation_id
        })
        for line in raw.split("\n"):
            line = line.strip()
            if not line:
                continue
            try:
                json.loads(line)
            except json.JSONDecodeError:
                pytest.fail(f"Non-JSON line: {line[:100]}")

    # type字段只能取thinking/text/reference/recommend四种
    def test_type_field_valid(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "今天天气怎么样", "conversationId": conversation_id
        })
        valid = {"thinking", "text", "reference", "recommend"}
        for e in events:
            assert e["type"] in valid, f"Invalid type: {e.get('type')}"

    # 流式响应的第一条消息必须是thinking类型
    def test_starts_with_thinking(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "今天天气怎么样", "conversationId": conversation_id
        })
        assert_valid_sse_protocol(events)

    # text内容只能出现在thinking之后，不能反过来
    def test_text_after_thinking(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "Python是什么", "conversationId": conversation_id
        })
        types = event_types(events)
        text_idx = [i for i, t in enumerate(types) if t == "text"]
        think_idx = [i for i, t in enumerate(types) if t == "thinking"]
        if text_idx and think_idx:
            assert max(think_idx) < max(text_idx)

    # 搜索引用的URL必须以http开头才算合法
    def test_reference_has_valid_urls(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "2025年AI最新进展", "conversationId": conversation_id
        })
        refs = events_of_type(events, "reference")
        if refs:
            assert_reference_valid(refs)

    # 推荐问题必须是一个字符串数组
    def test_recommend_is_string_array(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "推荐Python入门书籍", "conversationId": conversation_id
        })
        recs = events_of_type(events, "recommend")
        if recs:
            assert_recommend_valid(recs)

    # 最简单的1+1问题也得有文字回复
    def test_text_content_non_empty(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "1+1等于几", "conversationId": conversation_id
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0, "Text content should not be empty"

class TestWebSearchToolChain:
    # 只要调了搜索就应该有thinking事件
    def test_thinking_exists(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "最近的诺贝尔奖得主", "conversationId": conversation_id
        })
        think = events_of_type(events, "thinking")
        assert len(think) > 0, "Must have at least one thinking event"

    # 确认搜索结果返回的链接格式合法
    def test_reference_urls_start_with_http(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "2025年奥斯卡最佳影片", "conversationId": conversation_id
        })
        refs = events_of_type(events, "reference")
        if refs:
            content = refs[0].get("content", "[]")
            items = json.loads(content) if isinstance(content, str) else content
            for item in items:
                assert item.get("url", "").startswith("http")

class TestWebSearchEdgeCases:
    # 空查询参数直接返回400以上错误
    def test_empty_query_returns_error(self, http_client, endpoints):
        resp = http_client.get(endpoints["websearch"], params={
            "query": "", "conversationId": "test-empty"
        })
        assert resp.status_code >= 400

    # query参数都没传也该报错
    def test_missing_query_param(self, http_client, endpoints):
        resp = http_client.get(endpoints["websearch"], params={
            "conversationId": "test-missing"
        })
        assert resp.status_code >= 400

    # 同一个会话ID连续发三次不应该崩
    def test_same_conversation_id_stress(self, http_client, endpoints):
        cid = f"test-stress-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        for i in range(3):
            resp = http_client.get(endpoints["websearch"], params={
                "query": f"test query {i}", "conversationId": cid
            })
            assert resp.status_code == 200

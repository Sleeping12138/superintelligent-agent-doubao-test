import pytest
from tests.sse.conftest import collect_stream, assert_valid_sse_protocol
from tests.conftest import events_of_type, event_types

class TestDeepResearchProtocol:
    # 深度研究也一样，第一条必须是thinking
    def test_starts_with_thinking(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["deep_research"], {
            "query": "分析2025年AI芯片市场规模", "conversationId": conversation_id
        })
        assert_valid_sse_protocol(events)

    # 简单计算问题也得有最终回答
    def test_text_content_non_empty(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["deep_research"], {
            "query": "1+1等于几", "conversationId": conversation_id
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0

class TestDeepResearchPhases:
    # 深度研究的四个阶段标记至少要出现一个
    def test_clarification_phase_indicators(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["deep_research"], {
            "query": "分析2025年AI芯片市场规模", "conversationId": conversation_id
        })
        thinking_texts = [e.get("content", "") for e in events_of_type(events, "thinking")]
        combined = "".join(thinking_texts)
        assert any(phrase in combined for phrase in [
            "分析您的需求", "需求分析", "研究主题", "执行计划", "研究报告"
        ]), f"Missing phase indicators in: {combined[:500]}"

    # 一定要有执行计划这个阶段
    def test_plan_phase_present(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["deep_research"], {
            "query": "对比特斯拉和比亚迪", "conversationId": conversation_id
        })
        thinking_texts = [e.get("content", "") for e in events_of_type(events, "thinking")]
        combined = "".join(thinking_texts)
        assert "执行计划" in combined or "plan" in combined.lower(), "Must include plan phase indicator"

    # 批判反思阶段也得有
    def test_critique_phase_present(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["deep_research"], {
            "query": "中国电动车市场分析", "conversationId": conversation_id
        })
        thinking_texts = [e.get("content", "") for e in events_of_type(events, "thinking")]
        combined = "".join(thinking_texts)
        has_critique = "评估" in combined or "critique" in combined.lower()
        assert has_critique, f"Missing critique phase in: {combined[:300]}"

class TestDeepResearchEdgeCases:
    # 空查询直接返回错误
    def test_empty_query_error(self, http_client, endpoints):
        resp = http_client.get(endpoints["deep_research"], params={
            "query": "", "conversationId": "test-empty-dr"
        })
        assert resp.status_code >= 400

    # 需求太模糊时要么追问要么直接生成
    def test_insufficient_info_handling(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["deep_research"], {
            "query": "帮我写个东西", "conversationId": conversation_id
        })
        thinking_texts = [e.get("content", "") for e in events_of_type(events, "thinking")]
        combined = "".join(thinking_texts)
        has_text = len(events_of_type(events, "text")) > 0
        assert has_text or "补充" in combined, "Should either clarify or generate text"

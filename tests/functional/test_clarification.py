import pytest
from tests.functional.conftest import stream_thinking_text

class TestClarification:
    # 需求足够明确时应该直接跳过澄清阶段
    def test_requirement_sufficient_skips_clarification(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "分析2025年AI芯片市场规模",
            "conversationId": deep_conversation_id
        })
        assert "需求分析完成" in thinking or "信息充足" in thinking, \
            f"Should indicate sufficient info: {thinking[:300]}"
        assert "需要补充信息" not in thinking

    # 需求太模糊就得停下来问清楚
    def test_requirement_insufficient_triggers_clarification(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "帮我写个东西",
            "conversationId": deep_conversation_id
        })
        assert "需要补充信息" in thinking or "暂停" in thinking or "补充" in thinking, \
            f"Should request clarification: {thinking[:300]}"

    # "分析一下"这种没头没尾的也得处理
    def test_requirement_boundary_vague(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "分析一下",
            "conversationId": deep_conversation_id
        })
        assert len(thinking) > 0, "Should produce thinking output even for vague query"

    # 问最新事件时系统得知道当前时间
    def test_requirement_time_sensitive(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "最新的AI事件",
            "conversationId": deep_conversation_id
        })
        assert len(thinking) > 0, "Should handle time-sensitive queries"

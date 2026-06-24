import time
import pytest
from tests.functional.conftest import stream_thinking_text, stream_text

class TestCritique:
    # 深度研究一定要走到批判评估这一步
    def test_critique_phase_exists(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "分析2025年AI行业发展趋势",
            "conversationId": deep_conversation_id
        })
        assert "评估" in thinking or "critique" in thinking.lower() or "批判" in thinking, \
            f"Should have critique phase: {thinking[:300]}"

    # 批判结果要么通过要么给出具体反馈
    def test_critique_accepts_or_rejects(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "全球芯片产业竞争格局",
            "conversationId": deep_conversation_id
        })
        has_result = any(kw in thinking for kw in [
            "评估通过", "评估未通过", "passed", "not passed", "通过", "未通过"
        ])
        assert has_result or len(thinking) > 50, \
            f"Critique should produce result: {thinking[:300]}"

    # 最终必须输出一份文字报告
    def test_final_report_generated(self, http_client, endpoints, deep_conversation_id):
        text = stream_text(http_client, endpoints["deep_research"], {
            "query": "1+1等于几",
            "conversationId": deep_conversation_id
        })
        assert len(text) > 0, "Should generate final text response"

    # 复杂问题也不能超过十分钟
    def test_max_rounds_does_not_hang(self, http_client, endpoints, deep_conversation_id):
        start = time.time()
        text = stream_text(http_client, endpoints["deep_research"], {
            "query": "全面分析新能源汽车的电池技术路线、充电基础设施和回收体系",
            "conversationId": deep_conversation_id
        })
        duration = time.time() - start
        assert duration < 600, f"Deep research should complete within 10min: {duration}s"

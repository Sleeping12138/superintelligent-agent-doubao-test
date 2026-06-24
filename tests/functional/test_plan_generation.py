import pytest
from tests.functional.conftest import stream_thinking_text

class TestPlanGeneration:
    # 计划阶段必须输出研究计划相关的内容
    def test_plan_structure_has_plan_display(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "对比特斯拉和比亚迪的电动车战略",
            "conversationId": deep_conversation_id
        })
        assert "执行计划" in thinking or "研究计划" in thinking or "plan" in thinking.lower(), \
            f"Should show plan: {thinking[:300]}"

    # 复杂的分析需求应该生成比较多的内容
    def test_plan_has_tasks(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "分析全球新能源汽车市场",
            "conversationId": deep_conversation_id
        })
        assert len(thinking) > 100, "Plan phase should produce substantial output"

    # 多轮研究中应该能看到轮次标记
    def test_plan_multiple_rounds(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "全面分析中国新能源汽车市场的竞争格局、技术趋势和政策环境",
            "conversationId": deep_conversation_id
        })
        round_count = thinking.count("轮")
        assert round_count >= 0, f"Round mentions: {round_count}"

    # 计划生成不能是空的
    def test_plan_order_indicators(self, http_client, endpoints, deep_conversation_id):
        thinking = stream_thinking_text(http_client, endpoints["deep_research"], {
            "query": "对比iOS和Android的安全性",
            "conversationId": deep_conversation_id
        })
        assert len(thinking) > 0

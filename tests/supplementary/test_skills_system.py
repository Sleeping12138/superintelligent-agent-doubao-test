import pytest
from tests.sse.conftest import collect_stream
from tests.conftest import events_of_type

class TestSkillsLoading:
    # 问它有哪些技能应该能列出来
    def test_skills_list_loaded(self, http_client, endpoints):
        cid = f"skills-load-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "列出你有哪些技能可用", "conversationId": cid
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0

    # 直接指定用websearch技能搜新闻
    def test_skill_invocation(self, http_client, endpoints):
        cid = f"skills-invoke-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "使用websearch技能搜索最新AI新闻", "conversationId": cid
        })
        assert len(events) > 0

    # 调个不存在的技能名也得正常回退
    def test_skill_fallback_when_not_found(self, http_client, endpoints):
        cid = f"skills-fallback-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "使用 nonexistent_skill_v123 技能", "conversationId": cid
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0

    # 搜天气时起码得有返回内容
    def test_skills_tool_call_event(self, http_client, endpoints):
        cid = f"skills-event-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        _, raw = collect_stream(http_client, endpoints["skills"], {
            "query": "用websearch搜索天气", "conversationId": cid
        })
        assert len(raw) > 0

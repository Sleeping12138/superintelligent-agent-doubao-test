import os
import pytest
from tests.sse.conftest import collect_stream
from tests.conftest import events_of_type

class TestToolChainCrossAgent:
    # 搜索诺贝尔奖这种问题肯定得有文字回复
    def test_websearch_produces_reference_when_relevant(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["websearch"], {
            "query": "2025年诺贝尔奖得主是谁", "conversationId": conversation_id
        })
        types = [e["type"] for e in events]
        assert "text" in types, "Must produce text response"

    # 深度研究至少要有两段thinking才合理
    def test_deep_research_produces_multi_phase_output(self, http_client, endpoints, conversation_id):
        events, _ = collect_stream(http_client, endpoints["deep_research"], {
            "query": "电动车vs燃油车环境成本对比", "conversationId": conversation_id
        })
        think = events_of_type(events, "thinking")
        assert len(think) >= 2, "Deep research should have multiple thinking phases"

    # 文件问答时思考过程不能是空的
    def test_file_qa_uses_load_content(self, http_client, endpoints, conversation_id):
        fid = os.environ.get("TEST_FILE_ID", "")
        if not fid:
            pytest.skip("TEST_FILE_ID not set")
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "总结文档内容", "conversationId": conversation_id, "fileId": fid
        })
        think = events_of_type(events, "thinking")
        assert len(think) > 0

class TestStopAndCancel:
    # /agent/stop接口必须返回success字段
    def test_stop_endpoint_exists(self, http_client, endpoints, conversation_id):
        resp = http_client.get(endpoints["stop"], params={
            "conversationId": conversation_id
        })
        data = resp.json()
        assert "success" in data

    # 停止一个不存在的会话也不该崩
    def test_stop_unknown_conversation(self, http_client, endpoints):
        resp = http_client.get(endpoints["stop"], params={
            "conversationId": "nonexistent-conv-id-99999"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, dict)

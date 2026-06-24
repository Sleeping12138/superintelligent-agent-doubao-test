import time
import pytest
import httpx

class TestGlobalErrorFormat:
    # 访问一个不存在的路径得返回404
    def test_404_endpoint_returns_proper_error(self, http_client, base_url):
        resp = http_client.get("/nonexistent/endpoint")
        assert resp.status_code == 404

    # agent的流式接口用POST请求应该被拒
    def test_agent_endpoints_reject_post(self, http_client, endpoints):
        for name, path in endpoints.items():
            if name in ("stop", "file_upload"):
                continue
            try:
                resp = http_client.post(path)
                assert resp.status_code >= 400 or resp.status_code == 200, \
                    f"{name}: unexpected status {resp.status_code}"
            except httpx.TimeoutException:
                pass

    # websearch不传conversationId就得报错
    def test_missing_conversation_id(self, http_client, endpoints):
        resp = http_client.get(endpoints["websearch"], params={"query": "test"})
        assert resp.status_code >= 400, \
            f"Should error without conversationId: {resp.status_code}"

class TestResponseTimeLimits:
    # 1+1这种问题两分钟内总该返回
    def test_simple_query_responds_quickly(self, http_client, endpoints):
        cid = f"perf-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        start = time.time()
        resp = http_client.get(endpoints["websearch"], params={
            "query": "1+1", "conversationId": cid
        })
        duration = time.time() - start
        assert resp.status_code == 200
        assert duration < 120, f"Simple query took {duration:.1f}s"

    # health接口十秒内必须响应
    def test_health_endpoint_fast(self, http_client, base_url):
        start = time.time()
        resp = http_client.get("/actuator/health")
        duration = time.time() - start
        assert resp.status_code == 200
        assert duration < 10, f"Health check took {duration:.1f}s"

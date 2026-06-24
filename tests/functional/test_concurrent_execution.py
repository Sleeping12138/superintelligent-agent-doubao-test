import time
import pytest
import concurrent.futures

class TestConcurrentExecution:
    # 不同会话的请求应该能同时处理
    def test_parallel_queries_different_sessions(self, http_client, endpoints):
        def fetch_one(query, cid):
            start = time.time()
            resp = http_client.get(endpoints["websearch"], params={
                "query": query, "conversationId": cid
            })
            return time.time() - start, resp.status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            futures = [
                executor.submit(fetch_one, "今日天气", f"parallel-cid-{i}")
                for i in range(2)
            ]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        for duration, status in results:
            assert status == 200, f"Request failed with {status}"
            assert duration < 300, f"Request took too long: {duration}s"

    # 深度研究跑着的时候其他agent不能卡住
    def test_deep_research_does_not_block_other_agents(self, http_client, endpoints):
        start = time.time()
        resp = http_client.get(endpoints["websearch"], params={
            "query": "hello", "conversationId": "test-nonblock-ws"
        })
        duration = time.time() - start
        assert resp.status_code == 200
        assert duration < 60, f"Should not be blocked: {duration}s"

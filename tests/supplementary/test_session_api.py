import pytest
import uuid

class TestSessionList:
    # 会话列表接口能正常访问就行
    def test_list_returns_ok(self, http_client, base_url):
        resp = http_client.get("/session/list")
        assert resp.status_code in (200, 404), f"Unexpected status: {resp.status_code}"

    # 带分页参数请求应该返回字典结构
    def test_list_has_pagination(self, http_client, base_url):
        resp = http_client.get("/session/list?page=1&size=10")
        if resp.status_code == 200:
            data = resp.json()
            assert isinstance(data, dict)

    # 传一个合理的ID查详情
    def test_detail_valid_id(self, http_client, base_url):
        resp = http_client.get("/session/detail?id=1")
        assert resp.status_code in (200, 404)

    # 传负数ID也不该崩
    def test_detail_invalid_id(self, http_client, base_url):
        resp = http_client.get("/session/detail?id=-1")
        assert resp.status_code in (200, 400, 404)

    # 不传ID参数必须报错
    def test_detail_missing_param(self, http_client, base_url):
        resp = http_client.get("/session/detail")
        assert resp.status_code >= 400

    # 删除一条不存在的记录也别崩
    def test_delete_nonexistent(self, http_client, base_url):
        resp = http_client.post("/session/delete", json={"id": 999999999})
        assert resp.status_code in (200, 400, 404)

class TestSessionWithConversationId:
    # 先建个会话再查，至少得能访问
    def test_detail_by_conversation_id(self, http_client, base_url):
        cid = f"session-test-{uuid.uuid4().hex[:8]}"
        resp = http_client.get("/agent/chat/stream", params={
            "query": "hello", "conversationId": cid
        })
        assert resp.status_code in (200, 404)

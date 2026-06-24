import pytest
from tests.sse.conftest import collect_stream
from tests.conftest import events_of_type

class TestBashTool:
    # 执行echo hello world这种最简单的命令
    def test_echo_command(self, http_client, endpoints):
        cid = f"bash-echo-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "用bash执行 echo hello world", "conversationId": cid
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0

    # 用bash ls看看能不能列出目录
    def test_list_directory(self, http_client, endpoints):
        cid = f"bash-ls-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "用bash执行 ls -la", "conversationId": cid
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0

class TestGrepTool:
    # 搜索py文件看看grep工具管不管用
    def test_grep_search(self, http_client, endpoints):
        cid = f"grep-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "搜索当前目录下所有.py文件", "conversationId": cid
        })
        assert len(events) > 0

class TestFileSystemTool:
    # 读一下pom.xml文件试试
    def test_read_file(self, http_client, endpoints):
        cid = f"fs-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "读取pom.xml文件内容", "conversationId": cid
        })
        assert len(events) > 0

class TestToolNotAvailable:
    # 调用一个不存在的工具也得正常回复
    def test_nonexistent_tool_name(self, http_client, endpoints):
        cid = f"notool-{pytest.importorskip('uuid').uuid4().hex[:8]}"
        events, _ = collect_stream(http_client, endpoints["skills"], {
            "query": "use nonexistent_tool_xyz", "conversationId": cid
        })
        assert len(events) > 0, "Should still respond gracefully"

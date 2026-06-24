import os
import pytest
from tests.rag.conftest import available_documents
from tests.sse.conftest import collect_stream
from tests.conftest import events_of_type

class TestVectorStore:
    # fixtures目录里至少得有几个测试文档
    def test_documents_available(self, available_documents):
        assert len(available_documents) > 0, "No test documents found in fixtures/documents/"

    # 最少要有一个PDF文件
    def test_pdf_available(self, available_documents):
        pdfs = [d for d in available_documents if d.endswith(".pdf")]
        assert len(pdfs) >= 1, "Need at least one PDF in fixtures/documents/"

    # 最少要有一个DOCX文件
    def test_docx_available(self, available_documents):
        docxs = [d for d in available_documents if d.endswith(".docx")]
        assert len(docxs) >= 1, "Need at least one DOCX in fixtures/documents/"

    # 最少要有一个TXT文件
    def test_txt_available(self, available_documents):
        txts = [d for d in available_documents if d.endswith(".txt")]
        assert len(txts) >= 1, "Need at least one TXT in fixtures/documents/"

    # 最少要有一个图片文件
    def test_png_available(self, available_documents):
        pngs = [d for d in available_documents if d.endswith((".png", ".jpg", ".jpeg", ".gif"))]
        assert len(pngs) >= 1, "Need at least one image in fixtures/documents/"

class TestFileQaIntegration:
    # 拿一个真实的文件ID去问答应该有返回
    def test_file_qa_returns_content(self, http_client, endpoints):
        fid = os.environ.get("TEST_FILE_ID", "")
        if not fid:
            pytest.skip("TEST_FILE_ID not set")
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "文档主要内容是什么",
            "conversationId": "rag-vector-test",
            "fileId": fid
        })
        texts = events_of_type(events, "text")
        combined = "".join(t.get("content", "") for t in texts)
        assert len(combined) > 0, "File QA should return text content"

    # 忘了传fileId应该直接报错
    def test_file_qa_rejects_missing_file(self, http_client, endpoints):
        resp = http_client.get(endpoints["file_qa"], params={
            "query": "test", "conversationId": "rag-no-file"
        })
        assert resp.status_code >= 400, "Missing fileId should error"

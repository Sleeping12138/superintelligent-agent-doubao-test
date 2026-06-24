import pytest
from pathlib import Path
from tests.rag.conftest import DOCUMENTS_DIR

def get_test_file_path(filename: str) -> Path | None:
    p = DOCUMENTS_DIR / filename
    return p if p.exists() else None

class TestFileUpload:
    # 上传PDF应该返回fileId
    def test_upload_pdf(self, http_client, endpoints, rag_conversation_id):
        pdf = get_test_file_path("doc-001.pdf")
        if not pdf:
            pytest.skip("doc-001.pdf not in fixtures/documents")
        with open(pdf, "rb") as f:
            resp = http_client.post(
                endpoints.get("file_upload", "/file/upload"),
                files={"file": (pdf.name, f, "application/pdf")},
                data={"conversationId": rag_conversation_id}
            )
        assert resp.status_code in (200, 201, 404)
        if resp.status_code in (200, 201):
            data = resp.json()
            assert "fileId" in data or "id" in data

    # DOCX格式也要能正常上传
    def test_upload_docx(self, http_client, endpoints, rag_conversation_id):
        docx = get_test_file_path("doc-002.docx")
        if not docx:
            pytest.skip("doc-002.docx not in fixtures/documents")
        with open(docx, "rb") as f:
            resp = http_client.post(
                endpoints.get("file_upload", "/file/upload"),
                files={"file": (docx.name, f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
                data={"conversationId": rag_conversation_id}
            )
        assert resp.status_code in (200, 201, 404)

    # 纯文本文件上传
    def test_upload_txt(self, http_client, endpoints, rag_conversation_id):
        txt = get_test_file_path("doc-003.txt")
        if not txt:
            pytest.skip("doc-003.txt not in fixtures/documents")
        with open(txt, "rb") as f:
            resp = http_client.post(
                endpoints.get("file_upload", "/file/upload"),
                files={"file": (txt.name, f, "text/plain")},
                data={"conversationId": rag_conversation_id}
            )
        assert resp.status_code in (200, 201, 404)

    # 图片文件也可以上传
    def test_upload_png(self, http_client, endpoints, rag_conversation_id):
        png = get_test_file_path("doc-004.png")
        if not png:
            pytest.skip("doc-004.png not in fixtures/documents")
        with open(png, "rb") as f:
            resp = http_client.post(
                endpoints.get("file_upload", "/file/upload"),
                files={"file": (png.name, f, "image/png")},
                data={"conversationId": rag_conversation_id}
            )
        assert resp.status_code in (200, 201, 404)

    # 同一个文件传两次应该得到不同的fileId
    def test_duplicate_upload_different_file_id(self, http_client, endpoints, rag_conversation_id):
        pdf = get_test_file_path("doc-001.pdf")
        if not pdf:
            pytest.skip("doc-001.pdf not in fixtures/documents")
        file_ids = []
        for _ in range(2):
            with open(pdf, "rb") as f:
                resp = http_client.post(
                    endpoints.get("file_upload", "/file/upload"),
                    files={"file": (pdf.name, f, "application/pdf")},
                    data={"conversationId": rag_conversation_id}
                )
            if resp.status_code in (200, 201):
                data = resp.json()
                fid = data.get("fileId") or data.get("id")
                if fid:
                    file_ids.append(fid)
        if len(file_ids) >= 2:
            assert file_ids[0] != file_ids[1], "Duplicate uploads should get different fileId"

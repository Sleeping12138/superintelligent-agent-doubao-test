import json
import os
import pytest
from tests.rag.conftest import ground_truth
from tests.sse.conftest import collect_stream
from tests.conftest import events_of_type

class TestSemanticRecall:
    # 标注数据文件格式要正确
    def test_ground_truth_loaded(self, ground_truth):
        assert isinstance(ground_truth, dict), "ground_truth must be a dict"
        for doc_id, info in ground_truth.items():
            assert "qa_pairs" in info, f"{doc_id} missing qa_pairs"
            for pair in info["qa_pairs"]:
                assert "question" in pair, f"{doc_id} pair missing question"
                assert "expected_keywords" in pair, f"{doc_id} pair missing expected_keywords"

    # 根据标注数据跑一轮召回率并计算命中率
    def test_keyword_match_in_response(self, http_client, endpoints, ground_truth):
        fid_map_str = os.environ.get("GROUND_TRUTH_FILE_ID_MAP", "{}")
        fid_map = json.loads(fid_map_str)
        if not ground_truth or not fid_map:
            pytest.skip("ground_truth.json or FILE_ID_MAP not configured")

        results = []
        for doc_id, info in ground_truth.items():
            file_id = fid_map.get(doc_id)
            if not file_id:
                continue
            for pair in info["qa_pairs"]:
                events, _ = collect_stream(http_client, endpoints["file_qa"], {
                    "query": pair["question"],
                    "conversationId": f"recall-{doc_id}",
                    "fileId": file_id
                })
                texts = events_of_type(events, "text")
                answer = "".join(t.get("content", "") for t in texts)
                hits = sum(1 for kw in pair["expected_keywords"] if kw in answer)
                rate = hits / len(pair["expected_keywords"]) if pair["expected_keywords"] else 0
                results.append({
                    "doc_id": doc_id,
                    "question": pair["question"],
                    "hit_rate": rate,
                    "hits": hits,
                    "total": len(pair["expected_keywords"])
                })

        if results:
            avg_hit_rate = sum(r["hit_rate"] for r in results) / len(results)
            print(f"\n=== Recall Test Results ===")
            for r in results:
                print(f"  [{r['doc_id']}] \"{r['question'][:50]}...\" -> hit_rate={r['hit_rate']:.2f} ({r['hits']}/{r['total']})")
            print(f"  Average hit rate: {avg_hit_rate:.2f}")
            assert avg_hit_rate >= 0.3, f"Average keyword hit rate {avg_hit_rate:.2f} below 0.3 threshold"

class TestHallucinationCheck:
    # 随便编个问题，没有匹配文档时不应该瞎编答案
    def test_no_answer_when_no_document_match(self, http_client, endpoints):
        events, _ = collect_stream(http_client, endpoints["file_qa"], {
            "query": "量子计算超导电路2025年突破性进展细节",
            "conversationId": "hallucination-test",
            "fileId": "nonexistent-file-id-for-hallucination-test"
        })
        texts = events_of_type(events, "text")
        answer = "".join(t.get("content", "") for t in texts)
        hallucination_markers = ["根据文件内容显示", "文档中记载", "如下所示"]
        for marker in hallucination_markers:
            if marker in answer and "无法找到" not in answer and "没有找到" not in answer:
                pytest.fail(f"Potential hallucination detected with marker '{marker}' in: {answer[:200]}")

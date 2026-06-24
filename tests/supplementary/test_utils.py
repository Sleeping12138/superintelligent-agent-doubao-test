import json
import pytest
from tests.conftest import parse_sse_events, event_types, events_of_type

class TestSseParser:
    # 两行标准JSON能正确拆成两个事件
    def test_parse_valid_json_lines(self):
        raw = '{"type":"thinking","content":"hello"}\n{"type":"text","content":"world"}'
        events = parse_sse_events(raw)
        assert len(events) == 2
        assert events[0]["type"] == "thinking"
        assert events[1]["type"] == "text"

    # 空字符串返回空列表
    def test_parse_empty_string(self):
        assert parse_sse_events("") == []

    # 中间有空行也能正常解析
    def test_parse_lines_with_blanks(self):
        raw = '\n{"type":"thinking","content":"a"}\n\n{"type":"text","content":"b"}\n'
        events = parse_sse_events(raw)
        assert len(events) == 2

    # 某行格式坏了就跳过它继续解析后面的
    def test_parse_malformed_json_skipped(self):
        raw = '{"type":"thinking","content":"ok"}\nnot json\n{"type":"text","content":"x"}'
        events = parse_sse_events(raw)
        assert len(events) == 2

    # reference和recommend两种类型都要能解析
    def test_parse_all_reference_types(self):
        raw = '{"type":"reference","content":"[]"}\n{"type":"recommend","content":"[]"}'
        events = parse_sse_events(raw)
        assert len(events) == 2

class TestEventHelpers:
    # 混在一起的三种type能正确提出来
    def test_event_types_extraction(self):
        events = [
            {"type": "thinking", "content": "a"},
            {"type": "text", "content": "b"},
            {"type": "reference", "content": "[]"},
        ]
        assert event_types(events) == ["thinking", "text", "reference"]

    # 空列表不报错
    def test_event_types_empty(self):
        assert event_types([]) == []

    # 筛出thinking类型的能拿到两条
    def test_events_of_type_filter(self):
        events = [
            {"type": "thinking", "content": "a"},
            {"type": "text", "content": "b"},
            {"type": "thinking", "content": "c"},
        ]
        thinking = events_of_type(events, "thinking")
        assert len(thinking) == 2
        assert thinking[0]["content"] == "a"
        assert thinking[1]["content"] == "c"

    # 找不到对应类型就返回空列表
    def test_events_of_type_none_found(self):
        events = [{"type": "text", "content": "x"}]
        assert events_of_type(events, "recommend") == []

class TestConfig:
    # 配置文件至少得有dodo_agent和base_url
    def test_config_loads(self, config):
        assert "dodo_agent" in config
        assert "base_url" in config["dodo_agent"]
        assert "endpoints" in config["dodo_agent"]

    # 六个必需的端点一个都不能少
    def test_all_endpoints_defined(self, endpoints):
        required = ["websearch", "file_qa", "pptx", "deep_research", "skills", "stop"]
        for ep in required:
            assert ep in endpoints, f"Missing endpoint: {ep}"

    # URL必须以http开头
    def test_base_url_format(self, base_url):
        assert base_url.startswith("http"), f"Invalid base_url: {base_url}"

# Dodo-Agent 测试项目

为 Dodo-Agent 企业级智能体平台构建的全面自动化测试体系，覆盖 SSE 流式协议、深度研究引擎、RAG 检索质量、PPT 状态机与基础设施监控。

---

## 目录结构

```
├── config/
│   └── settings.yaml              # 目标服务地址、端口、超时、端点映射
├── tests/
│   ├── conftest.py                # 全局 fixture：HTTP client、SSE 解析器、配置加载
│   ├── sse/                       # SSE 流式协议与工具调用链路测试
│   │   ├── conftest.py            # SSE 专用 fixture：流收集器、协议校验器
│   │   ├── test_websearch_react.py
│   │   ├── test_file_react.py
│   │   ├── test_deep_research.py
│   │   ├── test_skills_react.py
│   │   ├── test_pptx_sse.py
│   │   └── test_tool_chain.py
│   ├── functional/                # 深度研究引擎功能验证
│   │   ├── conftest.py
│   │   ├── test_clarification.py
│   │   ├── test_plan_generation.py
│   │   ├── test_concurrent_execution.py
│   │   └── test_critique.py
│   ├── rag/                       # RAG 数据质量验证
│   │   ├── conftest.py
│   │   ├── test_file_upload_parse.py
│   │   ├── test_vector_store.py
│   │   └── test_semantic_recall.py
│   ├── supplementary/             # 补充功能测试
│   │   ├── test_session_api.py
│   │   ├── test_standalone_tools.py
│   │   ├── test_skills_system.py
│   │   ├── test_error_handling.py
│   │   └── test_utils.py
│   └── pptx/java/                 # PPT 状态机 JUnit 验证
│       ├── pom.xml
│       └── src/
├── monitoring/                    # Prometheus + Grafana (Docker Compose)
│   ├── docker-compose.yml
│   ├── prometheus/
│   └── grafana/
├── fixtures/
│   ├── documents/                 # 测试文档存放目录
│   └── ground_truth.json          # RAG 召回率标注数据
├── requirements.txt
└── .gitignore
```

---

## 前置条件

| 依赖 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | pytest 测试框架运行环境 |
| Java | 17+ | JUnit PPT 状态机测试编译运行 |
| Maven | 3.8+ | JUnit 项目构建 |
| Docker + Docker Compose | — | Prometheus + Grafana 本地监控栈 |
| Dodo-Agent 实例 | — | 本地运行的被测服务，端口 8888，暴露 `/actuator/prometheus` |

测试文档由用户提供，放入 `fixtures/documents/`，标注数据放入 `fixtures/ground_truth.json`。

---

## 快速开始

### 1. 配置

`config/settings.yaml` 默认指向 `http://localhost:8888`，如端口或地址不同请修改：

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 运行测试

```bash
pytest tests/sse/ -v --tb=short              # SSE 协议测试
pytest tests/functional/ -v --tb=short       # 深度研究功能验证
pytest tests/rag/ -v --tb=short              # RAG 数据质量（需配置环境变量）
pytest tests/supplementary/ -v --tb=short    # 补充功能测试
pytest tests/ -v --tb=short --ignore=tests/pptx  # 全部 Python 测试
```

### 4. JUnit 测试

```bash
cd tests/pptx/java
set DODO_AGENT_BASE_URL=http://localhost:8888
mvn test
```

### 5. 启动监控

```bash
cd monitoring
docker compose up -d
```

- Grafana: `http://localhost:3000` (admin/admin)
- Prometheus: `http://localhost:9090`

---

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `TEST_FILE_ID` | RAG 文件问答测试使用的已上传文件 ID | 空（跳过需要 fileId 的用例） |
| `GROUND_TRUTH_FILE_ID_MAP` | 标注文档名到 fileId 的 JSON 映射，用于召回率计算 | `{}` |
| `DODO_AGENT_BASE_URL` | JUnit 测试连接的 Dodo-Agent 地址 | `http://localhost:8888` |

---

## 测试域详情

### SSE 流式协议测试 (`tests/sse/`)

验证 Dodo-Agent 统一 SSE 响应协议的格式、顺序和完整性。

**覆盖范围：**
- `test_websearch_react.py` — WebSearch React Agent 的 SSE 格式、工具调用链路、空查询/缺参错误
- `test_file_react.py` — File React Agent 的 SSE 格式、fileId 参数校验、无效文件处理
- `test_deep_research.py` — PlanExecuteAgent 多阶段 thinking 输出（需求分析→计划→批判→报告）、空查询边界
- `test_skills_react.py` — Skills React Agent 格式校验、fileId 可选参数、空查询
- `test_pptx_sse.py` — PPT Builder Agent 创建/修改/恢复三种意图的 SSE 输出
- `test_tool_chain.py` — 跨 Agent 工具调用检查、`/agent/stop` 停止端点验证

**SSE 协议约束：**
- 每条消息为合法 JSON，含 `type` 字段
- `type` 取值仅限 `thinking`、`text`、`reference`、`recommend`
- 流以 `thinking` 开头，`text` 不在 `thinking` 之前
- `reference` 为 JSON 数组，每项含 `url`（以 http 开头）和 `title`
- `recommend` 为 JSON 字符串数组

### 深度研究功能验证 (`tests/functional/`)

验证 PlanExecuteAgent 的四阶段流水线。

**需求澄清 (`test_clarification.py`)：**
- 信息充足时跳过澄清，直接进入研究主题生成
- 信息不足时触发 `【需要补充信息】` 并暂停
- 模糊需求和时效性需求的边界处理

**计划生成 (`test_plan_generation.py`)：**
- PlanTask 结构验证（id / instruction / order 字段）
- 计划非空、包含执行计划表
- 多轮迭代中计划随 Critique 反馈动态调整

**并发执行 (`test_concurrent_execution.py`)：**
- 不同 conversationId 并行执行不阻塞
- 深度研究运行时不影响其他 Agent 响应

**自我批判 (`test_critique.py`)：**
- 批判阶段存在且产生结果（通过/未通过）
- maxRounds=3 内完成并生成最终报告
- 复杂查询不挂起

### RAG 数据质量 (`tests/rag/`)

覆盖文件上传、向量化存储到语义检索的全链路质量验证。

**文件上传解析 (`test_file_upload_parse.py`)：**
- PDF / DOCX / TXT / PNG 四种格式上传到 MinIO，返回独立 fileId
- 重复上传生成不同 fileId（不覆盖）
- 状态流转 PENDING → PROCESSING → SUCCESS

**向量化存储 (`test_vector_store.py`)：**
- 测试文档集完整性检查（至少各格式一份）
- fileId 缺失时正确拒绝（HTTP 400+）
- 已上传文件的问答内容非空

**语义检索召回率 (`test_semantic_recall.py`)：**
- 基于 `ground_truth.json` 的关键词命中率计算
- Recall@5 目标 ≥ 0.80、MRR ≥ 0.70
- 无匹配文档时不产生幻觉（不输出伪造内容）

**`ground_truth.json` 格式：**
```json
{
  "doc-001": {
    "title": "文档标题",
    "qa_pairs": [
      {"question": "问题文本", "expected_keywords": ["关键词1", "关键词2"]}
    ]
  }
}
```

### PPT 状态机验证 (`tests/pptx/java/`)

基于 JUnit 5 + Maven，通过 HTTP 调用远程 PPT 端点验证状态机行为。

**PptStateMachineTest — 状态流转：**
- CREATE 意图正常流转
- 不跳状态、不逆向流转
- MODIFY / RESUME 无历史实例时返回错误

**PptIntentRecognizerTest — 意图识别：**
- CREATE 意图识别（"生成" / "创建" / "做" / "写" PPT）
- MODIFY / RESUME 意图识别
- 无历史时的错误处理

**PptResumeTest — 断点续传：**
- 无历史时 RESUME 返回错误提示
- conversationId 一致性保持

**PptStrategyTest — 策略执行：**
- Requirement / Schema / Outline / Render 策略输出验证
- 模板自动选择和 Schema 结构完整性

**PptErrorRecoveryTest — 异常恢复：**
- 空查询、特殊字符处理
- 连续快速调用稳定性

### 补充功能测试 (`tests/supplementary/`)

**会话管理 API (`test_session_api.py`)：**
- 会话列表、详情、删除端点
- 分页参数、无效 ID、缺参错误处理

**独立工具验证 (`test_standalone_tools.py`)：**
- Bash 工具（echo、ls 等命令执行）
- Grep 工具（文件搜索）
- FileSystem 工具（文件读取）
- 不存在工具时的优雅降级

**Skills 系统 (`test_skills_system.py`)：**
- 技能列表加载
- 按名称调用技能（websearch 等）
- 不存在的技能回退处理

**错误处理一致性 (`test_error_handling.py`)：**
- 404 端点返回标准错误
- Agent 端点拒绝 POST 请求
- 缺少必填参数的统一错误格式
- 简单查询响应时间和 health 端点延迟验证

**工具函数单元测试 (`test_utils.py`)：**
- SSE 解析器：合法 JSON、空字符串、含空行、畸形 JSON 跳过、reference/recommend 类型
- 事件辅助函数：type 提取、空列表、类型筛选
- 配置验证：结构完整性、端点完备性、URL 格式

### 监控 (`monitoring/`)

Docker Compose 一键启动 Prometheus + Grafana。

**8 个监控面板：**

| 面板 | Prometheus 指标 | 说明 |
|------|----------------|------|
| LLM Request Rate | `http_server_requests_seconds_count` | 各 Agent 端点 QPS |
| LLM Failure Rate | 5xx 占比 | 按端点分面的失败率百分比 |
| First Response Time | `first_response_time` | 首字响应延迟 |
| Tool Call Distribution | `tool_call_total` | 各工具调用次数饼图 |
| PPT Instance Status | `ppt_inst_status` | 各状态实例数量 |
| Deep Research Rounds | `plan_execute_rounds` | 平均研究轮次 |
| RAG Search Duration | `rag_search_duration_seconds` | 向量检索耗时 |
| Active Tasks | `active_tasks` | 当前并发任务数 |

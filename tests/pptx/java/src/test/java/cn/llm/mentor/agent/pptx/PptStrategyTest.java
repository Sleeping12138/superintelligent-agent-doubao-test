package cn.llm.mentor.agent.pptx;

import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;
import java.io.IOException;
import java.util.UUID;

class PptStrategyTest {
    // 需求分析阶段不能空
    @Test
    void testRequirementStrategyProducesOutput() throws IOException {
        String cid = "strat-req-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("做一个关于机器学习的PPT", cid);
        assertThat(raw).doesNotContain("HTTP_ERROR");
        assertThat(raw.length()).isGreaterThan(0);
    }

    // schema阶段thinking不能空
    @Test
    void testSchemaStrategySelectsTemplate() throws IOException {
        String cid = "strat-schema-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("做一个AI科技风PPT", cid);
        String thinking = PptxTestConfig.collectThinking(raw);
        assertThat(thinking).isNotEmpty();
    }

    // 大纲生成阶段thinking要有内容
    @Test
    void testOutlineStrategyGeneratesOutline() throws IOException {
        String cid = "strat-outline-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("做一个人工智能概述的演示文稿", cid);
        String thinking = PptxTestConfig.collectThinking(raw);
        assertThat(thinking).isNotEmpty();
    }

    // 渲染阶段不能报HTTP错误
    @Test
    void testRenderStrategyCompletes() throws IOException {
        String cid = "strat-render-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("做一个简短的自我介绍PPT", cid);
        assertThat(raw).doesNotContain("HTTP_ERROR");
    }
}

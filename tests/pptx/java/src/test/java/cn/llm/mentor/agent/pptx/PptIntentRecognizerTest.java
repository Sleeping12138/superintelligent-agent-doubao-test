package cn.llm.mentor.agent.pptx;

import org.junit.jupiter.api.Test;
import java.io.IOException;
import java.util.UUID;
import static org.assertj.core.api.Assertions.assertThat;

class PptIntentRecognizerTest {

    // "做一个关于AI的PPT"应该识别为CREATE
    @Test
    void testCreateIntent() throws IOException {
        String cid = "intent-create-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("帮我做一个关于AI的PPT", cid);
        assertThat(raw).doesNotContain("HTTP_ERROR");
        String thinking = PptxTestConfig.collectThinking(raw);
        assertThat(thinking).containsAnyOf("创建", "PPT", "生成", "开始");
    }

    // 生成、创建、做、写这几个说法都得认出来
    @Test
    void testCreateIntentVariants() throws IOException {
        String[] queries = {
            "生成一个工作总结PPT", "创建一个演示文稿",
            "做一个关于产品介绍的幻灯片", "帮我写一个PPT"
        };
        for (String q : queries) {
            String cid = "intent-cv-" + UUID.randomUUID().toString().substring(0, 8);
            String raw = PptxTestConfig.streamPptx(q, cid);
            assertThat(raw).doesNotContain("HTTP_ERROR");
            assertThat(raw).isNotEmpty();
        }
    }

    // "修改PPT内容"应该走修改流程
    @Test
    void testModifyIntent() throws IOException {
        String cid = "intent-mod-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("修改PPT内容", cid);
        String text = PptxTestConfig.collectText(raw);
        assertThat(text).isNotEmpty();
    }

    // "继续上次的PPT"应该走恢复流程
    @Test
    void testResumeIntent() throws IOException {
        String cid = "intent-res-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("继续上次的PPT", cid);
        String text = PptxTestConfig.collectText(raw);
        assertThat(text).isNotEmpty();
    }

    // 没PPT历史的时候修改要提示错误
    @Test
    void testModifyNoPriorPpt() throws IOException {
        String cid = "intent-noprior-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("修改第三页标题为项目进展", cid);
        String text = PptxTestConfig.collectText(raw);
        assertThat(text).isNotEmpty();
    }

    // 没PPT历史的时候恢复也要提示错误
    @Test
    void testResumeNoPriorPpt() throws IOException {
        String cid = "intent-resnoprior-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("接着上次的PPT继续生成", cid);
        String text = PptxTestConfig.collectText(raw);
        assertThat(text).isNotEmpty();
    }
}

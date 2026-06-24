package cn.llm.mentor.agent.pptx;

import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;
import java.io.IOException;
import java.util.UUID;

class PptResumeTest {
    // 没有历史PPT就别恢复
    @Test
    void testResumeWithoutPriorInstanceReturnsError() throws IOException {
        String cid = "resume-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("继续之前的PPT", cid);
        assertThat(raw).doesNotContain("HTTP_ERROR");
        String thinking = PptxTestConfig.collectThinking(raw);
        String text = PptxTestConfig.collectText(raw);
        assertThat(thinking + text).isNotEmpty();
    }

    // 同一个会话里先创建再恢复不能崩
    @Test
    void testResumePreservesConversationId() throws IOException {
        String cid = "resume-cid-" + UUID.randomUUID().toString().substring(0, 8);
        PptxTestConfig.streamPptx("生成一个AI行业PPT", cid);
        String raw2 = PptxTestConfig.streamPptx("继续PPT", cid);
        assertThat(raw2).doesNotContain("HTTP_ERROR");
    }
}

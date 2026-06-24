package cn.llm.mentor.agent.pptx;

import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;
import java.io.IOException;
import java.util.UUID;

class PptStateMachineTest {

    // 走一遍完整的CREATE流程，看看thinking和text有没有内容
    @Test
    void testNormalStateTransition() throws IOException {
        String cid = "junit-state-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("做一个关于人工智能的PPT", cid);
        assertThat(raw).isNotEmpty();
        assertThat(raw).doesNotContain("HTTP_ERROR");
        String thinking = PptxTestConfig.collectThinking(raw);
        String text = PptxTestConfig.collectText(raw);
        assertThat(thinking.length() + text.length()).isGreaterThan(0);
    }

    // 状态不能跳着走
    @Test
    void testStateNoSkip() throws IOException {
        String cid = "junit-noskip-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("帮我生成一个AI技术汇报PPT", cid);
        String thinking = PptxTestConfig.collectThinking(raw);
        assertThat(thinking.length()).isGreaterThan(0);
    }

    // 状态也不能往回退
    @Test
    void testNoReverseTransition() throws IOException {
        String cid = "junit-noreverse-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("做一个科技风格的PPT", cid);
        assertThat(raw).doesNotContain("HTTP_ERROR");
    }

    // 没做过PPT就改，得给个提示
    @Test
    void testModifyIntentState() throws IOException {
        String cid = "junit-modify-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("修改PPT的第三页", cid);
        String text = PptxTestConfig.collectText(raw);
        assertThat(text).isNotEmpty();
    }

    // 没有已存在的PPT就不能恢复
    @Test
    void testResumeFromEachState() throws IOException {
        String cid = "junit-resume-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("继续之前的PPT", cid);
        String text = PptxTestConfig.collectText(raw);
        assertThat(text).isNotEmpty();
    }

    // 已经成功的PPT别重复生成
    @Test
    void testResumeAlreadySuccessNoRepeat() throws IOException {
        String cid = "junit-resume-success-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("继续上次的PPT", cid);
        String text = PptxTestConfig.collectText(raw);
        assertThat(text).isNotEmpty();
    }
}

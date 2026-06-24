package cn.llm.mentor.agent.pptx;

import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;
import java.io.IOException;
import java.util.UUID;

class PptErrorRecoveryTest {
    // 空查询也能正常返回
    @Test
    void testEmptyQueryHandled() throws IOException {
        String cid = "err-invalid-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("", cid);
        assertThat(raw).isNotEmpty();
    }

    // 尖括号引号这些特殊字符别把服务搞崩
    @Test
    void testSpecialCharactersInQuery() throws IOException {
        String cid = "err-special-" + UUID.randomUUID().toString().substring(0, 8);
        String raw = PptxTestConfig.streamPptx("PPT <>&\"' 特殊字符测试", cid);
        assertThat(raw).doesNotContain("HTTP_ERROR");
        assertThat(raw).isNotEmpty();
    }

    // 短时间内连发三个请求应该都正常
    @Test
    void testRapidConsecutiveCalls() throws IOException {
        String cid = "err-rapid-" + UUID.randomUUID().toString().substring(0, 8);
        for (int i = 0; i < 3; i++) {
            String raw = PptxTestConfig.streamPptx("测试PPT " + i, cid + "-" + i);
            assertThat(raw).isNotEmpty();
        }
    }
}

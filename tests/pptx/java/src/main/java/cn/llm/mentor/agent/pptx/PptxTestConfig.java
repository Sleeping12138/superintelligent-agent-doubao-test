package cn.llm.mentor.agent.pptx;

import com.fasterxml.jackson.databind.ObjectMapper;
import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.Response;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;

public class PptxTestConfig {

    public static final String BASE_URL = System.getenv()
            .getOrDefault("DODO_AGENT_BASE_URL", "http://localhost:8888");

    public static final OkHttpClient HTTP_CLIENT = new OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .readTimeout(300, TimeUnit.SECONDS)
            .writeTimeout(30, TimeUnit.SECONDS)
            .build();

    public static final ObjectMapper MAPPER = new ObjectMapper();

    public static String pptxEndpoint() {
        return BASE_URL + "/agent/pptx/stream";
    }

    public static String stopEndpoint() {
        return BASE_URL + "/agent/stop";
    }

    public static String streamPptx(String query, String conversationId) throws IOException {
        String url = pptxEndpoint() + "?query=" + java.net.URLEncoder.encode(query, "UTF-8")
                + "&conversationId=" + java.net.URLEncoder.encode(conversationId, "UTF-8");
        Request request = new Request.Builder().url(url).get().build();
        try (Response response = HTTP_CLIENT.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                return "HTTP_ERROR:" + response.code();
            }
            return response.body() != null ? response.body().string() : "";
        }
    }

    public static List<String> parseSseLines(String raw) {
        List<String> events = new ArrayList<>();
        for (String line : raw.split("\n")) {
            line = line.trim();
            if (!line.isEmpty()) {
                events.add(line);
            }
        }
        return events;
    }

    public static String collectThinking(String raw) {
        StringBuilder sb = new StringBuilder();
        for (String line : parseSseLines(raw)) {
            if (line.contains("\"type\":\"thinking\"") || line.contains("\"type\": \"thinking\"")) {
                try {
                    var node = MAPPER.readTree(line);
                    String content = node.get("content").asText("");
                    sb.append(content);
                } catch (Exception ignored) {}
            }
        }
        return sb.toString();
    }

    public static String collectText(String raw) {
        StringBuilder sb = new StringBuilder();
        for (String line : parseSseLines(raw)) {
            if (line.contains("\"type\":\"text\"") || line.contains("\"type\": \"text\"")) {
                try {
                    var node = MAPPER.readTree(line);
                    String content = node.get("content").asText("");
                    sb.append(content);
                } catch (Exception ignored) {}
            }
        }
        return sb.toString();
    }
}

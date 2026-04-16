import type { PluginApi, AgentMessage } from "./types.js";

export async function triggerReprocess(
  api: PluginApi,
  _contextKey: string,
  userMessage: AgentMessage
): Promise<void> {
  const messageText = extractTextFromMessage(userMessage);

  if (!messageText.trim()) {
    return;
  }

  try {
    await api.runtime.subagent?.run({
      sessionKey: `skill-switch-reprocess-${Date.now()}`,
      message: messageText,
    });
  } catch {
  }
}

function extractTextFromMessage(message: AgentMessage): string {
  if (!("content" in message)) {
    return "";
  }

  const content = message.content;
  if (typeof content === "string") {
    return content;
  }
  if (Array.isArray(content)) {
    return content
      .filter((block): block is { type: "text"; text: string } => block.type === "text")
      .map((block) => block.text)
      .join("\n");
  }
  return "";
}

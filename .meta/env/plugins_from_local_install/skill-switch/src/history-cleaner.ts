import type { PluginApi, HistoryCleanResult } from "./types.js";

export async function cleanToolCallsFromHistory(
  _api: PluginApi,
  _contextKey: string
): Promise<HistoryCleanResult> {
  return {
    cleanedCount: 0,
    lastUserMessage: null,
  };
}

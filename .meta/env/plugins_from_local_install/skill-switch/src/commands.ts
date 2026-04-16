import type { PluginApi, PluginCommandContext, SkillInfo, CommandResponse } from "./types.js";
import { scanSkillsFromDirectories } from "./skill-discovery.js";
import { getSessionActiveSkill, setSessionActiveSkill, contextKeyFromSessionKey, updateCachedSkills } from "./session-state.js";
import { cleanToolCallsFromHistory } from "./history-cleaner.js";
import { triggerReprocess } from "./reprocess.js";
import { resolveWorkspaceDir } from "./workspace.js";

interface ParsedArgs {
  skillId: string | null;
  sessionKey: string | null;
}

function parseCommandArgs(rawArgs: string): ParsedArgs {
  const trimmed = rawArgs.trim();
  if (!trimmed) {
    return { skillId: null, sessionKey: null };
  }

  const tokens: string[] = [];
  let sessionKey: string | null = null;
  const parts = trimmed.split(/\s+/);

  for (let i = 0; i < parts.length; i++) {
    const part = parts[i];
    if (part === "--session" || part === "-s") {
      sessionKey = parts[++i] ?? null;
    } else {
      tokens.push(part);
    }
  }

  const skillId = tokens[0] ?? null;

  return { skillId, sessionKey };
}

const DEFAULT_SESSION_KEY = "agent:main:main";

function resolveContextKey(sessionKey: string | null): string {
  const effectiveSessionKey = sessionKey ?? DEFAULT_SESSION_KEY;
  const contextKey = contextKeyFromSessionKey(effectiveSessionKey);
  return contextKey ?? "main";
}

export function registerSkillSwitchCommand(api: PluginApi) {
  api.registerCommand({
    name: "skill-switch",
    description: "Switch active skill for the current session",
    acceptsArgs: true,
    async handler(ctx: PluginCommandContext): Promise<CommandResponse> {
      const rawArgs = ctx.args?.trim() ?? "";
      const { skillId, sessionKey } = parseCommandArgs(rawArgs);
      const contextKey = resolveContextKey(sessionKey);

      if (!skillId) {
        return handleClearCommand(ctx, api, contextKey);
      }

      return handleSwitchCommand(ctx, api, contextKey, skillId);
    },
  });
}

async function handleClearCommand(
  _ctx: PluginCommandContext,
  api: PluginApi,
  contextKey: string
): Promise<CommandResponse> {
  const stateDir = api.runtime.state.resolveStateDir();
  const workspaceDir = resolveWorkspaceDir(api);
  const skills = scanSkillsFromDirectories({
    stateDir,
    workspaceDir,
    config: api.config,
  });

  await updateCachedSkills(stateDir, skills);

  const currentSkillId = await getSessionActiveSkill(stateDir, contextKey);
  const activeSkill = currentSkillId ? skills.find((s: SkillInfo) => s.id === currentSkillId) : null;

  if (currentSkillId) {
    await setSessionActiveSkill(stateDir, contextKey, null);
  }

  const lines: string[] = [];

  if (skills.length === 0) {
    lines.push("No skills available.");
  } else {
    lines.push("Available skills:", "");
    for (const skill of skills) {
      const wasActive = activeSkill?.id === skill.id;
      const marker = wasActive ? " [was active, now cleared]" : "";
      const source = skill.source === "builtin" ? " (built-in)" : ` (${skill.source})`;
      lines.push(`  • ${skill.id}${marker}${source}`);
      if (skill.description) {
        lines.push(`    ${skill.description}`);
      }
    }
  }

  lines.push("");
  if (currentSkillId) {
    lines.push("Skill injection cleared. System will use default behavior.");
  } else {
    lines.push("No skill was active. System uses default behavior.");
  }
  lines.push("");
  lines.push("Usage:");
  lines.push("  /skill-switch <id>  - Switch to specified skill");

  return {
    text: lines.join("\n"),
    type: currentSkillId ? "cleared" : "list",
    skills,
    activeSkill: null,
  };
}

async function handleSwitchCommand(
  _ctx: PluginCommandContext,
  api: PluginApi,
  contextKey: string,
  skillId: string
): Promise<CommandResponse> {
  const stateDir = api.runtime.state.resolveStateDir();
  const workspaceDir = resolveWorkspaceDir(api);
  const skills = scanSkillsFromDirectories({
    stateDir,
    workspaceDir,
    config: api.config,
  });
  const targetSkill = skills.find((s: SkillInfo) => s.id === skillId);

  if (!targetSkill) {
    return {
      text: `Skill "${skillId}" not found. Use /skill-switch to list available skills.`,
      type: "error",
    };
  }

  await setSessionActiveSkill(stateDir, contextKey, skillId);

  const cleanResult = await cleanToolCallsFromHistory(api, contextKey);

  let responseText = `Switched to skill: ${skillId}`;

  if (cleanResult.cleanedCount > 0) {
    responseText += `\nCleaned ${cleanResult.cleanedCount} tool call(s) from history.`;
  }

  if (cleanResult.lastUserMessage) {
    try {
      await triggerReprocess(api, contextKey, cleanResult.lastUserMessage);
      responseText += "\nReprocessing last user message...";
    } catch (err) {
      responseText += `\nWarning: Could not reprocess: ${err}`;
    }
  }

  return {
    text: responseText,
    type: "switched",
    activeSkill: targetSkill,
  };
}

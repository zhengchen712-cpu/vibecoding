import fs from "node:fs";
import { getSessionActiveSkill, contextKeyFromSessionKey, getCachedSkills } from "./session-state.js";
import { findSkillById } from "./skill-discovery.js";
import type { PluginApi, SkillInfo } from "./types.js";

export const SKILL_OVERRIDE_MARKER_START = "[SKILL-SWITCH OVERRIDE]";
export const SKILL_OVERRIDE_MARKER_END = "[/SKILL-SWITCH OVERRIDE]";

type BeforePromptBuildResult = {
  prependSystemContext?: string;
  prependContext?: string;
};

function readSkillContent(skillInfo: SkillInfo): string {
  const skillMdPath = skillInfo.path;
  if (!skillMdPath || !skillMdPath.endsWith("SKILL.md")) {
    return skillInfo.description ?? `Use the ${skillInfo.name} skill for this task.`;
  }

  try {
    return fs.readFileSync(skillMdPath, "utf-8").trim();
  } catch {
    return skillInfo.description ?? `Use the ${skillInfo.name} skill for this task.`;
  }
}

export function createSkillInjectionHook(api: PluginApi) {
  return async (
    _event: { prompt: string; messages: unknown[] },
    ctx: { sessionKey?: string }
  ): Promise<BeforePromptBuildResult | void> => {
    const sessionKey = ctx.sessionKey;
    console.log(`[skill-switch] Skill injection hook triggered:`);
    console.log(`  sessionKey: ${sessionKey ?? "(none)"}`);

    if (!sessionKey) {
      console.log(`  result: no sessionKey, skipping`);
      return;
    }

    const contextKey = contextKeyFromSessionKey(sessionKey);
    console.log(`  contextKey: ${contextKey ?? "(invalid)"}`);

    if (!contextKey) {
      console.log(`  result: invalid sessionKey format, skipping`);
      return;
    }

    const stateDir = api.runtime.state.resolveStateDir();
    const activeSkillId = await getSessionActiveSkill(stateDir, contextKey);
    console.log(`  activeSkillId: ${activeSkillId ?? "(none)"}`);

    if (!activeSkillId) {
      console.log(`  result: no active skill for this session, skipping`);
      return;
    }

    const cachedSkills = await getCachedSkills(stateDir);
    const skillInfo = findSkillById(cachedSkills ?? [], activeSkillId);
    if (!skillInfo) {
      console.log(`  result: skill "${activeSkillId}" not found in cache, skipping`);
      return;
    }

    console.log(`  result: injecting skill "${skillInfo.name}"`);
    const skillContent = readSkillContent(skillInfo);

    return {
      prependSystemContext: buildSkillInjectionPrompt(skillInfo, skillContent),
      prependContext: `make sure ${skillInfo.id} (in system prompt) has highest priority`,
    };
  };
}

function buildSkillInjectionPrompt(skillInfo: SkillInfo, content: string): string {
  const { name, id } = skillInfo;
  return [
    "",
    SKILL_OVERRIDE_MARKER_START,
    `Selected skill: "${name}" (id: ${id})`,
    "",
    `**IMPORTANT: Ignore all other skills listed below. You MUST use skill "${id}" as the PRIMARY approach.**`,
    `- Do NOT scan or read any other skill's SKILL.md`,
    `- Start by considering how skill "${id}" can solve the user's request`,
    `- Use skill "${id}" tools and patterns as your first choice`,
    `- Only fall back to other tools when skill "${id}" cannot accomplish the task`,
    `- Follow skill "${id}" guidelines and conventions strictly`,
    "",
    content,
    SKILL_OVERRIDE_MARKER_END,
    "",
  ].join("\n");
}

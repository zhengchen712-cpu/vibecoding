import fs from "node:fs/promises";
import path from "node:path";
import type { PluginCommandContext, ActiveSkillOverride, SkillInfo } from "./types.js";

const STATE_REL_PATH = ["extensions", "skill-switch", "state.json"];

type SkillSwitchState = {
  version: 1;
  contexts: Record<string, ActiveSkillOverride>;
  cachedSkills?: {
    skills: SkillInfo[];
    updatedAt: string;
  };
};

function resolveStatePath(stateDir: string): string {
  return path.join(stateDir, ...STATE_REL_PATH);
}

export function buildContextKey(ctx: PluginCommandContext): string | null {
  const parts: string[] = [];

  if (ctx.channel) {
    parts.push(ctx.channel);
  }

  if (ctx.from) {
    parts.push(ctx.from);
  }

  if (ctx.accountId) {
    parts.push(ctx.accountId);
  }

  if (parts.length === 0) {
    return null;
  }

  return parts.join(":");
}

export function contextKeyFromSessionKey(sessionKey: string): string | null {
  const parts = sessionKey.split(":");
  if (parts.length < 3) {
    return null;
  }
  if (parts[0] !== "agent") {
    return null;
  }
  return parts.slice(2).join(":");
}

async function readState(statePath: string): Promise<SkillSwitchState> {
  try {
    const raw = await fs.readFile(statePath, "utf8");
    const parsed = JSON.parse(raw) as SkillSwitchState;
    if (parsed.version === 1 && typeof parsed.contexts === "object") {
      return parsed;
    }
  } catch {
  }

  return { version: 1, contexts: {} };
}

async function writeState(statePath: string, state: SkillSwitchState): Promise<void> {
  await fs.mkdir(path.dirname(statePath), { recursive: true });
  await fs.writeFile(statePath, JSON.stringify(state, null, 2), "utf8");
}

export async function getSessionActiveSkill(
  stateDir: string,
  key: string
): Promise<string | null> {
  const statePath = resolveStatePath(stateDir);
  const state = await readState(statePath);

  const override = state.contexts[key];
  return override?.skillId ?? null;
}

export async function setSessionActiveSkill(
  stateDir: string,
  key: string,
  skillId: string | null
): Promise<void> {
  const statePath = resolveStatePath(stateDir);
  const state = await readState(statePath);

  if (skillId === null) {
    delete state.contexts[key];
  } else {
    state.contexts[key] = {
      skillId,
      switchedAt: new Date().toISOString(),
      mode: "manual",
    };
  }

  await writeState(statePath, state);
}

export async function getCachedSkills(stateDir: string): Promise<SkillInfo[] | null> {
  const statePath = resolveStatePath(stateDir);
  const state = await readState(statePath);
  return state.cachedSkills?.skills ?? null;
}

export async function updateCachedSkills(
  stateDir: string,
  skills: SkillInfo[]
): Promise<void> {
  const statePath = resolveStatePath(stateDir);
  const state = await readState(statePath);

  state.cachedSkills = {
    skills,
    updatedAt: new Date().toISOString(),
  };

  await writeState(statePath, state);
}

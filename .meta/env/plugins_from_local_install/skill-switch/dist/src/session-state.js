import fs from "node:fs/promises";
import path from "node:path";
const STATE_REL_PATH = ["extensions", "skill-switch", "state.json"];
function resolveStatePath(stateDir) {
    return path.join(stateDir, ...STATE_REL_PATH);
}
export function buildContextKey(ctx) {
    const parts = [];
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
export function contextKeyFromSessionKey(sessionKey) {
    const parts = sessionKey.split(":");
    if (parts.length < 3) {
        return null;
    }
    if (parts[0] !== "agent") {
        return null;
    }
    return parts.slice(2).join(":");
}
async function readState(statePath) {
    try {
        const raw = await fs.readFile(statePath, "utf8");
        const parsed = JSON.parse(raw);
        if (parsed.version === 1 && typeof parsed.contexts === "object") {
            return parsed;
        }
    }
    catch {
    }
    return { version: 1, contexts: {} };
}
async function writeState(statePath, state) {
    await fs.mkdir(path.dirname(statePath), { recursive: true });
    await fs.writeFile(statePath, JSON.stringify(state, null, 2), "utf8");
}
export async function getSessionActiveSkill(stateDir, key) {
    const statePath = resolveStatePath(stateDir);
    const state = await readState(statePath);
    const override = state.contexts[key];
    return override?.skillId ?? null;
}
export async function setSessionActiveSkill(stateDir, key, skillId) {
    const statePath = resolveStatePath(stateDir);
    const state = await readState(statePath);
    if (skillId === null) {
        delete state.contexts[key];
    }
    else {
        state.contexts[key] = {
            skillId,
            switchedAt: new Date().toISOString(),
            mode: "manual",
        };
    }
    await writeState(statePath, state);
}
export async function getCachedSkills(stateDir) {
    const statePath = resolveStatePath(stateDir);
    const state = await readState(statePath);
    return state.cachedSkills?.skills ?? null;
}
export async function updateCachedSkills(stateDir, skills) {
    const statePath = resolveStatePath(stateDir);
    const state = await readState(statePath);
    state.cachedSkills = {
        skills,
        updatedAt: new Date().toISOString(),
    };
    await writeState(statePath, state);
}
//# sourceMappingURL=session-state.js.map
import { registerSkillSwitchCommand } from "./src/commands.js";
import { createSkillInjectionHook } from "./src/skill-injection-hook.js";
import { scanSkillsFromDirectories, getSessionSkills, mergeSkills } from "./src/skill-discovery.js";
import { getSessionActiveSkill, setSessionActiveSkill, contextKeyFromSessionKey, updateCachedSkills, } from "./src/session-state.js";
import { cleanToolCallsFromHistory } from "./src/history-cleaner.js";
import { triggerReprocess } from "./src/reprocess.js";
import { resolveWorkspaceDir } from "./src/workspace.js";
const plugin = {
    id: "skill-switch",
    name: "Skill Switch",
    description: "Switch active skill for the current session and clean up tool call history",
    register(api) {
        registerSkillSwitchCommand(api);
        const skillInjectionHook = createSkillInjectionHook(api);
        api.on("before_prompt_build", skillInjectionHook);
        api.registerGatewayMethod("arkclawSkillSelect.list", async (ctx) => {
            const sessionKey = ctx.params.sessionKey;
            const contextKey = sessionKey ? contextKeyFromSessionKey(sessionKey) : null;
            const stateDir = api.runtime.state.resolveStateDir();
            const workspaceDir = resolveWorkspaceDir(api);
            const scannedSkills = scanSkillsFromDirectories({
                stateDir,
                workspaceDir,
                config: api.config,
            });
            await updateCachedSkills(stateDir, scannedSkills);
            let activeSkillId = null;
            if (contextKey) {
                activeSkillId = await getSessionActiveSkill(stateDir, contextKey);
            }
            let sessionStore = null;
            if (sessionKey) {
                try {
                    sessionStore = await api.runtime.agent?.session.loadSessionStore() ?? null;
                }
                catch {
                }
            }
            const sessionSkills = sessionKey && sessionStore
                ? getSessionSkills(sessionStore, sessionKey)
                : [];
            const skills = mergeSkills(scannedSkills, sessionSkills);
            ctx.respond(true, {
                skills: skills.map((s) => ({
                    id: s.id,
                    name: s.name,
                    description: s.description,
                    source: s.source,
                    isActive: s.id === activeSkillId,
                })),
                activeSkillId,
            });
        });
        api.registerGatewayMethod("arkclawSkillSelect.switch", async (ctx) => {
            const sessionKey = ctx.params.sessionKey;
            const skillId = ctx.params.skillId;
            if (!sessionKey) {
                ctx.respond(false, undefined, { code: "INVALID_REQUEST", message: "sessionKey is required" });
                return;
            }
            const contextKey = contextKeyFromSessionKey(sessionKey);
            if (!contextKey) {
                ctx.respond(false, undefined, { code: "INVALID_REQUEST", message: "Invalid sessionKey format" });
                return;
            }
            const stateDir = api.runtime.state.resolveStateDir();
            const workspaceDir = resolveWorkspaceDir(api);
            const skills = scanSkillsFromDirectories({
                stateDir,
                workspaceDir,
                config: api.config,
            });
            await updateCachedSkills(stateDir, skills);
            if (!skillId) {
                const currentSkillId = await getSessionActiveSkill(stateDir, contextKey);
                if (currentSkillId) {
                    await setSessionActiveSkill(stateDir, contextKey, null);
                }
                ctx.respond(true, {
                    action: "cleared",
                    previousSkillId: currentSkillId,
                    skills: skills.map((s) => ({
                        id: s.id,
                        name: s.name,
                        description: s.description,
                        source: s.source,
                        isActive: false,
                    })),
                });
                return;
            }
            const targetSkill = skills.find((s) => s.id === skillId);
            if (!targetSkill) {
                ctx.respond(false, undefined, {
                    code: "SKILL_NOT_FOUND",
                    message: `Skill "${skillId}" not found`,
                    availableSkills: skills.map((s) => s.id),
                });
                return;
            }
            await setSessionActiveSkill(stateDir, contextKey, skillId);
            const cleanResult = await cleanToolCallsFromHistory(api, contextKey);
            const response = {
                action: "switched",
                skill: {
                    id: targetSkill.id,
                    name: targetSkill.name,
                    description: targetSkill.description,
                    source: targetSkill.source,
                },
                cleanedToolCalls: cleanResult.cleanedCount,
            };
            if (cleanResult.lastUserMessage) {
                response.reprocessing = true;
                try {
                    await triggerReprocess(api, contextKey, cleanResult.lastUserMessage);
                }
                catch (err) {
                    response.reprocessing = false;
                    response.reprocessError = String(err);
                }
            }
            ctx.respond(true, response);
        });
    },
};
export default plugin;
//# sourceMappingURL=index.js.map
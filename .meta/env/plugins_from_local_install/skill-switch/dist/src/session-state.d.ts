import type { PluginCommandContext, SkillInfo } from "./types.js";
export declare function buildContextKey(ctx: PluginCommandContext): string | null;
export declare function contextKeyFromSessionKey(sessionKey: string): string | null;
export declare function getSessionActiveSkill(stateDir: string, key: string): Promise<string | null>;
export declare function setSessionActiveSkill(stateDir: string, key: string, skillId: string | null): Promise<void>;
export declare function getCachedSkills(stateDir: string): Promise<SkillInfo[] | null>;
export declare function updateCachedSkills(stateDir: string, skills: SkillInfo[]): Promise<void>;
//# sourceMappingURL=session-state.d.ts.map
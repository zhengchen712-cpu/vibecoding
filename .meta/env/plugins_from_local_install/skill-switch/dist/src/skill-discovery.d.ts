import type { SkillInfo } from "./types.js";
export declare function scanSkillsFromDirectories(params: {
    stateDir: string;
    workspaceDir: string;
    config?: any;
}): SkillInfo[];
export declare function getSessionSkills(sessionStore: Record<string, any>, sessionKey: string): SkillInfo[];
export declare function mergeSkills(cachedSkills: SkillInfo[] | null, sessionSkills: SkillInfo[]): SkillInfo[];
export declare function findSkillById(skills: SkillInfo[], skillId: string): SkillInfo | null;
//# sourceMappingURL=skill-discovery.d.ts.map
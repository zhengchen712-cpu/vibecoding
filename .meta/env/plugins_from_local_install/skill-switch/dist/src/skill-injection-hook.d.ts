import type { PluginApi } from "./types.js";
export declare const SKILL_OVERRIDE_MARKER_START = "[SKILL-SWITCH OVERRIDE]";
export declare const SKILL_OVERRIDE_MARKER_END = "[/SKILL-SWITCH OVERRIDE]";
type BeforePromptBuildResult = {
    prependSystemContext?: string;
    prependContext?: string;
};
export declare function createSkillInjectionHook(api: PluginApi): (_event: {
    prompt: string;
    messages: unknown[];
}, ctx: {
    sessionKey?: string;
}) => Promise<BeforePromptBuildResult | void>;
export {};
//# sourceMappingURL=skill-injection-hook.d.ts.map
export type SkillSource = "builtin" | "session" | "workspace" | "plugin";
export interface SkillInfo {
    id: string;
    name: string;
    description?: string;
    source: SkillSource;
    pluginId?: string;
    path: string;
}
export interface ActiveSkillOverride {
    skillId: string;
    switchedAt: string;
    mode: "manual";
}
export interface CommandResponse {
    text: string;
    type: "list" | "switched" | "cleared" | "error" | "help";
    skills?: SkillInfo[];
    activeSkill?: SkillInfo | null;
}
export interface HistoryCleanResult {
    cleanedCount: number;
    lastUserMessage: any | null;
}
export interface AgentMessage {
    content?: string | any[];
}
export interface PluginApi {
    id: string;
    name: string;
    description: string;
    version: string;
    source: string;
    config: any;
    logger: {
        info: (...args: any[]) => void;
        warn: (...args: any[]) => void;
        error: (...args: any[]) => void;
        debug: (...args: any[]) => void;
    };
    registerCommand: (command: PluginCommandDefinition) => void;
    registerGatewayMethod: (method: string, handler: any) => void;
    on: (event: string, handler: any) => void;
    runtime: {
        state: {
            resolveStateDir: () => string;
        };
        agent?: {
            session: {
                loadSessionStore: () => Promise<Record<string, any>>;
                saveSessionStore: (store: any) => Promise<void>;
                resolveSessionFilePath: () => string;
            };
            resolveAgentWorkspaceDir?: (config: any, agentId?: string) => string;
        };
        subagent?: {
            run: (params: {
                sessionKey: string;
                message: string;
            }) => Promise<any>;
            waitForRun: (params: {
                runId: string;
            }) => Promise<any>;
            getSessionMessages: (params: {
                sessionKey: string;
            }) => Promise<{
                messages: any[];
            }>;
            deleteSession: (params: {
                sessionKey: string;
            }) => Promise<void>;
        };
    };
}
export interface PluginCommandDefinition {
    name: string;
    description: string;
    acceptsArgs?: boolean;
    requireAuth?: boolean;
    handler: (ctx: PluginCommandContext) => any;
}
export interface PluginCommandContext {
    channel?: string;
    from?: string;
    to?: string;
    accountId?: string;
    isAuthorizedSender: boolean;
    commandBody: string;
    config: any;
    args?: string;
    requestConversationBinding: () => void;
    detachConversationBinding: () => void;
    getCurrentConversationBinding: () => any;
}
//# sourceMappingURL=types.d.ts.map
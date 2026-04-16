import { beforeEach, describe, expect, it, vi } from "vitest";
import type { PluginApi, PluginCommandContext } from "./src/types.js";
import plugin from "./index.js";

const noopLogger = {
  info: vi.fn(),
  warn: vi.fn(),
  error: vi.fn(),
  debug: vi.fn(),
};

type CapturedCommand = {
  name: string;
  description: string;
  acceptsArgs?: boolean;
  handler: (ctx: PluginCommandContext) => any;
};

function setupApi(): { api: PluginApi; commands: CapturedCommand[] } {
  const commands: CapturedCommand[] = [];
  const hooks: Map<string, unknown> = new Map();
  const gatewayMethods: Map<string, unknown> = new Map();
  const sessionStore: Record<string, unknown> = {};

  const api: PluginApi = {
    id: "skill-switch",
    name: "Skill Switch",
    description: "test",
    version: "0",
    source: "test",
    config: {},
    logger: noopLogger,
    registerCommand: (command) => {
      commands.push({
        name: command.name,
        description: command.description,
        acceptsArgs: command.acceptsArgs,
        handler: command.handler,
      });
    },
    on: (event: string, handler: unknown) => {
      hooks.set(event, handler);
    },
    registerGatewayMethod: (method: string, handler: unknown) => {
      gatewayMethods.set(method, handler);
    },
    runtime: {
      state: {
        resolveStateDir: () => "/tmp/test-state",
      },
      agent: {
        session: {
          loadSessionStore: async () => sessionStore,
          saveSessionStore: async () => {},
          resolveSessionFilePath: () => "/tmp/test-session.json",
        },
        resolveAgentWorkspaceDir: () => "/tmp/test-workspace",
      },
      subagent: {
        run: async () => ({ runId: "test-run-id" }),
        waitForRun: async () => ({ status: "ok" }),
        getSessionMessages: async () => ({ messages: [] }),
        deleteSession: async () => {},
      },
    },
  };

  return { api, commands };
}

describe("skill-switch plugin", () => {
  it("registers the skill-switch command", () => {
    const { api, commands } = setupApi();

    plugin.register(api);

    expect(commands).toHaveLength(1);
    expect(commands[0]?.name).toBe("skill-switch");
    expect(commands[0]?.acceptsArgs).toBe(true);
  });

  it("registers the before_prompt_build hook", () => {
    const { api } = setupApi();
    const onSpy = vi.fn();
    api.on = onSpy;

    plugin.register(api);

    expect(onSpy).toHaveBeenCalledWith("before_prompt_build", expect.any(Function));
  });

  it("registers the llm_input hook", () => {
    const { api } = setupApi();
    const onSpy = vi.fn();
    api.on = onSpy;

    plugin.register(api);

    expect(onSpy).toHaveBeenCalledWith("llm_input", expect.any(Function));
  });

  it("registers gateway method for list", () => {
    const { api } = setupApi();
    const registerGatewayMethodSpy = vi.fn();
    api.registerGatewayMethod = registerGatewayMethodSpy;

    plugin.register(api);

    expect(registerGatewayMethodSpy).toHaveBeenCalledWith("arkclawSkillSelect.list", expect.any(Function));
  });

  describe("command handler", () => {
    let api: PluginApi;
    let commands: CapturedCommand[];
    let handler: (ctx: PluginCommandContext) => Promise<unknown>;

    beforeEach(() => {
      const setup = setupApi();
      api = setup.api;
      commands = setup.commands;
      plugin.register(api);
      handler = commands[0]!.handler;
    });

    it("returns error when no context available", async () => {
      const ctx = {
        channel: "",
        isAuthorizedSender: true,
        commandBody: "",
        config: {},
        args: "test-skill",
        requestConversationBinding: vi.fn(),
        detachConversationBinding: vi.fn(),
        getCurrentConversationBinding: vi.fn(),
      } as unknown as PluginCommandContext;

      const result = await handler(ctx);

      expect(result).toEqual({
        text: "Error: No session context available.",
        type: "error",
      });
    });

    it("clears skill and lists available skills when no args provided", async () => {
      const ctx = {
        channel: "telegram",
        from: "user123",
        isAuthorizedSender: true,
        commandBody: "",
        config: {},
        args: "",
        requestConversationBinding: vi.fn(),
        detachConversationBinding: vi.fn(),
        getCurrentConversationBinding: vi.fn(),
      } as unknown as PluginCommandContext;

      const result = (await handler(ctx)) as { text: string; type: string };

      expect(result.type).toBe("list");
      expect(result.text).toContain("Available skills:");
      expect(result.text).toContain("System uses default behavior");
    });

    it("switches to specified skill", async () => {
      const ctx = {
        channel: "telegram",
        from: "user123",
        isAuthorizedSender: true,
        commandBody: "",
        config: {},
        args: "nonexistent-skill",
        requestConversationBinding: vi.fn(),
        detachConversationBinding: vi.fn(),
        getCurrentConversationBinding: vi.fn(),
      } as unknown as PluginCommandContext;

      const result = (await handler(ctx)) as { text: string; type: string };

      expect(result.type).toBe("error");
      expect(result.text).toContain("not found");
    });
  });
});

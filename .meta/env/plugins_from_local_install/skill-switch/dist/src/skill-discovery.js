import fs from "node:fs";
import path from "node:path";
function scanSkillsDir(dir, source) {
    const skills = [];
    try {
        const entries = fs.readdirSync(dir, { withFileTypes: true });
        for (const entry of entries) {
            if (!entry.isDirectory())
                continue;
            if (entry.name.startsWith("."))
                continue;
            if (entry.name === "node_modules")
                continue;
            const skillDir = path.join(dir, entry.name);
            const skillMdPath = path.join(skillDir, "SKILL.md");
            try {
                if (fs.existsSync(skillMdPath)) {
                    let name = entry.name;
                    let description;
                    try {
                        const content = fs.readFileSync(skillMdPath, "utf-8");
                        const titleMatch = content.match(/^#\s+(.+)$/m);
                        if (titleMatch) {
                            name = titleMatch[1].trim();
                        }
                        const descMatch = content.match(/^#\s+.+\n\n(.+?)(?:\n\n|$)/s);
                        if (descMatch) {
                            description = descMatch[1].trim().slice(0, 200);
                        }
                    }
                    catch {
                    }
                    skills.push({
                        id: entry.name,
                        name,
                        description,
                        source,
                        path: skillMdPath,
                    });
                }
            }
            catch {
            }
        }
    }
    catch {
    }
    return skills;
}
export function scanSkillsFromDirectories(params) {
    const { stateDir, workspaceDir, config } = params;
    const skillMap = new Map();
    const managedSkillsDir = path.join(stateDir, "skills");
    for (const skill of scanSkillsDir(managedSkillsDir, "plugin")) {
        skillMap.set(skill.id, skill);
    }
    const workspaceSkillsDir = path.join(workspaceDir, "skills");
    for (const skill of scanSkillsDir(workspaceSkillsDir, "workspace")) {
        skillMap.set(skill.id, skill);
    }
    const projectAgentsSkillsDir = path.join(workspaceDir, ".agents", "skills");
    for (const skill of scanSkillsDir(projectAgentsSkillsDir, "workspace")) {
        skillMap.set(skill.id, skill);
    }
    const extraDirs = config?.skills?.load?.extraDirs ?? [];
    for (const extraDir of extraDirs) {
        if (typeof extraDir !== "string")
            continue;
        for (const skill of scanSkillsDir(extraDir, "workspace")) {
            skillMap.set(skill.id, skill);
        }
    }
    return Array.from(skillMap.values()).sort((a, b) => a.name.localeCompare(b.name));
}
export function getSessionSkills(sessionStore, sessionKey) {
    const skills = [];
    try {
        const sessionEntry = sessionStore[sessionKey];
        const snapshotSkills = sessionEntry?.skillsSnapshot?.skills ?? [];
        for (const s of snapshotSkills) {
            skills.push({
                id: s.name,
                name: s.name,
                description: undefined,
                source: "session",
                path: "",
            });
        }
    }
    catch {
    }
    return skills;
}
export function mergeSkills(cachedSkills, sessionSkills) {
    const skillMap = new Map();
    if (cachedSkills) {
        for (const s of cachedSkills) {
            skillMap.set(s.id, s);
        }
    }
    for (const s of sessionSkills) {
        if (!skillMap.has(s.id)) {
            skillMap.set(s.id, s);
        }
    }
    return Array.from(skillMap.values()).sort((a, b) => a.name.localeCompare(b.name));
}
export function findSkillById(skills, skillId) {
    return skills.find((s) => s.id === skillId) ?? null;
}
//# sourceMappingURL=skill-discovery.js.map
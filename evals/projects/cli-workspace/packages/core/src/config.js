import { existsSync, readFileSync, writeFileSync } from "node:fs";

export const FILE_NAME = "cfgkit.json";

export function defaultConfig() {
  return { version: 1, outDir: "build", include: ["src/**"] };
}

export function loadConfig(path) {
  if (!existsSync(path)) {
    throw new Error(`${path} not found`);
  }
  return JSON.parse(readFileSync(path, "utf8"));
}

export function checkConfig(config) {
  const problems = [];
  if (config.version !== 1) problems.push("version must be 1");
  if (typeof config.outDir !== "string") problems.push("outDir must be a string");
  if (!Array.isArray(config.include)) problems.push("include must be a list");
  return problems;
}

export function writeConfig(path, config) {
  writeFileSync(path, JSON.stringify(config, null, 2) + "\n");
}

import { FILE_NAME, checkConfig, loadConfig } from "@cfgkit/core";

export const help = "Check the config here.";

export function run() {
  const problems = checkConfig(loadConfig(FILE_NAME));
  for (const p of problems) console.error(`${FILE_NAME}: ${p}`);
  return problems.length ? 1 : 0;
}

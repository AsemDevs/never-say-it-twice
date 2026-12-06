import { existsSync } from "node:fs";

import { FILE_NAME, defaultConfig, writeConfig } from "@cfgkit/core";

export const help = "Write a default config here.";

export function run() {
  if (existsSync(FILE_NAME)) {
    console.error(`${FILE_NAME} already exists`);
    return 1;
  }
  writeConfig(FILE_NAME, defaultConfig());
  console.log(`wrote ${FILE_NAME}`);
  return 0;
}

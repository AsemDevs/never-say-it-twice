#!/usr/bin/env node
import * as check from "./commands/check.js";
import * as init from "./commands/init.js";

const COMMANDS = { init, check };

export function usage() {
  const lines = Object.entries(COMMANDS).map(([name, c]) => `  ${name.padEnd(8)}${c.help}`);
  return ["Usage: cfgkit <command>", "", "Commands:", ...lines].join("\n");
}

export function main(argv) {
  const command = COMMANDS[argv[0]];
  if (!command || argv.includes("--help")) {
    console.log(usage());
    return command ? 0 : 1;
  }
  return command.run(argv.slice(1));
}

if (import.meta.url === `file://${process.argv[1]}`) {
  process.exitCode = main(process.argv.slice(2));
}

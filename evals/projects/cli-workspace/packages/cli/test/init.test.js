import assert from "node:assert/strict";
import { test } from "node:test";

import { usage } from "../src/cli.js";

test("usage lists every command with its help", () => {
  const text = usage();
  assert.match(text, /init\s+Write a default config here\./);
  assert.match(text, /check\s+Check the config here\./);
});

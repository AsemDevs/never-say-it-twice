import assert from "node:assert/strict";
import { test } from "node:test";

import { checkConfig, defaultConfig } from "../src/config.js";

test("the default config checks clean", () => {
  assert.deepEqual(checkConfig(defaultConfig()), []);
});

test("a wrong version is reported", () => {
  assert.deepEqual(checkConfig({ ...defaultConfig(), version: 2 }), ["version must be 1"]);
});

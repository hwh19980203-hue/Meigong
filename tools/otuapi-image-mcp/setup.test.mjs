import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import { renderMcpConfig, setup } from "./setup.mjs";

test("setup replaces only the target MCP and is repeatable with portable paths", () => {
  const existing = 'model = "keep-me"\n\n[mcp_servers.other]\ncommand = "keep-other"\n\n[mcp_servers.otuapi_image]\ncommand = "old"\n\n[mcp_servers.otuapi_image.env]\nOLD = "old"\n\n[projects."D:/other"]\ntrust_level = "trusted"\n';
  const output = renderMcpConfig(existing, "E:\\Team Space\\美工\\server.mjs", "E:\\Team Space\\美工\\raw\\assets\\generated");
  assert.ok(output.includes('model = "keep-me"'));
  assert.ok(output.includes('command = "keep-other"'));
  assert.ok(output.includes('[projects."D:/other"]'));
  assert.ok(!output.includes('command = "old"'));
  assert.ok(!output.includes('OLD = "old"'));
  assert.ok(output.includes('E:/Team Space/美工/server.mjs'));
  assert.equal(output.match(/\[mcp_servers\.otuapi_image\]/g).length, 1);
  assert.equal(renderMcpConfig(output, "E:\\Team Space\\美工\\server.mjs", "E:\\Team Space\\美工\\raw\\assets\\generated"), output);
});

test("installer stores key only in local dotenv, preserves unrelated settings", async () => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), "zexapi-setup-test-"));
  try {
    await fs.writeFile(path.join(dir, "config.toml"), 'model = "keep-me"\n');
    await fs.writeFile(path.join(dir, ".env"), 'OTHER_TOKEN=local-fixture\nOTUAPI_API_KEY=old-fixture\n');
    await setup({ codexHome: dir, apiKey: "new-local-fixture" });
    const config = await fs.readFile(path.join(dir, "config.toml"), "utf8");
    assert.ok(!config.includes("new-local-fixture"));
    assert.ok(config.includes("gpt-image-2.6"));
    const dotEnv = await fs.readFile(path.join(dir, ".env"), "utf8");
    assert.ok(dotEnv.includes("OTHER_TOKEN=local-fixture"));
    assert.equal(dotEnv.match(/OTUAPI_API_KEY=/g).length, 1);
    assert.ok(dotEnv.includes("OTUAPI_API_KEY=new-local-fixture"));
    await setup({ codexHome: dir });
    assert.equal(await fs.readFile(path.join(dir, "config.toml"), "utf8"), config);
  } finally {
    await fs.rm(dir, { recursive: true, force: true });
  }
});

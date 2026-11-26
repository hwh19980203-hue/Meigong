// Launch a fresh copy of this MCP server so an existing Codex session can test
// updated code without using its already-running, older MCP process.
import fs from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const inputFile = process.argv[2];
if (!inputFile) throw new Error("Usage: node run-image-task.mjs <task.json>");
const task = JSON.parse(await fs.readFile(inputFile, "utf8"));
const client = new Client({ name: "zexapi-image-task", version: "0.2.0" });
const transport = new StdioClientTransport({
  command: process.execPath,
  args: [fileURLToPath(new URL("./server.mjs", import.meta.url))],
  env: process.env
});
try {
  await client.connect(transport);
  console.log(JSON.stringify({ event: "submitting", model: task.arguments?.model, tool: task.name || "generate_image" }));
  const result = await client.callTool({ name: task.name || "generate_image", arguments: task.arguments }, undefined, { timeout: 660000 });
  await fs.writeFile(inputFile + ".result.json", JSON.stringify(result, null, 2));
  console.log(JSON.stringify(result));
  if (result.isError) process.exitCode = 1;
} finally {
  await client.close();
}

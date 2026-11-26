import { fileURLToPath } from "node:url";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const client = new Client({ name: "zexapi-readonly-check", version: "0.2.0" });
try {
  await client.connect(new StdioClientTransport({ command: process.execPath, args: [fileURLToPath(new URL("./server.mjs", import.meta.url))], env: process.env }));
  const result = await client.callTool({ name: "check_connection", arguments: {} }, undefined, { timeout: 30000 });
  console.log(JSON.stringify(result.structuredContent || result.content, null, 2));
  if (result.isError || !result.structuredContent?.default_model_available || !result.structuredContent?.recommended_banana_available) process.exitCode = 1;
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
} finally {
  await client.close();
}

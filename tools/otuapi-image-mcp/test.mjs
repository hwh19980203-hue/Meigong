import { test } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

test("MCP requests follow ZexAPI routing, SSE and image response contracts", async () => {
  const requests = [];
  const png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jZ1kAAAAASUVORK5CYII=";
  const gif = Buffer.from("GIF89a", "ascii").toString("base64");
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), "zexapi-mcp-test-"));
  const mock = http.createServer(async (req, res) => {
    let raw = "";
    for await (const chunk of req) raw += chunk;
    const body = raw ? JSON.parse(raw) : {};
    requests.push({ route: req.url, body });
    if (req.url === "/v1/models") {
      res.setHeader("content-type", "application/json");
      res.end(JSON.stringify({ data: [{ id: "gpt-image-2.6" }, { id: "nano-banana-2.1" }] }));
    } else if (req.url === "/v1/videos") {
      res.setHeader("content-type", "application/json");
      res.end(JSON.stringify({ id: "task_local", status: "completed", image_url: `http://127.0.0.1:${mock.address().port}/fixture.png` }));
    } else if (req.url === "/fixture.png") {
      res.setHeader("content-type", "image/png");
      res.end(Buffer.from(png, "base64"));
    } else if (req.url.includes(":generateContent")) {
      res.setHeader("content-type", "application/json");
      res.end(JSON.stringify({ data: [{ b64_json: png }] }));
    } else if (body.stream) {
      res.setHeader("content-type", "text/event-stream");
      res.write(": connected\r");
      res.write("\n\r\n: keepalive\r\n\r\n");
      if (body.prompt === "upstream error") {
        res.end('data: {"type":"image_generation.failed","error":{"message":"mock failed"}}\n\ndata: [DONE]\n\n');
      } else {
        const payload = `data: ${JSON.stringify({ type: "image_generation.completed", b64_json: body.model.endsWith("-gif") ? gif : png })}\n\ndata: [DONE]\n\n`;
        res.write(payload.slice(0, 31));
        res.end(payload.slice(31));
      }
    } else {
      res.setHeader("content-type", "application/json");
      res.end(JSON.stringify({ data: [{ b64_json: png }] }));
    }
  });
  await new Promise(resolve => mock.listen(0, "127.0.0.1", resolve));
  const transport = new StdioClientTransport({
    command: process.execPath,
    args: [fileURLToPath(new URL("./server.mjs", import.meta.url))],
    env: { ...process.env, OTUAPI_API_KEY: "local-test-only", OTUAPI_BASE_URL: `http://127.0.0.1:${mock.address().port}`, OTUAPI_IMAGE_OUTPUT_DIR: dir, OTUAPI_IMAGE_MODEL: "gpt-image-2.6" }
  });
  const client = new Client({ name: "contract-test", version: "1.0.0" });
  async function call(name, args = {}) {
    return client.callTool({ name, arguments: { prompt: "local contract fixture", ...args } });
  }
  try {
    await client.connect(transport);
    const tools = await client.listTools();
    assert.equal(tools.tools.length, 3);
    assert.ok(tools.tools.find(tool => tool.name === "generate_image").inputSchema.properties.stream);
    const health = await client.callTool({ name: "check_connection", arguments: {} });
    assert.equal(health.structuredContent.default_model_available, true);
    assert.equal(health.structuredContent.recommended_banana_available, true);

    const generated = await call("generate_image");
    assert.equal(generated.isError, undefined);
    assert.equal(requests.at(-1).route, "/v1/images/generations");
    assert.equal(requests.at(-1).body.model, "gpt-image-2.6");
    assert.equal(requests.at(-1).body.response_format, "b64_json");
    assert.deepEqual(await fs.readFile(generated.structuredContent.file_path), Buffer.from(png, "base64"));

    await call("generate_image", { model: "image2", images: ["data:image/png;base64," + png], size: "1280x720" });
    assert.equal(requests.at(-1).route, "/v1/images/edits");
    assert.equal(requests.at(-1).body.model, "gpt-image-2");
    assert.equal(requests.at(-1).body.image, "data:image/png;base64," + png);

    await call("edit_image", { model: "gpt-image-2.6-2K", stream: false, images: [png, png] });
    assert.equal(requests.at(-1).route, "/v1/images/edits");
    assert.equal(requests.at(-1).body.size, "2048x2048");
    assert.deepEqual(requests.at(-1).body.image, [png, png]);

    const before = requests.length;
    const badSize = await call("generate_image", { size: "1792x1024" });
    assert.equal(badSize.isError, true);
    const tooMany = await call("generate_image", { api_format: "videos", images: Array(9).fill(png) });
    assert.equal(tooMany.isError, true);
    assert.equal(requests.length, before);

    const asyncImage = await call("generate_image", { model: "gpt-image-2.6-4K", api_format: "videos", images: [png], size: "3840x2160" });
    assert.ok(asyncImage.structuredContent.file_path);
    const asyncRequest = requests.findLast(x => x.route === "/v1/videos");
    assert.equal(asyncRequest.body.size, "3840x2160");
    assert.equal(asyncRequest.body.aspect_ratio, undefined);

    await call("generate_image", { model: "nano-banana-2.1", images: [png] });
    assert.equal(requests.findLast(x => x.route === "/v1/videos").body.model, "nano-banana-2.1");

    await call("edit_image", { model: "gemini-3.1-flash-image-preview", images: [png], size: "2048x1152" });
    assert.equal(requests.at(-1).route, "/v1beta/models/gemini-3.1-flash-image:generateContent");
    assert.deepEqual(requests.at(-1).body.generationConfig.responseModalities, ["IMAGE"]);
    assert.equal(requests.at(-1).body.generationConfig.imageConfig.imageSize, "2K");
    assert.equal(requests.at(-1).body.contents[0].parts[1].inlineData.data, png);

    const animated = await call("generate_image", { model: "gpt-image-2.6-gif" });
    assert.ok(animated.structuredContent.file_path.endsWith(".gif"));

    const failureCount = requests.length;
    const failed = await call("generate_image", { prompt: "upstream error" });
    assert.equal(failed.isError, true);
    assert.equal(requests.length, failureCount + 1, "paid request must not auto-retry");
  } finally {
    await client.close();
    await new Promise(resolve => mock.close(resolve));
    // Keep user files untouched; remove only files in this test's unique temp dir.
    await fs.rm(dir, { recursive: true, force: true });
  }
});

import fs from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";

const toolDir = path.dirname(fileURLToPath(import.meta.url));

export function renderMcpConfig(existing, serverPath, outputDir) {
  // Replace only this tool's tables; retain all other Codex settings and servers.
  const remaining = existing.replace(/^\[mcp_servers\.otuapi_image(?:\.[^\]\r\n]+)?\][^\r\n]*(?:\r?\n[\s\S]*?)(?=^\[|$(?![\s\S]))/gm, "").trimEnd();
  const block = [
    "[mcp_servers.otuapi_image]",
    'command = "node"',
    `args = [${JSON.stringify(serverPath.replaceAll("\\", "/"))}]`,
    'env_vars = ["OTUAPI_API_KEY"]',
    "startup_timeout_sec = 30",
    "tool_timeout_sec = 660",
    "",
    "[mcp_servers.otuapi_image.env]",
    'OTUAPI_BASE_URL = "https://api.zexapi.com"',
    'OTUAPI_IMAGE_MODEL = "gpt-image-2.6"',
    `OTUAPI_IMAGE_OUTPUT_DIR = ${JSON.stringify(outputDir.replaceAll("\\", "/"))}`,
    ""
  ].join("\n");
  return (remaining ? remaining + "\n\n" : "") + block;
}

async function readOptional(file) {
  try { return await fs.readFile(file, "utf8"); }
  catch (error) { if (error.code === "ENOENT") return ""; throw error; }
}

export async function setup({ codexHome = process.env.CODEX_HOME || path.join(os.homedir(), ".codex"), apiKey = process.env.OTUAPI_SETUP_API_KEY?.trim() || "" } = {}) {
  const configPath = path.join(codexHome, "config.toml");
  const envPath = path.join(codexHome, ".env");
  const [config, envText] = await Promise.all([readOptional(configPath), readOptional(envPath)]);
  if (!apiKey && !process.env.OTUAPI_API_KEY && !/^\s*OTUAPI_API_KEY=\s*["']?[^\s"']+/m.test(envText)) {
    throw new Error("No API key found. Run setup.ps1 and enter the company-provided ZexAPI key; keys are not included in GitHub.");
  }
  if (/[\r\n]/.test(apiKey)) throw new Error("API key must be a single line.");
  const serverPath = path.join(toolDir, "server.mjs");
  const outputDir = path.resolve(toolDir, "../../raw/assets/generated");
  const updated = renderMcpConfig(config, serverPath, outputDir);
  await fs.mkdir(codexHome, { recursive: true });
  if (config && config !== updated) await fs.writeFile(`${configPath}.${Date.now()}.bak`, config, { mode: 0o600 });
  if (apiKey) {
    const newLine = `OTUAPI_API_KEY=${apiKey}`;
    const nextEnv = /^\s*OTUAPI_API_KEY=.*$/m.test(envText)
      ? envText.replace(/^\s*OTUAPI_API_KEY=.*$/gm, () => newLine)
      : envText.trimEnd() + (envText.trim() ? "\n" : "") + newLine + "\n";
    await fs.writeFile(envPath, nextEnv, { mode: 0o600 });
  }
  await fs.writeFile(configPath, updated, { mode: 0o600 });
  return { configPath, serverPath, outputDir, keyConfigured: true };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const result = await setup();
    console.log(JSON.stringify(result, null, 2));
    console.log("Setup complete. Restart Codex, open this repository and ask for an otuapi_image model-list check or image task.");
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

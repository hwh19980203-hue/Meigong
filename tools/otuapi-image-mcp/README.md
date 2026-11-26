# otuapi-image-mcp（ZexAPI）

本地 MCP，连接章鱼哥 ZexAPI 图片服务。2026-11-25 按新版文档更新；保留 MCP 名称与 OTUAPI 环境变量兼容现有安装。

## 同事首次安装

在克隆的仓库根目录运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\otuapi-image-mcp\setup.ps1
```

需要 Node.js 20+。脚本安装锁定依赖、自动配置实际路径，安全提示输入本机 Key（可按 Enter 复用已有 Key），保留其他 Codex 配置并备份原配置，然后只读检查连接。完成后重启 Codex。完整步骤见仓库根 README 和 [[wiki/workflows/同事接入Codex作图接口]]。

## 配置

密钥使用 `OTUAPI_API_KEY`（进程环境或 `<CODEX_HOME>/.env`（默认 `%USERPROFILE%\.codex\.env`）），不要写入仓库。

可选环境变量：

- `OTUAPI_BASE_URL`：默认 `https://api.zexapi.com`。
- `OTUAPI_IMAGE_MODEL`：默认 `gpt-image-2.6`；也兼容 `OTUAPI_IMAGE_DEFAULT_MODEL`。
- `OTUAPI_IMAGE_OUTPUT_DIR`：默认当前仓库的 `raw/assets/generated`（按脚本实际位置计算）。
- `OTUAPI_REQUEST_TIMEOUT_MS`：默认 600000；MCP tool_timeout_sec 建议 660。
- `OTUAPI_VIDEO_TASK_POLL_INTERVAL_MS`：默认 5000。
- `OTUAPI_VIDEO_TASK_MAX_POLLS`：默认 120。

更新后重新加载 MCP 或重启 Codex，已打开窗口可能仍持有旧进程。

## 工具和请求

`check_connection` 只读检查鉴权与模型列表，不生成图片。可用 `npm run check` 从新 MCP 进程执行。

`generate_image`、`edit_image` 接受 prompt、model、size、images、api_format、stream、response_format、output_dir、filename_prefix。

- 默认 GPT 同步：有参考图使用 `/v1/images/edits`，无参考图使用 `/v1/images/generations`；JSON 参考图字段为 `image`。
- 默认 `stream: true` 使用 SSE 心跳；解析 `image_generation.completed`，不自动重试计费请求。可设 false 使用一次性 JSON。
- 默认 `response_format: "b64_json"`；支持 `url` 并立即下载。
- `nano_banana_*` 和 `nano-banana-*` 自动走 `/v1/videos` 异步并轮询；GPT 可用 `api_format: "videos"` 显式选择异步。
- `gemini-*` 自动走 `/v1beta/models/{model}:generateContent`，使用 `["IMAGE"]` 和 imageConfig。
- api_format 可选 auto / openai_images / generate_content / videos。
- 旧 `image2` 映射为 `gpt-image-2`；两个旧 Gemini preview 名称映射到不带 preview 的名称。
- 工具最多 10 张参考图；GPT 异步最多 8 张。产品任务必须传实拍参考图，产品母版规则见 AGENTS.md。

Banana 当前推荐 `nano-banana-2.1`（1K）及其 2K / 4K 型号；同步可选 `gemini-nano-banana-2.1`。小说等明确的非产品纯文生图任务可不传参考图。

## 模型和尺寸

默认 `gpt-image-2.6` 1K，可显式选旧 `gpt-image-2`、固定 2K / 4K 型号及 flare / sunburst。账户实际支持以实时模型列表为准。

| 档位 | 正方形 | 16:9 | 9:16 |
| --- | --- | --- | --- |
| 1K | 1024x1024 | 1280x720 | 720x1280 |
| 2K | 2048x2048 | 2048x1152 | 1152x2048 |
| 4K | 2880x2880 | 3840x2160 | 2160x3840 |

不传 size 时按型号后缀选正方形。GPT 固定档位校验像素尺寸，旧 1792x1024 / 1024x1792 会被拒绝。Gemini 使用比例和档位，实际像素可能浮动。

```json
{
  "prompt": "按已确认的视觉方案处理参考图。产品物理特征以实拍为准。",
  "model": "gpt-image-2",
  "size": "1280x720",
  "images": ["https://example.com/reference.png"],
  "filename_prefix": "product-draft"
}
```

资产保存到 raw/assets/generated，只有质检通过的终版才进入 output/imagegen；工具不会自动批准或复制正式交付。

## 验证

`npm test` 使用本地 HTTP 模拟服务，验证实际 MCP stdio 调用，不调用外部生图服务。`node --check server.mjs` 检查语法。

如需绕过当前会话的旧 MCP 进程，可执行 `node run-image-task.mjs <task.json>`；JSON 结构为 `{ "name": "generate_image", "arguments": { ... } }`，结果保存在任务文件旁的 `.result.json` 中。该命令会真实提交计费请求，不是离线测试，不自动重试。

## 文档

- https://zexapi.com/docs/gpt-image-sync.html
- https://zexapi.com/docs/gpt-image-async.html
- https://zexapi.com/docs/banana-sync.html

---
title: "Otuapi 做图接口工作流"
date: 2026-11-25
type: workflow
tags: [AI作图, Codex, otuapi, MCP]
---

# Otuapi 做图接口工作流

## 用途

黑伞美工知识库已把 otuapi 的图片接口接入 Codex，作为日常作图、测试图、主图草稿、A+ 图草稿和参考图改图的本地工具。

## 当前接入（2026-11-25）

- 服务：章鱼哥 ZexAPI；为兼容现有会话，MCP 名称仍为 `otuapi_image`，密钥变量仍为 `OTUAPI_API_KEY`。
- API 基址：`https://api.zexapi.com`。文档同时列出 `https://v1.zygapi.com` 和 `https://zygapi.com`；三者本次模型列表检查均返回 HTTP 200。
- 默认模型：`gpt-image-2.6`（当前网站 GPT 最新系列）；可显式指定旧 `gpt-image-2`、2K/4K 型号、flare / sunburst 等，具体可用性以账户与实时模型列表为准。默认分辨率保持 1K，避免无意提高分辨率和费用。
- 兼容旧调用：`image2` 自动映射到 `gpt-image-2`；两个旧 Gemini `*-preview` 名称映射到不带 `-preview` 的名称。
- 工具：`generate_image`、`edit_image`；生成和改图均支持 URL / Base64 / data URL 参考图。产品任务仍必须读取并传入实拍参考图。
- GPT 同步：有参考图走 `/v1/images/edits`，无参考图走 `/v1/images/generations`；JSON 图片字段为 `image`（单张或数组）。
- GPT 同步默认 `stream: true`，解析 SSE 的 `image_generation.completed` 事件和心跳；`stream: false` 使用一次性 JSON。默认 `response_format: "b64_json"`，结果保存为本地图片；也支持 `url` 并立即下载。
- Banana 最新推荐：`nano-banana-2.1`（1K），可选 `nano-banana-2.1-2K` / `nano-banana-2.1-4K`；同步可用 `gemini-nano-banana-2.1`。这是服务商当前目录名称，上游模型身份未独立验证。
- 异步：`nano_banana_*`、`nano-banana-*` 默认走 `POST /v1/videos` 和 `GET /v1/videos/{id}`；GPT 可显式指定 `api_format: "videos"`，尺寸传 `size`，参考图传 `images`，最多 8 张。
- Gemini：`gemini-3-pro-image`、`gemini-3.1-flash-image`、`gemini-nano-banana-2.1` 默认走 `/v1beta/models/{model}:generateContent`；使用 `["IMAGE"]` 模态，以及 `imageConfig.aspectRatio` / `imageSize`。
- 工具参考图上限保留 10 张；GPT 异步最多 8 张，超限在本地拦截。
- 单次请求超时默认 600 秒，MCP 调用上限设为 660 秒；异步最多轮询 120 次、间隔 5 秒。超时不自动重复提交计费任务，需先查明任务状态。

用户明确要求小说插画等非产品测试时，允许纯文生图；产品任务继续强制实拍参考。

## 尺寸与文件

- GPT 1K：正方形 `1024x1024`、横版 16:9 `1280x720`、竖版 9:16 `720x1280`。
- GPT 2K：正方形 `2048x2048`、横版 `2048x1152`、竖版 `1152x2048`。
- GPT 4K：文档定义的正方形为 `2880x2880`，横版 `3840x2160`、竖版 `2160x3840`，不要自行改成 4096 正方形。
- 固定档位型号按对应档位选尺寸；flare / sunburst 通过 `size` 选档。其他比例见官方尺寸表。旧 `1792x1024` / `1024x1792` 在 GPT 请求前会被拦截。
- 不传 `size` 时按型号后缀选择正方形尺寸。Gemini 实际像素可能浮动，最终交付仍需检查尺寸。
- 生成资产：`raw/assets/generated/`；正式终版：`output/imagegen/[编号-产品名]/`。

## 同事接入

同事从 GitHub 克隆后，运行 `tools/otuapi-image-mcp/setup.ps1`，在本机输入公司分配的 API Key，完成只读自检并重启 Codex。默认保存路径按各自仓库位置计算。详细步骤见 [[wiki/workflows/同事接入Codex作图接口]]。

## 密钥与配置

- MCP 配置：`C:\Users\Q\.codex\config.toml`，本次已更新基址、默认模型与工具超时。
- 密钥：用户环境变量或 `C:\Users\Q\.codex\.env` 中的 `OTUAPI_API_KEY`，本次沿用现有密钥，不写入库。
- 可选环境变量沿用 `OTUAPI_BASE_URL`、`OTUAPI_IMAGE_MODEL`、`OTUAPI_IMAGE_OUTPUT_DIR`；请求超时为 `OTUAPI_REQUEST_TIMEOUT_MS`。
- 更新代码或配置后，已打开的 Codex 窗口需重新加载 MCP 或重启。当前会话可能仍持有旧进程和旧 schema。

## 验证边界与文档来源

2026-11-25 初次更新时，现有密钥对三个文档域名的 `/v1/models` 检查均返回 HTTP 200、56 个模型，本地模拟测试通过。随后用户授权真实生图，已用新启动的 MCP 进程通过新基址完成 1 次 `nano-banana-2.1` 生成，任务 `completed`，下载并检查 JPEG（1376×768），详见 [[wiki/cases/2026-11-25-Banana2.1-蛊真人接口测试]]。这证明本次型号与调用链实际成功，不代表所有型号均已验证或账户余额充足。

- [GPT 同步文档](https://zexapi.com/docs/gpt-image-sync.html)
- [GPT 异步文档](https://zexapi.com/docs/gpt-image-async.html)
- [Banana / Gemini 同步文档](https://zexapi.com/docs/banana-sync.html)

## 标准流程

1. 用户提出作图需求。
2. Codex 先读取相关产品页、案例页、规范页或模板页，补齐产品事实、所属店铺、平台规范和视觉要求。
3. Codex 生成清晰提示词，必要时说明尺寸和输出用途。
4. Codex 调用 `otuapi_image` 生成或改图。**无论使用 `gpt-image-*`、Gemini 还是 `nano_banana_*` 模型，都必须先读取产品页的实拍参考图，通过 `images` 参数传入 API 作为产品外观依据**，不得仅靠文字描述让模型想象产品形状和纹理。
5. 如果已有通过确认的首图或实拍母版，先抠出并锁定产品主体；A+、场景图和广告图不得整图重绘产品。
6. AI 只生成不含产品的背景或非产品元素，再将锁定产品通过分层合成放入场景。
7. API 原图、修改版本、抠图资产和总览图保存到 `raw/assets/generated/`。
8. Codex 将衍生图与产品母版并排检查：轮廓、比例、边缘、孔位、材质、图案和连接方式必须一致；只检查文字与数量不算通过。
9. 质检通过后，按交付尺寸和清晰命名把终版复制到 `output/imagegen/[编号-产品名]/`。该目录只保留可直接交付的最终图片。
10. Wiki 产品页和案例页引用 `raw/assets/generated/` 中的稳定资产，同时记录正式交付目录路径。
11. 更新对应 `wiki/cases/`、`wiki/products/`、`wiki/index.md` 和 `wiki/log.md`，再向用户提供生成资产目录和正式交付目录。

## 成本止损规则

> [!warning] 连续失败必须停
> 同一张图同一目标下，如果连续 2 次 API 结果都明显偏离产品实物、核心版式或用户明确要求，立即停止继续调用接口，先复盘失败原因并请用户确认替代方案。

- 明显偏离包括：产品外形漂移、图案结构错误、数量或排列错误、角度和构图脱离用户认可版本、抠图/拼版质量明显不具备交付价值。
- 失败稿只可保存在 `raw/assets/generated/` 作为过程记录，不得复制到 `output/imagegen/`，不得在产品页或案例页标为最终版。
- 停止后必须向用户说明：已尝试的模型或接口、失败点、为什么继续生成会浪费 token/API 额度、可行替代路径。
- 用户明确说“别生成了 / 停止 / 不要继续”时，立即停止所有外部接口调用和自动拼版处理。
- 对产品一致性要求高的任务，优先在第一次失败后改为人工 PS、固定母版分层合成或补拍实物，不应继续让模型整图重绘产品。

## 产品母版锁定规则

> [!important] 强制规则
> 已有用户确认首图、白底图或实拍图时，产品主体必须作为不可重绘资产处理。otuapi 可用于生成背景或进行产品外区域编辑，但不得以“参考图改图”的方式重新生成整个产品。

- 允许：整体缩放、旋转、透视放置、合理阴影和环境反光。
- 禁止：改变产品内部像素、重新生成轮廓、重画文字、改变边缘和孔位。
- 尺寸图、材质图、步骤图优先使用同一母版的局部裁切。
- 如果工具无法保持产品像素不变，停止生成并改用合成流程。
- 产品母版对照未通过时，不得进入正式交付目录。

## 双层目录职责

| 目录 | 保存内容 | 使用对象 |
|------|----------|----------|
| `raw/assets/generated/` | API 原图、修改版本、总览图、知识库嵌入图、历史成果 | Codex、Obsidian、复盘与再次修改 |
| `output/imagegen/[编号-产品名]/` | 质检通过、尺寸正确、命名清晰的终版图片 | 运营、美工、开发和正式交付 |

> [!important] 引用原则
> Wiki 不直接嵌入 `output/` 图片。交付目录可能因业务需要重新整理或重命名，知识库应继续引用 `raw/assets/generated/` 中的稳定文件。

## 参见

- [[wiki/workflows/Codex调用GPT作图工作流]]
- [[wiki/workflows/AI生图提示词模板]]
- [[wiki/templates/AI作图任务标准输入表]]
- [[wiki/cases/2026-11-25-Banana2.1-蛊真人接口测试]]

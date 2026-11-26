---
title: "同事接入 Codex 作图接口"
date: 2026-11-25
type: workflow
tags: [团队协作, 安装, Codex, MCP, ZexAPI]
---

# 同事接入 Codex 作图接口

## 交付范围

GitHub 仓库带作图 MCP 源码、依赖锁文件、安装脚本、只读连通性检查和真实生图案例。工具自动识别各自克隆位置，生成图片保存到该仓库的 `raw/assets/generated/`，不依赖 Q 的本机磁盘路径。

仓库不带密钥，也不是共享远程代理服务。公司 Key 由管理员通过私下渠道提供；每台电脑首次填入一次，之后可直接在 Codex 对话中调用。

## 首次安装

前提：Windows、Git、Node.js 20+ 和 Codex 已安装；网络可访问 npm 与 ZexAPI。

```powershell
git clone https://github.com/hwh19980203-hue/Meigong.git
Set-Location .\Meigong
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\otuapi-image-mcp\setup.ps1
```

已有仓库的同事从仓库目录运行最后一条命令即可。脚本使用 `npm ci --ignore-scripts` 按锁文件安装依赖；已有 node_modules 时可加 `-SkipInstall`，首次不要跳过。

输入 API Key 时不回显，不通过命令行参数传递。脚本将其写入当前用户 `<CODEX_HOME>/.env`，默认 `%USERPROFILE%\.codex\.env`；不要把 Key 写进聊天、截图、仓库或产品笔记。已有环境变量或该文件内的 Key 时可按 Enter 复用。进程环境中的 `OTUAPI_API_KEY` 优先于文件；更换文件里的 Key 后如仍用旧 Key，应清理旧环境变量再重启 Codex。

脚本只替换 `otuapi_image` 配置表，保留其他 Codex 配置和 MCP。配置改动前保存本机 `.bak` 备份；无需修改他人的磁盘路径。

## 安装后验证

脚本自动执行 `check_connection`，只访问 `/v1/models`，不提交生成任务、不测试全部型号的实际生成。

应看到：

- `api_base_url` 为 `https://api.zexapi.com`。
- `default_model` 为 `gpt-image-2.6`，`default_model_available` 为 true。
- `recommended_banana` 为 `nano-banana-2.1`，`recommended_banana_available` 为 true。
- `output_dir` 指向自己克隆的仓库。

重启 Codex，打开当前仓库，要求调用 `otuapi_image.check_connection`。工具应有 `check_connection`、`generate_image`、`edit_image`。

若仍只有旧工具或旧参数，退出并重开 Codex，以加载新 MCP 进程。只更新 Git 文件不会自动注册同事本机的 MCP。

## 日常调用

产品任务先读取产品页、实拍、所属店铺与母版，再调用生成或编辑；已有确认主体的场景图使用母版合成，不能整图重绘。连续两次明显偏离必须停止。

非产品测试示例：

> 用 nano-banana-2.1 生成一张东方山水概念插画；横版，不要文字，只生成一次。

不经聊天的本地任务可使用 `node tools/otuapi-image-mcp/run-image-task.mjs <task.json>`，格式为 `{ "name": "generate_image", "arguments": { "prompt": "...", "model": "nano-banana-2.1", "size": "1280x720" } }`。省略 `output_dir` 使用当前仓库；旧案例里的绝对路径属于当时机器，直接重放前应去掉这些路径。这个命令会真实提交生成任务，不是连通性检查。

## 更新与排障

- 更新：仓库目录 `git pull --ff-only`；安装脚本重新运行时可按 Enter 复用 Key，再重启 Codex。
- Node / npm 找不到：安装 Node.js 20+，重新开 PowerShell。
- 401 / 403：核对公司 Key、权限和进程内旧环境变量，不反复提交生图。
- 依赖缺失：重新运行安装脚本，不用 `-SkipInstall`。
- 安装成功但连通性失败：配置已经写入；处理 Key 或网络后，进入 `tools/otuapi-image-mcp` 运行 `npm run check`。
- 余额、配额与模型状态：以服务商账户为准，模型列表成功不等于所有生成可用。
- 公司限制脚本执行：由公司允许的终端运行上述一次性 `-ExecutionPolicy Bypass -File` 命令；不要永久改系统执行策略。

## 验证范围

维护者电脑已完成安装脚本对真实 Codex 配置的保留性验证、只读连接检查和本地模拟自动测试。已在带空格与中文名称的独立目录中通过全新 `npm ci`、3 项自动测试及隔离 Codex 配置安装，确认路径自动适配、重复安装不叠加配置、其他配置不变且密钥不进入配置表。同事实际电脑上的登录、网络和授权仍需首次安装自检确认。

## 参见

- [[wiki/workflows/Otuapi做图接口工作流]]
- [[wiki/cases/2026-11-25-Banana2.1-蛊真人接口测试]]

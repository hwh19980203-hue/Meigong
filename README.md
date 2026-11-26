# 黑伞美工知识库

产品知识、设计规范、作图流程与真实案例。入口：[知识库索引](wiki/index.md) · [作图接口说明](tools/otuapi-image-mcp/README.md)。

## 同事首次接入 Codex 作图

需要 Windows、Git、Node.js 20+（含 npm）、已安装的 Codex，以及自己的或公司分配的 ZexAPI Key。

在 PowerShell 中运行：

```powershell
git clone https://github.com/hwh19980203-hue/Meigong.git
Set-Location .\Meigong
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\otuapi-image-mcp\setup.ps1
```

脚本安装依赖，自动识别当前仓库路径，注册本机 `otuapi_image` MCP，并做一次**不生图的连通性检查**。按提示安全输入 Key；Key 只写入本机 `<CODEX_HOME>/.env`（默认 `%USERPROFILE%\.codex\.env`），不会写进仓库。已有本机 Key 可直接按 Enter 复用。修改 Codex 配置前会自动备份，保留其他配置和 MCP。

完成后重启 Codex，打开刚克隆的 Meigong 文件夹。可以直接说：

> 调用 otuapi_image 的 check_connection，检查作图接口和可用模型，不生成图片。

> 使用 Banana 2.1，为产品 786 按实拍和已确认母版制作一张场景图，先读取产品页和实拍图。

> 用 nano-banana-2.1 生成一张非产品概念测试图，内容为……

当前默认 GPT：`gpt-image-2.6`；Banana 推荐：`nano-banana-2.1`。产品作图仍须遵守 [AGENTS.md](AGENTS.md) 中的实拍参考、母版锁定与两轮失败止损规则。

**库里不包含 API Key。** 公司统一账户也需由管理员私下提供 Key，并在每台电脑完成首次配置；后续日常作图无需再手工拼接口请求。`check_connection` 只读，`generate_image` / `edit_image` 会提交实际生成任务。

## 后续更新

在仓库目录执行 `git pull --ff-only`。代码与说明会更新；如果配置要求有变化，再运行上面的安装命令（Key 输入处按 Enter 复用），然后重启 Codex。不要覆盖同事尚未提交的文件。

## 最近验证

- 新基址：`https://api.zexapi.com`。
- 已用现有密钥验证模型列表，并完成一次 Banana 2.1 真实生图。
- [蛊真人场景测试记录与图片](wiki/cases/2026-11-25-Banana2.1-蛊真人接口测试.md)。
- 原图和调用记录在 `raw/assets/generated/`；本机 `output/` 是交付目录，不上传 GitHub。
- 同事接入细节与排障见 [同事安装与调用](wiki/workflows/同事接入Codex作图接口.md)。

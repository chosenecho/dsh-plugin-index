# 一起试试 · Try Together

「一起试试」是一组面向 DeepSeek Harness 的独立插件，覆盖写作、阅读、绘画、长期记忆、语音输入与需求澄清。每个插件可单独安装、升级和卸载。

当前六款插件的最新版本支持 DeepSeek Harness `0.3.0-rc.1` 至 `0.3.0-rc.5`。历史版本的兼容范围见 [index.json](index.json) 中各版本的 `engines.dsh`。

## 在 DeepSeek Harness 中添加

1. 在设置的 Experimental plugins 中启用 Custom plugin indexes。
2. 打开 Plugins → Discover → Add index source。
3. 添加 https://chosenecho.github.io/dsh-plugin-index/index.json。
4. 在插件发现页选择需要的插件并确认安装。

插件安装后以 Harness 权限运行，请只安装你信任的来源。

## 插件矩阵

![系列早期图标原稿](icons/source.png)

写作、阅读与绘画使用原稿下排的配色。一起听写使用内嵌的波形图标。

| 插件 | 方向 | 仓库 |
| --- | --- | --- |
| 一起说清 · Clarify Together | 发送前逐题补全请求，更新后可恢复原稿。 | [dsh-clarify](https://github.com/ChosenEcho/dsh-clarify) |
| 一起写作 · Write Together | 请 AI 起草文章，或选中一段让它润色。你可以直接编辑正文，也能单独撤销 AI 的修改。 | [write-together](https://github.com/ChosenEcho/write-together) |
| 一起阅读 · Read Together | 与 AI 一起读 PDF。选中原文就能引用、提问或翻译，读到重要的地方可以加书签。 | [read-together](https://github.com/ChosenEcho/read-together) |
| 一起画画 | 绘画与图形编辑 | [draw-together](https://github.com/ChosenEcho/draw-together) |
| 长期记忆 | 在对话中维护本地记忆，支持查看和恢复 | [memory-together](https://github.com/ChosenEcho/memory-together) |
| 一起听写 · Dictate Together | Windows x64 本机实时听写，停止后由当前模型整理，可恢复原文。 | [dsh-local-dictation](https://github.com/ChosenEcho/dsh-local-dictation) |

各插件保持独立仓库和发布周期。本仓库提供系列介绍、官方格式的 index.json 和索引发布配置。

## 一起写作升级

从 0.5.0 起，一起写作使用新包名 `dsh-writing-together`。请先把未完成的文稿保存为 Markdown 或 TXT 文件，备份工作区和配置。停用并移除 `dsh-writing`，安装不带「旧版」标记的「一起写作」，再完整重启 Harness。旧包不会自动切换，请勿同时启用两个包。

## 一起阅读升级

从 0.4.0 起，一起阅读使用新包名 `dsh-reading-together`。旧包 `dsh-reading` 不会自动切换。请备份配置，停用并移除旧包，再安装新版并重启 Harness。保留工作区里的 PDF 和 `.dsh-reading-bookmarks.json` 即可沿用书签。

## 输入插件升级

一起说清 2.0.0 使用 `dsh-clarify-together`，旧包为 `dsh-clarify`。一起听写 0.3.0 使用 `dsh-voice-input-together`，旧包为 `dsh-local-dictation`。请先备份配置和听写模型，再停用并移除对应旧包，重启 DSH 后安装新包。请勿并装。

## 自动同步

GitHub Actions 每小时第 17、47 分钟检查已收录仓库的 main 分支。发布时将完整产物与更高的正式版号一起推送，工作流会读取 package.json，核对名称、版本与 Harness 兼容声明，保留历史并固定新版本的完整提交 SHA。同版本、降级和预发布版本会跳过。新插件需先手动登记一次。

需要立即同步时，在 Actions → Sync plugin index 中选择 Run workflow。GitHub 定时任务可能延迟，公开仓库长时间无活动时可能需要重新启用。同步只更新目录，已安装插件由用户决定何时升级。

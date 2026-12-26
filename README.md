# 一起试试 · DSH 插件索引

这里维护 DeepSeek Harness 的插件安装来源。收录范围见本仓 [index.json](index.json)，正式系列成员见[一起试试](https://github.com/ChosenEcho/try-together)。各插件可以独立安装、升级和卸载。

[安装、升级与卸载](https://github.com/ChosenEcho/try-together/blob/main/document/install.md) · [数据与隐私](https://github.com/ChosenEcho/try-together/blob/main/document/privacy.md) · [常见问题](https://github.com/ChosenEcho/try-together/blob/main/document/faq.md) · [反馈问题](https://github.com/ChosenEcho/try-together/issues/new/choose)

## 在 DeepSeek Harness 中添加

1. 在「设置 → 实验性插件」中启用「自定义插件索引」。
2. 打开「插件 → 发现 → 添加索引源」，粘贴下方地址并添加。
3. 搜索需要的插件，确认来源、包名和兼容范围，安装并启用。保存当前工作后完整重启 DSH。

```text
https://chosenecho.github.io/dsh-plugin-index/index.json
```

插件安装后以 Harness 权限运行，请只安装你信任的来源。

## 插件与源码仓

六个插件可以独立安装。一起听写仅支持 Windows x64 Desktop，首次下载语音模型约 615 MB。

| 插件 | 方向 | 仓库 |
| --- | --- | --- |
| 一起写作 · Write Together | 请 AI 起草文章，或选中一段让它润色。你可以直接编辑正文，也能单独撤销 AI 的修改。 | [write-together](https://github.com/ChosenEcho/write-together) |
| 一起阅读 · Read Together | 与 AI 一起读 PDF。选中原文就能引用、提问或翻译，读到重要的地方可以加书签。 | [read-together](https://github.com/ChosenEcho/read-together) |
| 一起画画 · Draw Together | 与 AI 一起画图、修改图形，把想法变成可编辑的作品。 | [draw-together](https://github.com/ChosenEcho/draw-together) |
| 一起记忆 · Memory Together | 让 AI 在日常对话中整理长期记忆，随时查看、管理或恢复。 | [memory-together](https://github.com/ChosenEcho/memory-together) |
| 一起说清 · Clarify Together | 发送前逐题补全请求，更新后可恢复原稿。 | [dsh-clarify](https://github.com/ChosenEcho/dsh-clarify) |
| 一起听写 · Dictate Together | Windows x64 本机实时听写，停止后由当前模型整理，可恢复原文。 | [dsh-local-dictation](https://github.com/ChosenEcho/dsh-local-dictation) |

索引中每个插件只保留最新正式版。核对安装来源时，查看 [index.json](index.json) 中的包名、`versions[0].version` 和 `versions[0].source.commit`。当前插件源码支持 DeepSeek Harness `0.3.0-rc.1` 至 `0.3.0-rc.5`。已发布包的兼容范围以各条目的 `versions[0].engines.dsh` 为准。

## 从旧包迁移

Harness 按包名识别更新。索引移除旧条目后，已安装的旧包仍在本机，需要手动迁移。

| 插件 | 旧包 | 当前安装包 |
| --- | --- | --- |
| 一起写作 | `dsh-writing` | `dsh-writing-together` |
| 一起阅读 | `dsh-reading` | `dsh-reading-together` |
| 一起画画 | `dsh-drawing` | `dsh-drawing-together` |
| 一起说清 | `dsh-clarify` | `dsh-clarify-together` |
| 一起听写 | `dsh-local-dictation` | `dsh-voice-input-together` |

在发现页确认新包可用，保存文稿和画布，备份配置和工作区。听写的模型若在插件目录中，先将整个模型目录复制到插件以外的位置。停用并移除对应旧包，重启 Harness 后安装新包，核对文稿、书签、画布与模型。请勿同时启用新旧包。历史版本和标签保留在各插件的 GitHub Releases 中。

一起记忆与旧 `dsh-explore-together` 分开存储。先停用 Explore，保留原数据。一起记忆不会自动迁移其内容。

## 自动同步

GitHub Actions 每小时第 17、47 分钟定时检查六个仓库。需要立即同步时，在 Actions → Sync plugin index 中选择 Run workflow。GitHub 定时调度可能延迟。同步只更新目录，已安装插件由用户决定何时升级。

- [登记表](registry.json)指定六个有效包名、来源仓库和已经替换的旧包。以后更名时，同步更新系列目录、独立包名名单、登记表和迁移说明，发布新包后执行同步，检查新条目后移除旧包入口。
- [独立校验](release_checks.py)要求正式包名与系列公开目录中的仓库配对一致。每个 Release 只允许一个同名同版本的 `.tgz`，核对 GitHub 资产 SHA-256 及归档中的包名、版本和 DSH 兼容范围。校验时不运行包内代码。正式发布前请先向草稿上传完整资产。
- [同步脚本](sync.py)读取各仓库已公开的正式 Release，按主、次、修订版本号数值选择最高版本。接受 `v1.2.3` 或 `1.2.3`，跳过草稿和预发布。只推送 main 或标签不会触发上架。
- 正式版标签解析到完整提交 SHA，读取该提交的 `package.json` 核对包名、版本和 DSH 兼容声明。每个仓库保留一个条目，每个条目只保留一个版本。新版本使用发行时间，同版保留已收录的时间。
- 任何仓库查询失败、同版标签移向不同提交、版本倒退或元数据冲突时停止同步，保留原索引。同步工作流在提交前运行解析校验。main 推送和 PR 还会在线核对正式发行记录。

## 本地校验

在独立副本的仓库根目录运行。索引仓没有自己的 `package.json`，请显式指定安装目录。

```sh
python -B -m unittest discover
npm install --prefix . --no-save --ignore-scripts @deepseek-ai/dsh-plugin-market-index@0.3.0-rc.3
node validate.mjs
```

使用已登录的 GitHub CLI 运行 `python -B sync.py --check`，只读核对六个正式版。运行 `python -B sync.py` 才会更新文件。复核 `git diff -- index.json` 并重新执行解析检查。

发布后下载[公开索引](https://chosenecho.github.io/dsh-plugin-index/index.json)，用 `node validate.mjs 下载文件路径` 校验两种安装来源，逐项比对公开版本和来源提交。

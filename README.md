# 一起试试 · Together With Me

「一起试试」是一组面向 DeepSeek Harness 的独立插件，覆盖写作、阅读、绘画、探索与 PDF 文档发现。每个插件可单独安装、升级和卸载。

## 在 DeepSeek Harness 中添加

1. 在设置的 Experimental plugins 中启用 Custom plugin indexes。
2. 打开 Plugins → Discover → Add index source。
3. 添加 https://chosenecho.github.io/dsh-plugin-index/index.json。
4. 在插件发现页选择需要的插件并确认安装。

插件安装后以 Harness 权限运行，请只安装你信任的来源。

## 插件矩阵

| 插件 | 方向 | 仓库 |
| --- | --- | --- |
| 一起写作 | 写作与编辑 | [dsh-writing](https://github.com/ChosenEcho/dsh-writing) |
| 一起阅读 | 阅读与讨论 | [dsh-reading](https://github.com/ChosenEcho/dsh-reading) |
| 一起画画 | 绘画与图形编辑 | [dsh-drawing](https://github.com/ChosenEcho/dsh-drawing) |
| PDF 入口索引 | PDF 文档发现 | [dsh-pdf-index](https://github.com/ChosenEcho/dsh-pdf-index) |
| 一起探索 | 个人记忆、活动引导与接续 | [dsh-explore](https://github.com/ChosenEcho/dsh-explore) |

各插件保持独立仓库和发布周期。本仓库提供系列介绍、官方格式的 index.json 和索引发布配置。

索引固定到插件版本对应的完整 Git 提交 SHA。维护者更新时核对版本、Release、提交 SHA 和 Harness 兼容声明。Harness 校验索引结构，但不会替索引作者核实插件声明。

## Release metadata note

The v0.1.1 tag currently present in dsh-drawing points to package metadata that still declares version 0.1.0. To keep the index version consistent with the package, this index currently offers 0.1.0 at its matching tag. This is why the index pins dsh-drawing v0.1.0 at the matching commit.

## Icon assets

The index references the SVG icon in each plugin repository. Matching copies in icons/ are retained for visual review and historical comparison. All five icons use transparent backgrounds and the same fixed color palette across light and dark themes.


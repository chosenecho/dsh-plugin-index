# 一起试试 · Try Together

「一起试试」是一组面向 DeepSeek Harness 的独立插件，覆盖写作、阅读、绘画、探索与 PDF 文档发现。每个插件可单独安装、升级和卸载。

## 在 DeepSeek Harness 中添加

1. 在设置的 Experimental plugins 中启用 Custom plugin indexes。
2. 打开 Plugins → Discover → Add index source。
3. 添加 https://chosenecho.github.io/dsh-plugin-index/index.json。
4. 在插件发现页选择需要的插件并确认安装。

插件安装后以 Harness 权限运行，请只安装你信任的来源。

## 插件矩阵

![一起写作、一起阅读、一起画画、一起查找和一起探索的图标原稿](icons/source.png)

五个插件共用原稿下排的配色。索引读取各仓库的透明 PNG，深浅主题使用同一份文件。

| 插件 | 方向 | 仓库 |
| --- | --- | --- |
| 一起写作 | 写作与编辑 | [write-together](https://github.com/ChosenEcho/write-together) |
| 一起阅读 | 阅读与讨论 | [read-together](https://github.com/ChosenEcho/read-together) |
| 一起画画 | 绘画与图形编辑 | [draw-together](https://github.com/ChosenEcho/draw-together) |
| 一起查找 | PDF 文档发现 | [search-together](https://github.com/ChosenEcho/search-together) |
| 一起探索 | 提供「一起试试 · Try Together」预设、个人记忆与活动接续 | [explore-together](https://github.com/ChosenEcho/explore-together) |

各插件保持独立仓库和发布周期。本仓库提供系列介绍、官方格式的 index.json 和索引发布配置。

## 自动同步

GitHub Actions 每小时第 17、47 分钟检查已收录仓库的 main 分支。发布时将完整产物与更高的正式版号一起推送，工作流会读取 package.json，核对名称、版本与 Harness 兼容声明，保留历史并固定新版本的完整提交 SHA。同版本、降级和预发布版本会跳过。新插件需先手动登记一次。

需要立即同步时，在 Actions → Sync plugin index 中选择 Run workflow。GitHub 定时任务可能延迟，公开仓库长时间无活动时可能需要重新启用。同步只更新目录，已安装插件由用户决定何时升级。

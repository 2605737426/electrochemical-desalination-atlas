# 电化学去离子与脱盐知识图谱

打开 index.html 即可阅读基础版本。公开网页由 GitHub Pages 提供，读者只需收藏 Settings → Pages 中的正式链接。下载的文件保留下载时的内容。

## 首次发布

1. 使用自己的 GitHub 账号创建空的公开仓库，例如 electrochemical-desalination-atlas，默认分支 main。公开仓库中的所有源码和提交记录均可见，请勿上传私有文件。
2. 将本包解压，把 index.html、refresh.py、validate.mjs 与 README.md 放在仓库根目录。在 Settings → Pages → Build and deployment 将 Source 设为 GitHub Actions。
3. 保留 .github/workflows/pages.yml 的目录结构。若用 GitHub 网页上传，使用 Add file → Create new file，以 .github/workflows/pages.yml 为文件名，复制同名文件的全部内容并提交至 main。仅上传 ZIP 或将 pages.yml 放在仓库根目录无法触发工作流。
4. 在 Actions → Publish desalination atlas 查看 build 和 deploy。如首次提交时尚未设置 Pages，可完成设置后点击 Run workflow。该流程使用默认的 github.io 地址，不需要个人令牌。
5. 打开 Pages 正式地址确认显示“新文献待核对”。依次检查 01 章正文、NaCl 检索、专利和 CSV 导出。新链接可以独立分享。原网址不会自动跳转。

## 维护

每周五北京时间 11 时 17 分计划运行，实际启动可能延迟。GitHub 可能在公开仓库连续 60 天无活动时停用定时工作流，届时检查 Actions 并重新启用。主分支提交和手动运行也可以触发。工作流仅发布 dist 目录，不写回仓库。要永久保存某次线上更新，请把当期页面另存为完整 HTML 源文件并保留知识数据备份。

构建读取本仓库基础数据和上次 Pages 页面中的知识库，尝试从原公开站点读取版本日期及版号更新、来源和章节未缩减的数据。仅接收数据，保留本仓库的脚本和样式。原站不可读时沿用可用版本。若原站长期无法访问，请在仓库 index.html 的 knowledge-data 中更新正文、引文与 monitor.checked、monitor.edition（版号必须递增）。不可混入个人数据。正文发布前应人工核查论文、专利、图件许可与归属。

独立检索通过 Crossref 查询近 90 天的期刊题录。七组关键词，每组至多 60 条，按 DOI 与题名初筛去重，最多显示 100 条。仅展示待核对题录，不自动采信实验结论。专利和正式知识点依赖原站的公开版更新或维护者提交。检索失败会标注状态。构建检测到已有页面数据损坏或校验失败时停止部署。首发前若已存在其他网页，请使用新的空仓库。

- [GitHub Pages 工作流](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [GitHub 定时任务说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
- [Crossref 元数据检索](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)

原文图片版权归原作者或出版方，许可和链接见图件下方。

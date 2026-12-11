# 论文在线审阅与快速迭代

## 首次启用（PR #3 合并后）

1. 仓库 Settings → Pages → Build and deployment → Source，选择 GitHub Actions。仓库当前公开；站点同样公开，无访问控制。不要提交不适合公开的论文、图源、数据或专利材料；noindex/robots.txt 不是隐私保护。
2. Actions → Thesis review Pages → Run workflow，选择 main；或等待一次 Thesis CI / Thesis quick preview 完成触发。首次部署后访问 https://wangyh775.github.io/dalunwen/ 。实际地址以部署日志为准。
3. 若 github-pages 环境有部署分支限制，允许 main；不要允许 PR 直接部署。若 Pages 未启用，部署任务自动跳过，原 preview 分支链接仍有效。

## 日常使用

- 固定 PR 地址：`?v=pr-3`（将 3 换为 PR 编号），模式参数 `mode=auto|full|quick|diff|compare|previous|incremental`。
- Draft PR 的每次提交同时触发轻量 Quick Preview 和完整 Thesis CI；两个任务独立运行、分别取消旧提交。快速通道只编译全文并检查最终日志和 PDF 文件；不会运行完整门禁、测试、审计或 Diff。**Thesis build gate 每次仍运行**，不把快速成功当作合并凭据。完整通过后自动优先显示完整同提交版本。准备合并时 Ready for review；完整 CI 仍执行。
- PR 微调始终复用同一个分支及 PR；新提交到达后网站每 30 秒检测版本索引，阅读位置和缩放按版本/模式保存。公开 GitHub API 尽力显示当前构建状态（90 秒节流），可能受匿名限频；请以 PR Checks/Actions 为准。若构建失败或未发布，保留上次成功 PDF 并标注旧版。静态网站不是实时 LaTeX 编辑器，部署和 CDN 刷新有延迟。
- 双栏：PR 基线使用该次 PR base SHA 独立编译的 PDF，不替换为最新 main。Diff 是相同基线的 latexdiff 标记版。上次完整预览双栏/增量 Diff 使用上次成功的完整构建源提交；不是每次 quick 预览。若旧源提交不可取回，仅保留上次 PDF，不伪造增量 Diff。首次构建不存在历史时，对应模式保持可见但禁用，悬停可查看原因。
- PDF.js 原生搜索、缩放、书签、下载与全屏；站点提供基于 PDF 书签的章节跳转（右侧/当前）。桌面双栏可拖动分割线，支持键盘左右调整、双击等宽；窄屏上下排列。可选同步页码及缩放，不是语义对齐或像素级同步滚动；分页不同时按目标 PDF 页数限幅。
- main 与 v* 里程碑从 preview 分支读取。站点打包同仓库开放 PR，以及最近最多 10 个具有完整 PDF 的已合并 PR（历史部分受 600 MiB 总打包预算约束；优先 main、开放 PR 和里程碑）。已合并记录显示合并前最后成功预览，不等同于合并提交；未合并关闭的 PR 不展示。未合并关闭 PR 后可手动运行 Pages 工作流刷新。Git 历史与旧 preview 文件仍在，不自动删除。
- 完整报告和日志留在 Actions artifact（30 天）；快速 artifact 7 天。PDF 目录按 PR/模式独立发布，校验提交身份及 PDF 头，普通快进推送。Pages 软限制 800 MiB，超限失败而非静默丢弃里程碑。

## 安全与验证

Thesis review Pages 只执行默认 main 的受信任站点构建脚本，不执行 PR 代码或触发工作流产物。preview checkout 只作为数据，复制固定 PDF 名称，拒绝符号链接、非法路径、错误元数据、过大或非 PDF 文件；不复制报告 HTML/Markdown、脚本和日志。仅 deploy job 持有 pages:write / id-token:write；公开状态部署前重新确认。PDF.js 使用官方 generic viewer 发行包，固定版本与 SHA-256（site/pdfjs-lock.json），同源托管，保留发行包许可证。网页通过 textContent 展示 PR 标题，不插入 HTML。外部 fork 不自动发布。

测试：现有门禁执行 Python 回归测试及 JS 语法检查；网站源发生变化时，用真实 PDF.js 及 Chrome 验证双栏、目录、修订版、阅读位置恢复、移动端布局。真正 Pages 部署必须等工作流进入 main 并启用 Pages 后验收。

## 仍可后续优化

单章节独立编译（需处理跨章节引用、编号、目录）、TeX Live 环境缓存及性能基准、任意 Tag 与当前版本的按需 latexdiff、每次 quick 的历史/增量标记尚不在本阶段实现。快速与完整编译并行会增加 CI 计算量；先以实测耗时衡量，再优化缓存和复用。里程碑可以在站点中独立阅读，尚未实现任意两版双栏配对。

## 工作台操作

左侧按稳定版、进行中的 PR、已合并 PR、里程碑分类，可搜索标题或编号；顶部始终显示正文、完整版、快速版、Diff、基线双栏、上次双栏、增量 Diff 标签。灰色标签表示该版本无对应产物。工作区自动占据剩余视口，折叠侧栏、沉浸（退出按钮或 Esc）、浏览器全屏均可用；主题只控制外层工作台，PDF.js 内部主题由阅读器自身决定。阅读位置、模式、最近版本、分栏比例、同步开关和侧栏状态保存在浏览器本地。默认移动端收起侧栏。页面仅为审阅器，不提供在线 LaTeX 编辑或保存 PDF 批注至 GitHub。

## 加载失败与恢复

工作台的 HTML、JS、CSS 使用内容哈希发布，版本索引包含同一前端 release ID。若浏览器缓存的页面与新部署索引不一致，明确提示重新加载；索引请求有 12 秒超时，初始化有 30 秒兜底提示。失败时保留已打开的 PDF 或显示直达 GitHub/main PDF、部署日志和带缓存破坏参数的重载入口。遇到旧页面卡住可先 Ctrl+Shift+R；不需要重新编译论文。版本号用于定位线上与本地差异。新部署后另行检查公开站点真实索引和 PDF.js 渲染，而非仅检查部署任务返回成功。

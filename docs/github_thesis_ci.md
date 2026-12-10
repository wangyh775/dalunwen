# 论文云端构建与私有预览

## 日常使用

向 main 提交 PR 后，Thesis CI 自动运行。通过 PR 的 Checks / Actions 查看日志；自动评论提供完整 PDF、可用时的 latexdiff PDF，以及 30 天下载包。main 合并后更新 preview 分支的 main/thesis.pdf。推送 v* 标签（例如 v0.9.0）后，将对应 PDF 长期归档在 preview 的 tags/<标签>/thesis.pdf。也可以手动运行 Actions。PR 使用 GitHub 生成的合并测试提交，确保预览对应合并后的内容。

- 最新合并版：https://github.com/wangyh775/dalunwen/blob/preview/main/thesis.pdf
- PR 预览：preview 分支 pr/<PR 编号>/thesis.pdf，报告中的链接固定到发布提交，便于复核。
- 修订版：thesis-diff.pdf，使用 PR 基线与合并测试提交的 LaTeX 展开文件生成。复杂宏、图表和引用变动可能令 latexdiff 无法编译；失败不会阻止完整论文审阅，但会记录日志。
- 构建包：完整 PDF、成功生成的修订版、构建报告、门禁 JSON、日志及 PDF 审计（如生成）。
- 不使用公开 Pages 或外部存储。仓库必须保持 private；发布前再次检查。只有同仓库 PR 才允许发布或评论，编译任务只有只读权限。
- preview 分支只保存构建产物，不是正文来源；请勿在其中写作。发布用普通推送并重试并发冲突。30 天针对 Actions artifacts；preview 的历史与标签归档并不自动删除。历史会增加仓库体积，必要时另行制定清理策略，禁止擅自改写历史。

## 首次启用必做：合并门禁

工作流可以报告失败，但无法自行使分支保护生效。仓库管理员在 Settings → Rules → Rulesets（或 Branches → Add branch protection rule）为 main 配置：

1. Require a pull request before merging。
2. Require status checks to pass：选取实际首次运行显示的 **Thesis build gate**（工作流 Thesis CI）。
3. 推荐要求分支与 main 同步，并限制绕过规则；不要把可选的 latexdiff 状态单独设为必需。
4. 确认仓库的 Actions 允许工作流运行及向 preview 推送、PR 评论；如果组织策略禁止写入，仍可查看 Actions 下载包。
5. 私有仓库的分支保护/规则集可用性取决于 GitHub 套餐和管理员权限。若无法配置，需人工拒绝失败的 PR，不能宣称强制门禁已启用。

## 编译策略

云端调用现有 Python 门禁（SSOT、引用、latexmk、最终日志）和单元测试，避免 Windows 专属的绝对路径。PDF 审计作为构建步骤，结构检查不是人工排版审阅。云端 Linux 缺少 Times New Roman 时使用 TeX Gyre Termes，CTeX 默认选择 Linux 中文字体；学校正式稿继续在具有授权宋体和 Times New Roman 的本地环境编译。七处原有显式 PDF 插图改为不带扩展名，优先使用 PDF，否则采用已有 PNG。没有将位图包装成矢量图，也不修改实验数据。

本地流程保持不变，见 docs/build_hook.md。仓库未配置 GitHub Pages，且不应将私有论文公开部署。

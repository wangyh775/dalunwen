# 论文云端构建与在线预览

## 日常使用

向 main 提交 PR 后，Thesis CI 自动运行。通过 PR 的 Checks / Actions 查看日志；自动评论提供完整 PDF、可用时的 latexdiff PDF，以及 30 天下载包。main 合并后更新 preview 分支的 main/thesis.pdf。推送简单的 v* 标签（例如 v0.9.0，不含斜杠）后，将对应 PDF 长期归档在 preview 的 tags/<标签>/thesis.pdf。也可以手动运行 Actions。PR 使用 GitHub 生成的合并测试提交，确保预览对应合并后的内容。

- 最新合并版：https://github.com/wangyh775/dalunwen/blob/preview/main/thesis.pdf
- PR 预览：preview 分支 pr/<PR 编号>/thesis.pdf，报告中的链接固定到发布提交，便于复核。
- 修订版：thesis-diff.pdf，使用 PR 基线与合并测试提交的 LaTeX 展开文件生成。先用 UNDERLINE 下划线/删除线样式，失败再用 CFONT 字体颜色样式；保留两次日志及 diff-status.json，明确最终样式。图像文件的像素变化不做标记，旧图删除、复杂公式、宏、引文仍可能导致失败；失败不会阻止完整版审阅，且绝不以普通 PDF 冒充修订版。
- 构建包：完整 PDF、成功生成的修订版、构建报告、门禁 JSON、日志及 PDF 审计（如生成）。
- Pages 作为可选的独立部署通道（公开仓库且管理员启用时），不向其他外部服务上传。支持 public 和 private；可见性跟随仓库，公开仓库的源码、PDF、历史、日志及构建产物可能被外部访问。发布期间仓库可见性变化时停止发布。仅同仓库 PR 可发布或评论；fork PR 只在 GitHub 托管环境执行只读构建，不给发布任务写权限，不使用 pull_request_target。写权限任务不 checkout 或执行论文代码，仅复制 PDF、报告。Actions 固定至提交 SHA。
- preview 分支只保存构建产物，不是正文来源；请勿在其中写作。发布用普通推送并重试并发冲突，PR 的 head/base、main、标签在每次尝试和实际推送前检查是否仍匹配；过时任务跳过。每个目录记录 source-commit.txt，标签归档不得覆盖不同源提交（同一标签重跑保留原 PDF）。该机制不是跨 API 原子事务，极短竞态仍可能出现，后续构建刷新 PR/main。30 天针对 Actions artifacts；preview 的历史与标签归档并不自动删除。历史会增加仓库体积，必要时另行制定清理策略，禁止擅自改写历史。

## 首次启用必做：合并门禁

工作流可以报告失败，但无法自行使分支保护生效。仓库管理员在 Settings → Rules → Rulesets（或 Branches → Add branch protection rule）为 main 配置：

1. Require a pull request before merging。
2. Require status checks to pass：选取实际首次运行显示的 **Thesis build gate**（工作流 Thesis CI）。
3. 推荐要求分支与 main 同步，并限制绕过规则；不要把可选的 latexdiff 状态单独设为必需。
4. 确认仓库的 Actions 允许工作流运行及向 preview 推送、PR 评论；如果组织策略禁止写入，仍可查看 Actions 下载包。
5. 私有仓库的分支保护/规则集可用性取决于 GitHub 套餐和管理员权限。若无法配置，需人工拒绝失败的 PR，不能宣称强制门禁已启用。

## 编译策略

云端调用现有 Python 门禁（SSOT、引用、latexmk、最终日志）和单元测试，避免 Windows 专属的绝对路径。PDF 审计作为构建步骤，结构检查不是人工排版审阅。云端固定 preview 模式：TeX Gyre Termes + CTeX Fandol；本地默认相同模式。正式 release 需本地合法安装的 Times New Roman 与指定中文字体。七处原有显式 PDF 插图改为不带扩展名，优先使用 PDF，否则采用已有 PNG。没有将位图包装成矢量图，也不修改实验数据。

本地流程保持不变，见 docs/build_hook.md。新增 texlive-plain-generic（提供 ulem.sty），UTF-8 显式编码、两种修订样式和中文多文件真实编译冒烟测试，以及工作流权限、固定 SHA、保留期限和 Bash 语法回归检查。发布集成测试使用临时本地 Git 裸仓库与模拟 gh，覆盖公开/私有 PR、过时跳过、旧修订版清理、main 发布、附注标签归档及移动标签拒绝；不向实际 GitHub 推送。最终仍需人工审读 PDF。Pages 由管理员按在线审阅说明显式启用。

仓库跟踪检查、字面图完整性及字体登记已纳入统一门禁；CI 使用 `--require-tracked-assets`。详见 [仓库治理规范](repository_standards.md) 和 [统一样式](../style/README.md)。

## 在线审阅与快速预览

新增独立 Quick Preview 与 Pages 部署，完整门禁仍对每次 PR 提交执行。配置、部署、版本索引、基线/增量对照、限制和首次启用步骤见 [论文在线审阅](online_review.md)。仓库保持公开时可启用 Pages；未启用时不部署，原 preview 分支继续可用。

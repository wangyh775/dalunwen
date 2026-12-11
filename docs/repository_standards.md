# 仓库治理与本地/云端写作规范

## 文件生命周期

| 位置 | Git 策略 |
|---|---|
| latex/ 正文、bib、SSOT 宏、fig/ 入稿资源 | 跟踪，包括正式矢量 PDF |
| style/ 样式、授权清单、学校模板 | 跟踪；授权商业字体只在本地安装 |
| Figure/ 正式图源、不可重建的生成图和必要记录 | 跟踪，经公开审查；不忽略 generated/、cad/ 整个目录 |
| Figure/**/bak/、temp/、cache/、latex/build/ | 不跟踪；仅本地备份、中间产物 |
| data/ 原始实验数据、SSOT、正式结果 | 保留，不覆盖或批量删除 |
| data/cache/、data/processed/ | 仅放确认可复现的缓存/派生物，默认忽略；唯一实验依据不得放入 |
| literature/PDF/ | 本地文献原文，不上传无再分发权的文献 |
| openspec/、AI 会话、个人配置 | 不跟踪；停止使用 OpenSpec |
| scripts/ | 可复用科研与构建工具；一次性脚本放 temp/ |

禁止全局忽略 PDF、CSV、图源或 Word 模板。仅对确认的输出目录与中间扩展名忽略；若实验原始日志需要纳入，先调整路径/规则并说明。对不可重建资产优先保留原件、授权及来源；公开仓库不自动获得第三方内容再分发权。

## 提交规则

1. 修改前检查 git status、当前分支和已有用户改动；从最新 main 创建独立任务分支，同一任务反复提交到同一个 PR。
2. 章节规划使用常驻 Issue；阶段性 PR 引用 Issue 编号（不使用自动关闭关键字），合并后新任务新建分支。停止使用 OpenSpec。
3. 按路径选择 git add，不使用无审查的 git add -A / git clean -fdx；检查 git diff --cached --stat 和具体差异。图源先做本地时间戳备份或确认 Git 可恢复点，不把备份提交。
4. 全新 checkout 应包含全部论文构建依赖。图源与入稿图可以并存；不因 SHA 相同自动删文件。现有未引用图、分析结果和模板先保留，确认用途、来源与复现脚本后单独清理。
5. 本地先运行统一构建入口；未暂存的新图会被提示，提交前应暂存入稿资源并执行严格检查。CI 对已跟踪忽略文件、未经登记的字体二进制、缺失/未跟踪的字面图路径阻断。动态宏路径由实际编译验证。
6. 不擅自改变正文研究结论、原始数据、个人设置和其他分支，不重写历史；公开仓库新增素材需先审查隐私、专利/论文公开限制和许可证。

## 本次清理

删除历史 OpenSpec 文件及 8 个既有备份、2 个 LaTeX 中间产物；历史可从本 PR 基线 Git 提交恢复，不修改或清理原始实验数据，不迁移旧图源。注意：本地尚未提交的文件不在云端核查范围内，合并前本地若修改这些删除路径，请先备份。重复的正式图片与 FFT 分析结果暂不删除。现有缺失矢量 PDF 的 PNG 回退保留，原始 PDF 可在确认后单独提交到 latex/fig/。

## 检查命令

```bash
python scripts/quality-checks/check_repository.py --require-tracked-assets
python scripts/quality-checks/thesis_build_gate.py --mode preview --require-tracked-assets
git status --short
git diff --cached --stat
```

检查器只读索引和工作树；不删除、重绘或替代文件。许可证登记不代表法律授权已验证，最终排版与学术事实仍须人工审查。

## Zotero 文献库

`latex/references.bib` 是用户本地 Zotero 的正式导出文件，必须跟踪；不得创建第二份正式 bib 或在云端直接改写、批量重排其元数据/引用键。新增文献先核实 DOI 等元数据，记录待导入事项，用户在 Zotero 导入、确认引用键、重新导出并提交同一 PR。自动导出前同步任务分支，核对 Git diff。Zotero 数据库、附件和文献 PDF 不纳入公开仓库。导出含本地附件路径或私密笔记时先核查设置及差异。

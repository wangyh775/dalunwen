## 1. 前置检查与备份

- [x] 1.1 确认 `latex/` 在外层 index 中的 submodule 状态：运行 `git ls-files --stage -- latex` 验证 mode 为 160000
- [x] 1.2 导出内层仓库完整历史：`git -C latex log --all --oneline --graph > temp/latex_submodule_history.txt`
- [x] 1.3 导出内层仓库详细历史（含 diff）：`git -C latex log --all -p > temp/latex_submodule_history_full.txt`
- [x] 1.4 列出 `latex/` 下当前所有被内层仓库追踪的文件清单：`git -C latex ls-files > temp/latex_tracked_files.txt`

## 2. 更新 .gitignore

- [x] 2.1 检查根目录 `.gitignore` 是否已包含 LaTeX 编译产物规则（`.aux`, `.log`, `.bbl`, `.bcf`, `.fls`, `.fdb_latexmk`, `.out`, `.run.xml`, `.synctex.gz`, `.xdv`, `.toc`）
- [x] 2.2 如缺少，追加 LaTeX 编译产物忽略规则到 `.gitignore`
- [x] 2.3 确认 `main.pdf` 的处理策略（忽略或保留），按需更新 `.gitignore`

## 3. 移除 submodule 注册

- [x] 3.1 从外层 index 移除 gitlink 条目：`git rm --cached latex`（仅操作索引，不删除工作区文件）
- [x] 3.2 检查是否存在 `.gitmodules` 文件，如存在则移除其中 `latex` 相关条目
- [x] 3.3 检查 `.git/config` 中是否有 `[submodule "latex"]` 段，如存在则移除

## 4. 删除内层 .git 并重新纳管

- [x] 4.1 删除 `latex/.git` 目录（确认 1.2-1.4 备份已完成后执行）
- [x] 4.2 将 `latex/` 下所有源文件添加到外层仓库：`git add latex/`
- [x] 4.3 运行 `git status` 验证 `latex/` 下文件显示为 new file 而非 submodule 指针

## 5. 验证

- [x] 5.1 运行 `git diff --cached --stat` 确认 staged 文件列表符合预期（包含 `.tex`, `.bib`, `fig/` 等源文件）
- [x] 5.2 确认编译产物未被 staged（`.aux`, `.log` 等不在列表中）
- [x] 5.3 在 `latex/` 目录下运行 `latexmk -xelatex main.tex` 确认编译正常
- [x] 5.4 提交合并结果：`git commit -m "refactor: merge latex submodule into main repo"`

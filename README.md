# 高温FFF 3D打印机控制系统研究 —— 硕士论文项目

基于 Quarto book 的硕士论文写作项目，研究高温 FFF（Fused Filament Fabrication）3D 打印机的控制系统设计。

> 当前正文以 `latex/main.tex` 为准。GitHub 自动编译、在线 PDF 预览和合并门禁配置见 [论文云端构建指南](docs/github_thesis_ci.md)。以下 Quarto 内容为历史流程。

## 快速开始

```bash
# 预览整篇论文
quarto preview

# 渲染 HTML 输出
quarto render --to html

# 渲染 DOCX 输出
quarto render --to docx

# 单章独立预览
quarto render docs/chapter2-system-design.qmd --to html
```

## 项目结构

| 目录           | 用途                                                  |
| -------------- | ----------------------------------------------------- |
| `docs/`        | 论文章节 `.qmd` 文件                                  |
| `fig/`         | 论文图片，按章节目录组织                              |
| `literature/`  | 文献翻译、阅读笔记、原版 PDF                          |
| `data/`        | 实验数据（CSV 等）                                    |
| `scripts/`     | 辅助脚本（DOCX 工具、质量检查）                       |
| `style/`       | Quarto 渲染样式（CSS、CSL、Lua 过滤器、Word 模板）    |
| `temp/`        | 临时文件                                              |
| `build/`       | 构建输出（自动生成）                                  |

## 学校模板合并流程

```bash
# 1. 渲染 DOCX
quarto render --to docx

# 2. 将生成的 Lunwen.docx 合并到学校模板
python scripts/docx-tools/merge_thesis.py

# 3. 输出文件：大论文_合并版.docx
```

详细说明见 `docs/guides/MERGE_README.md`。

## 章节列表

1. 绪论（`docs/chapter1-introduction.qmd`）
2. 高温FFF打印机控制系统总体设计（`docs/chapter2-system-design.qmd`）
3. MPC热端温度控制系统（预留）
4. Input Shaping振动抑制系统（预留）
5. 基于压力传感的挤出控制系统（预留）
6. 系统集成与整机测试（预留）
7. 总结与展望（`docs/chapter7-conclusion.qmd`）

## 依赖

- [Quarto](https://quarto.org/) >= 1.9
- Python + `python-docx`（Word 后处理）
- conda 环境 `quarto-env`

# 统一样式资源

- latex/thesis-layout.tex：从 main.tex 迁出的既有学校排版设置，保持原值；引用配置仍使用 biblatex-gb7714-2015。
- latex/thesis-fonts.tex：预览与正式交付字体选择。
- fonts/manifest.json：字体来源、授权与模式；不含商业字体二进制。
- plotting/thesis.mplstyle、font_config.json：新图可复用的样式起点，按实际图尺寸调整并核验字体。既有绘图脚本和已定稿图不批量改绘。
- 原有根目录 CSL、Lua、CSS、Word 模板保持原路径，避免历史工具失效；它们不决定当前 LaTeX 格式。

运行统一入口（项目根目录）：
```bash
python scripts/quality-checks/thesis_build_gate.py --mode preview
python scripts/quality-checks/thesis_build_gate.py --mode release --force
```
预览固定 Fandol / TeX Gyre Termes，不依赖本机 Windows 字体；正式模式严格要求本机授权字体。两模式使用同一输出目录与锁，切换模式会强制重编，最新成品须依据 build_verification.json 确认模式。最终学校版必须人工检查字体、页面和模板规定。新图默认读取 plotting 样式，再由实际绘图工具明确覆盖相应模式的字体，不静默替代。旧 Word/Quarto 模板不迁移。

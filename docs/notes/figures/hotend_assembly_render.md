# 高温挤出组件装配渲染图入稿记录

- 日期：2026-10-25。
- 授权：用户确认第二版预览可行，要求先加入论文，后续自行调整。
- 用途：第2.5节开头展示送料机构、安装平台、下沉热端及向上引出的冷却水管；不是实验照片或尺寸测量图。
- CAD源：`Figure/cad/hotend_20261022_091255/isolated_v3/hotend_render_preview.SLDASM`。
- 可编辑渲染工程：`Figure/cad/hotend_20261022_091255/hotend_visualize_clear_v2.svpj`。
- 原始渲染图：`Figure/cad/hotend_20261022_091255/hotend_visualize_clear_v2/hotend_visualize_clear_v2.png`。
- 论文图片：`latex/fig/chapter2/hotend_assembly_render.png`。
- 导入：通过 PowerShell `Copy-Item` 原样复制，没有缩放、裁切、重绘或改写原件。两份图片的 SHA256 均为 `47E2DDEE02ADC71ACD722B6E4D22F1E3067679131A716F2612B55A7C6AEDF932`。
- 输出性质：SolidWorks Visualize GPU精确渲染，200通道，1600×1236像素，PNG位图；插入宽度125 mm，对应约325 ppi。
- 正文改动：只新增引图说明和figure环境；自动图号，标签 `fig:hotend-assembly-render`。原有论述与文献引用不变。
- 表达边界：管路长度与弯曲走向为展示性建模；称重传感器和短鲍登管在此视角下有遮挡。图注标明水管示意性质，后续可由作者调整视角或增加局部图。
- 备份：本轮修改前的chapter2.tex保存于 `temp/backups/chapter2_before_hotend_figure_*.tex`。
- 成图检查：已打开原始PNG，确认整套组件及管端未裁切；未添加生成式内容。
- 入稿检查：统一构建入口返回 `ok: true`（非缓存）；SSOT只读同步、引用键及最终日志检查通过。图号为图2.4，正文第14页（PDF第22页）。已打开该页PNG确认图片完整、图注清楚、未超出版芯；PDF扫描未发现越界文字、未解析标记或未嵌入字体。页面检查记录位于 `temp/pdf_review/hotend_insert_20261025/`。

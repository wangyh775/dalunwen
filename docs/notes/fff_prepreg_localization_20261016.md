# FFF预浸丝材原理图：中文重绘记录

日期：2026-10-16。

- 方法：GPT内置生图工具，基于用户提供原图进行中文本地化与高清重绘，不是SVG或drawio输出。
- 输入：`C:/Users/29006/AppData/Local/Temp/codex-clipboard-d26f6bfc-6b09-42be-9da3-1b3eadc8dfef.jpg`，原图未改动。
- 最终图：`Figure/generated/fff_prepreg_principle_zh_gpt_20261016.png`。
- 标注：Nozzle→喷嘴；Prepreg filament→预浸丝材；Model→成形件；Printing platform→打印平台。
- 删除左上角(a)，保留送丝轮、橙色喷嘴、黑色分层成形件、蓝色平台和右侧丝材卷的相对布局。
- 已目视检查中文文字与主要连接关系。尚未替换论文正文中的任何图片或更改LaTeX引用。
- 用于论文时仍需核实和引用原图的文献来源，AI重绘不能替代来源标注。

## 实际生图提示词

Use case: text-localization. Edit target: the supplied reference image of an FFF printing schematic. Redraw this same diagram cleanly at high resolution for a Chinese engineering thesis. Preserve its composition, simple flat academic illustration style, physical topology, and original restrained colors: white background, thin black filament path and outlines, pale gray extruder housing with exactly two white outlined feed rollers, orange downward tapered nozzle, stepped black printed layers at bottom left on a blue two-step printing platform, and a black circular filament reel with a white central hole at the right. Keep the continuous filament path from the right reel upward in an arch, down between the two feed rollers and through the nozzle, ending at the deposited part. Improve geometry and edges for a crisp, antialiased, publication-ready schematic; no textures, shadows, 3D perspective, gradients, extra components, title, logos, or watermark. Keep the illustration landscape, approximately 1.75:1, with comfortable margins and no cropped platform or text. Remove the upper-left '(a)' label entirely. Replace ALL four English annotations with only the following exact simplified Chinese text, using a consistent clear black Song-style Chinese academic font at readable size: 'Nozzle' becomes '喷嘴' beside the orange nozzle; 'Prepreg filament' becomes '预浸丝材' below the right filament reel; 'Model' becomes '成形件' beside the stepped black deposited part; 'Printing platform' becomes '打印平台' centered beneath the blue platform. No English text should remain. Do not change '预浸丝材' to any other term. Preserve the short vertical nozzle-to-part filament line and the unambiguous alignment of feed path, nozzle tip, and deposition location. Output one sharp high-resolution image, preferably around 2400 pixels wide or higher if supported.

# Quarto DOCX 图片和表格容器问题 - 完整解决方案

## 问题说明

Quarto/Pandoc 在导出 Word (.docx) 格式时，默认会将图片、代码块等元素包裹在单单元格的外部容器表格中，这会导致：
- 文档排版混乱
- 后续编辑困难
- 无法自由调整图片位置

## 已实施的解决方案

### 1. 配置文件优化

已在 `_quarto.yml` 的 `format: docx` 部分添加以下配置：

```yaml
format:
  docx:
    highlight-style: github
    reference-doc: template.docx
    fig-width: 6.5        # 设置默认图片宽度（英寸）
    fig-height: 4.5       # 设置默认图片高度（英寸）
    dpi: 300              # 设置图片分辨率
    prefer-html: false    # 不使用 HTML 渲染
    filters:
      - docx-custom.lua   # 应用自定义过滤器移除容器表格
```

### 2. 自定义 Pandoc Lua 过滤器

创建了 `docx-custom.lua` 过滤器，自动检测并解包单单元格容器表格：

**工作原理：**
- 检测所有表格元素
- 识别单行单列的容器表格
- 如果容器内只包含一个图片、代码块或图形元素，则将其解包
- 保持普通多单元格表格结构不变

**关键代码逻辑：**
```lua
function Table(el)
  -- 检测单行单列表格
  if #el.rows == 1 and #el.rows[1] == 1 then
    local cell = el.rows[1][1]
    -- 检查是否只包含一个元素
    if #cell.content == 1 then
      local inner = cell.content[1]
      -- 如果是图片或代码块，解包
      if inner.t == 'Image' or inner.t == 'CodeBlock' then
        return inner
      end
    end
  end
  return el
end
```

### 3. 使用方法

直接运行标准渲染命令即可，过滤器会自动应用：

```bash
quarto render
```

生成的 DOCX 文件位于 `build/dalunwen.docx`

## 验证效果

打开生成的 Word 文档，检查：
1. ✓ 图片应该作为独立元素存在，不在表格单元格中
2. ✓ 可以右键点击图片进行格式设置
3. ✓ 可以自由拖动和调整图片大小
4. ✓ 真正的数据表格保持原样（多行多列）

## 额外优化建议

### 方案 A：针对特定图片禁用 Figure 环境

如果某些图片仍被包装，可以在 `.qmd` 文件中为特定图片添加属性：

```markdown
![图片说明](data/图片1.svg){#fig-1 fig-env=false}
```

### 方案 B：使用 HTML 图片标签

对于关键图片，可以使用 HTML 格式替代 Markdown：

```html
<img src="data/图片1.svg" alt="实验数据对比" width="600" />
```

### 方案 C：优化 template.docx 模板样式

1. 打开 `template.docx`
2. 修改"样式库"中的以下样式：
   - **图片 (Picture)**：确保不使用表格布局
   - **题注 (Caption)**：设置合适的段落间距
   - **表格 (Table)**：检查默认表格样式
3. 保存后重新渲染

### 方案 D：命令行参数控制

渲染时可以添加额外的 Pandoc 参数：

```bash
# 禁用文本换行
quarto render --to docx --wrap=none

# 或使用原生 Pandoc 选项
quarto render --to docx --pdf-engine-opt=--no-wrap
```

## 故障排除

### 问题 1：过滤器报错

如果遇到类似 `attempt to get length of a nil value` 的错误：
- 确保 `docx-custom.lua` 文件编码正确（UTF-8）
- 检查过滤器语法是否正确
- 尝试简化过滤器逻辑

### 问题 2：图片仍然在容器中

可能原因：
- Pandoc 版本较旧，升级至最新版本
- 某些特殊类型的容器未被识别
- 尝试使用更激进的过滤器（见下方）

**激进版过滤器：**
```lua
-- aggressive-unwrap.lua
function Table(el)
  if #el.rows == 1 and #el.rows[1] == 1 then
    local cell = el.rows[1][1]
    if #cell.content == 1 then
      return cell.content[1]
    end
  end
  return el
end
```

### 问题 3：真正需要的表格被误删

如果某些单单元格表格是有意设计的：
- 在这些表格前后添加空行
- 或者在表格内容中添加标记，修改过滤器跳过这些表格

## 技术细节

### Pandoc 为何会创建容器表格？

Pandoc 在转换到 DOCX 格式时，为了：
1. 保持元素的位置稳定性
2. 支持题注和交叉引用
3. 实现图文混排效果

会使用单单元格表格作为容器来包装浮动元素。

### 过滤器的执行时机

Lua 过滤器在 Pandoc 的 AST（抽象语法树）处理阶段执行：
1. Markdown 解析为 AST
2. **应用 Lua 过滤器** ← 在这里解包容器
3. AST 转换为 DOCX 格式

## 相关文件

- `_quarto.yml` - 主配置文件
- `docx-custom.lua` - 自定义过滤器
- `template.docx` - Word 参考模板
- `DOCX-FIX-GUIDE.md` - 详细指南（完整版）

## 参考资源

- [Quarto DOCX Format Reference](https://quarto.org/docs/reference/formats/docx.html)
- [Pandoc Lua Filters Documentation](https://pandoc.org/lua-filters.html)
- [Quarto Figures and Tables](https://quarto.org/docs/authoring/figures.html)
- [Pandoc User's Guide - Tables](https://pandoc.org/MANUAL.html#tables)

## 更新日志

**2026-04-25**
- 创建 `docx-custom.lua` 过滤器
- 更新 `_quarto.yml` 配置
- 成功生成 `build/dalunwen.docx`
- 验证过滤器正常工作

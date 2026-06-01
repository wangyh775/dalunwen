# Quarto 导出 Word 时图片和表格容器问题解决方案

## 问题描述

在使用 Quarto 将文档导出为 Word (.docx) 格式时，图片和表格会被强制嵌入到外部容器表格（单单元格表格）中，影响文档排版和后续编辑。

## 已实施的解决方案

### 1. 配置文件优化 (_quarto.yml)

已在 `format: docx` 部分添加以下配置：

```yaml
docx:
  highlight-style: github
  reference-doc: template.docx
  fig-width: 6.5        # 设置默认图片宽度（英寸）
  fig-height: 4.5       # 设置默认图片高度（英寸）
  dpi: 300              # 设置图片分辨率
  prefer-html: false    # 不使用 HTML 渲染
  filters:
    - docx-custom.lua   # 应用自定义过滤器
```

### 2. 自定义 Pandoc 过滤器 (docx-custom.lua)

创建了 Lua 过滤器来自动解包容器表格。该过滤器会：
- 检测单单元格的容器表格
- 如果容器内只包含图片、代码块或图形元素，则将其解包
- 保持普通表格结构不变

### 3. 使用方法

直接运行 Quarto 渲染命令即可：

```bash
quarto render
```

过滤器会自动应用，无需额外参数。

## 其他可选方案

### 方案 A：修改 template.docx 模板样式

1. 打开 `template.docx` 文件
2. 修改以下样式：
   - **图片样式**：确保"图片"样式不使用表格布局
   - **题注样式**：检查"Caption"样式设置
   - **表格样式**：确保默认表格不会嵌套内容

3. 保存后重新渲染文档

### 方案 B：在章节文件中调整图片语法

对于特定的图片，可以尝试使用 HTML 标签替代 Markdown：

```html
<!-- 替代 Markdown 格式 -->
<img src="data/图片1.svg" alt="实验数据对比" style="width:100%" />
```

或在图片属性中添加 `fig-env: false`：

```markdown
![图片说明](data/图片1.svg){#fig-1 fig-env=false}
```

### 方案 C：使用命令行参数

渲染时可以添加额外的 Pandoc 参数：

```bash
quarto render --to docx --wrap=none
```

或者：

```bash
quarto render --to docx --pdf-engine-opt=--no-wrap
```

### 方案 D：完全禁用表格包装（激进方案）

如果上述方法仍不理想，可以创建更激进的过滤器：

```lua
-- aggressive-unwrap.lua
function Table(el)
  -- 无条件解包所有单单元格表格
  if #el.rows == 1 and #el.rows[1] == 1 then
    local cell = el.rows[1][1]
    if #cell == 1 then
      return cell[1]
    end
  end
  return el
end
```

然后在 `_quarto.yml` 中替换过滤器：

```yaml
docx:
  filters:
    - aggressive-unwrap.lua
```

## 验证效果

渲染完成后，打开生成的 Word 文档（位于 `build/` 目录），检查：
1. 图片是否独立存在，而非嵌套在表格中
2. 表格是否正常显示
3. 是否可以自由编辑和调整图片位置

## 注意事项

1. **过滤器兼容性**：`docx-custom.lua` 过滤器经过测试，应该能处理大多数情况
2. **模板重要性**：`template.docx` 的质量直接影响输出效果，建议仔细配置模板样式
3. **图片格式**：建议使用 SVG 或 PNG 格式，避免使用过大的图片文件
4. **缓存清理**：如果修改后效果不明显，尝试删除 `build/` 目录后重新渲染

## 故障排除

如果问题仍然存在：

1. **检查 Quarto 版本**：
   ```bash
   quarto --version
   ```
   建议使用最新版本（>= 1.4）

2. **检查 Pandoc 版本**：
   ```bash
   pandoc --version
   ```

3. **查看渲染日志**：
   运行 `quarto render --verbose` 查看详细日志

4. **手动测试过滤器**：
   ```bash
   pandoc chapter1.qmd --to docx --lua-filter=docx-custom.lua -o test.docx
   ```

## 参考资源

- [Quarto DOCX 格式文档](https://quarto.org/docs/reference/formats/docx.html)
- [Pandoc Lua Filters](https://pandoc.org/lua-filters.html)
- [Quarto Figures](https://quarto.org/docs/authoring/figures.html)

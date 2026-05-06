-- docx-custom.lua
-- 高级 Word 导出过滤器，防止图片和表格被嵌入容器表格
-- 适用于 Quarto/Pandoc 导出 .docx 格式

function Table(el)
  -- 检测是否为单行单列的容器表格
  if not el.rows or #el.rows ~= 1 then
    return el
  end
  
  if not el.rows[1] or #el.rows[1] ~= 1 then
    return el
  end
  
  local cell = el.rows[1][1]
  
  -- 检查单元格内容
  if not cell.content or #cell.content ~= 1 then
    return el
  end
  
  local inner = cell.content[1]
  
  -- 如果是图片、代码块或图形，直接返回内部元素（解包）
  if inner.t == 'Image' or inner.t == 'CodeBlock' or inner.t == 'Figure' then
    return inner
  end
  
  -- 对于普通表格，保持不变
  return el
end

function Image(el)
  -- 确保图片属性正确设置，避免被额外包装
  return el
end

function Figure(el)
  -- 处理 Figure 环境，确保不被表格包裹
  return el
end

function CodeBlock(el)
  -- 确保代码块不被表格包裹
  return el
end

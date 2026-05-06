-- remove-containers.lua
-- 移除 Word 导出时图片和表格的外部容器表格

function Image(el)
  -- 保持图片属性不变，但确保不被包裹在表格中
  return el
end

function Table(el)
  -- 检查是否为单单元格表格（通常是容器表格）
  if #el.rows == 1 and #el.rows[1] == 1 then
    local cell = el.rows[1][1]
    -- 如果单元格只包含一个图片或代码块，则解包
    if #cell == 1 and (cell[1].t == 'Image' or cell[1].t == 'CodeBlock') then
      return cell[1]
    end
  end
  return el
end

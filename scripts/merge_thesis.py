"""
论文正文合并脚本
================
将 Lunwen.docx（Pandoc/Quarto 生成的正文）合并到 大论文模板.docx 的指定位置。

依赖安装：
    pip install python-docx

使用方法：
    python merge_thesis.py

功能说明：
1. 识别大论文模板中正文开始的位置（通过查找特定标题或分节符）
2. 提取 Lunwen.docx 中的所有正文元素（段落、表格、图片等）
3. 将内容插入到模板的正文起始处
4. 处理样式映射，确保符合学校模板要求
"""

import sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH


# ==================== 配置区域 ====================

# 源文件和目标文件路径
SOURCE_FILE = "Lunwen.docx"          # Pandoc/Quarto 生成的正文
TEMPLATE_FILE = "大论文模板.docx"     # 学校提供的学位论文模板
OUTPUT_FILE = "大论文_合并版.docx"    # 输出文件名

# 正文起始标记（在模板中查找这些文本来定位正文开始位置）
# 根据实际模板结构调整这些关键词
BODY_START_MARKERS = [
    "1 绪论",
    "第一章",
    "第1章",
    "引言",
    "绪论",
]

# 样式映射：源文档样式 -> 目标文档样式
STYLE_MAPPING = {
    'Normal': 'Normal',
    'Body Text': 'Normal',
    'Body Text Indent': 'Normal',
    'First Paragraph': 'Normal',
    'Heading 1': 'Heading 1',
    'Heading 2': 'Heading 2',
    'Heading 3': 'Heading 3',
    'Heading 4': 'Heading 4',
    'Title': 'Heading 1',
    'Subtitle': 'Heading 2',
    'List Paragraph': 'Normal',
    'Caption': 'Normal',
    'Bibliography': 'Normal',
}


# ==================== 核心功能函数 ====================

def find_body_start_position(template_doc):
    """
    在模板文档中查找正文开始的位置
    
    Args:
        template_doc: Document 对象
        
    Returns:
        int: 正文开始的段落索引，如果未找到则返回 -1
    """
    for idx, paragraph in enumerate(template_doc.paragraphs):
        text = paragraph.text.strip()
        
        # 检查是否匹配正文章节标记
        for marker in BODY_START_MARKERS:
            if marker in text:
                print(f"[OK] 找到正文起始位置：在第 {idx + 1} 个段落处")
                print(f"     段落内容：{text}")
                return idx
    
    # 如果没找到明确标记，尝试查找第一个一级标题（跳过目录）
    for idx, paragraph in enumerate(template_doc.paragraphs):
        style_name = paragraph.style.name
        if 'Heading 1' in style_name and 'toc' not in style_name.lower():
            print(f"[OK] 找到正文起始位置：在第 {idx + 1} 个段落处发现一级标题")
            print(f"     标题内容：{paragraph.text}")
            return idx
    
    print("[WARN] 警告：未找到明确的正文起始位置")
    return -1


def map_style(source_style_name):
    """
    将源文档样式映射到目标文档样式
    
    Args:
        source_style_name: 源样式名称
        
    Returns:
        str: 目标样式名称
    """
    return STYLE_MAPPING.get(source_style_name, 'Normal')


def copy_paragraph_with_style(source_para, target_doc, target_style_name):
    """
    复制段落并应用目标样式
    
    Args:
        source_para: 源段落
        target_doc: 目标文档
        target_style_name: 目标样式名称
        
    Returns:
        新创建的段落对象
    """
    new_para = target_doc.add_paragraph()
    
    # 逐个复制 run 以保持基本格式
    for run in source_para.runs:
        new_run = new_para.add_run(run.text)
        new_run.bold = run.bold
        new_run.italic = run.italic
        new_run.underline = run.underline
        
        if run.font.size:
            new_run.font.size = run.font.size
        if run.font.name:
            new_run.font.name = run.font.name
    
    # 应用目标样式
    available_styles = [s.name for s in target_doc.styles]
    if target_style_name in available_styles:
        new_para.style = target_style_name
    elif 'Normal' in available_styles:
        new_para.style = 'Normal'
    
    # 保留对齐方式
    if source_para.alignment:
        new_para.alignment = source_para.alignment
    
    return new_para


def copy_table_to_doc(source_table, target_doc):
    """
    复制表格到目标文档
    
    Args:
        source_table: 源表格
        target_doc: 目标文档
        
    Returns:
        新创建的表格对象
    """
    rows = len(source_table.rows)
    cols = len(source_table.columns)
    
    new_table = target_doc.add_table(rows=rows, cols=cols)
    
    if source_table.style:
        try:
            new_table.style = source_table.style
        except:
            new_table.style = 'Table Grid'
    else:
        new_table.style = 'Table Grid'
    
    for i, row in enumerate(source_table.rows):
        for j, cell in enumerate(row.cells):
            target_cell = new_table.rows[i].cells[j]
            target_cell.text = cell.text
            if cell.width:
                target_cell.width = cell.width
    
    return new_table


def insert_element_after(element_xml, reference_xml):
    """
    在参考元素后插入新元素
    
    Args:
        element_xml: 要插入的元素 XML
        reference_xml: 参考元素 XML
    """
    reference_xml.addnext(element_xml)


def merge_documents(source_path, template_path, output_path):
    """
    主函数：合并两个 Word 文档
    
    Args:
        source_path: 源文档路径
        template_path: 模板文档路径
        output_path: 输出文档路径
    """
    print("=" * 70)
    print(" " * 20 + "论文正文合并工具 v2.0")
    print("=" * 70)
    
    # 检查文件是否存在
    if not Path(source_path).exists():
        print(f"[ERROR] 错误：源文件不存在 - {source_path}")
        sys.exit(1)
    
    if not Path(template_path).exists():
        print(f"[ERROR] 错误：模板文件不存在 - {template_path}")
        sys.exit(1)
    
    # 加载文档
    print(f"\n[STEP 1] 加载文档...")
    print(f"  源文档：{source_path}")
    print(f"  模板文档：{template_path}")
    
    try:
        source_doc = Document(source_path)
        template_doc = Document(template_path)
    except Exception as e:
        print(f"[ERROR] 错误：无法加载文档 - {e}")
        sys.exit(1)
    
    print(f"  [OK] 源文档：{len(source_doc.paragraphs)} 个段落，{len(source_doc.tables)} 个表格")
    print(f"  [OK] 模板文档：{len(template_doc.paragraphs)} 个段落，{len(template_doc.tables)} 个表格")
    
    # 步骤1：查找正文起始位置
    print(f"\n[STEP 2] 查找正文起始位置...")
    body_start_idx = find_body_start_position(template_doc)
    
    if body_start_idx >= 0:
        reference_para = template_doc.paragraphs[body_start_idx]
        print(f"  [OK] 将在该段落后插入内容")
    else:
        print(f"  [WARN] 未找到明确位置，将在文档末尾追加")
        reference_para = template_doc.paragraphs[-1] if template_doc.paragraphs else None
    
    # 步骤2：提取并插入内容
    print(f"\n[STEP 3] 提取并插入内容...")
    
    inserted_paragraphs = 0
    inserted_tables = 0
    current_reference = reference_para
    
    # 处理段落
    for para in source_doc.paragraphs:
        if not para.text.strip():
            continue
        
        try:
            target_style = map_style(para.style.name)
            new_para = copy_paragraph_with_style(para, template_doc, target_style)
            
            if current_reference:
                insert_element_after(new_para._element, current_reference._element)
                current_reference = new_para
            
            inserted_paragraphs += 1
        except Exception as e:
            print(f"  [WARN] 插入段落时出错：{e}")
            continue
    
    print(f"  [OK] 已插入 {inserted_paragraphs} 个段落")
    
    # 处理表格
    for table in source_doc.tables:
        try:
            new_table = copy_table_to_doc(table, template_doc)
            
            if current_reference:
                insert_element_after(new_table._element, current_reference._element)
                current_reference = new_table
            
            inserted_tables += 1
        except Exception as e:
            print(f"  [WARN] 插入表格时出错：{e}")
            continue
    
    print(f"  [OK] 已插入 {inserted_tables} 个表格")
    
    # 步骤3：保存结果
    print(f"\n[STEP 4] 保存结果...")
    try:
        template_doc.save(output_path)
        print(f"  [OK] 成功！合并后的文档已保存到：{output_path}")
    except Exception as e:
        print(f"  [ERROR] 错误：保存文档失败 - {e}")
        sys.exit(1)
    
    # 总结
    print("\n" + "=" * 70)
    print(" " * 25 + "合并完成！")
    print("=" * 70)
    print(f"\n统计信息：")
    print(f"  - 插入段落数：{inserted_paragraphs}")
    print(f"  - 插入表格数：{inserted_tables}")
    print(f"  - 输出文件：{output_path}")
    
    print(f"\n后续建议：")
    print(f"  1. 打开合并后的文档，检查格式是否符合要求")
    print(f"  2. 如有格式问题，可在 Word 中使用'样式'功能批量调整")
    print(f"  3. 检查图片、表格是否正确显示")
    print(f"  4. 更新目录（如果模板包含自动目录）")
    print(f"  5. 检查页眉页脚和页码是否正确")


if __name__ == "__main__":
    merge_documents(SOURCE_FILE, TEMPLATE_FILE, OUTPUT_FILE)

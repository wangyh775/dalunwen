"""
检查 Word 文档结构
用于了解文档的段落、样式、分节符等信息
"""

from docx import Document

def inspect_document(doc_path):
    """检查文档结构"""
    print(f"\n{'='*60}")
    print(f"检查文档：{doc_path}")
    print(f"{'='*60}\n")
    
    doc = Document(doc_path)
    
    # 基本信息
    print(f"段落总数：{len(doc.paragraphs)}")
    print(f"表格总数：{len(doc.tables)}")
    print(f"节数：{len(doc.sections)}")
    
    # 列出所有样式
    styles = set()
    for para in doc.paragraphs:
        styles.add(para.style.name)
    
    print(f"\n使用的样式：{', '.join(sorted(styles))}")
    
    # 显示前20个段落的信息
    print(f"\n前20个段落详情：")
    print(f"{'索引':<6} {'样式':<20} {'文本内容'}")
    print("-" * 80)
    
    for i, para in enumerate(doc.paragraphs[:20]):
        text_preview = para.text[:50] if para.text else "(空)"
        print(f"{i:<6} {para.style.name:<20} {text_preview}")
    
    # 查找可能的章节标题
    print(f"\n可能的章节标题（包含'章'、'第'等关键词）：")
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if any(keyword in text for keyword in ['章', '第', '摘要', '目录', '引言', '绪论']):
            print(f"  段落 {i}: [{para.style.name}] {text[:60]}")
    
    # 检查分节符
    print(f"\n节的详细信息：")
    for i, section in enumerate(doc.sections):
        print(f"  节 {i}:")
        print(f"    - 起始类型：{section.start_type}")
        print(f"    - 页面宽度：{section.page_width}")
        print(f"    - 页面高度：{section.page_height}")


if __name__ == "__main__":
    inspect_document("大论文模板.docx")
    inspect_document("Lunwen.docx")

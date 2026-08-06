import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def create_pie_ring_diagram():
    # ---------------------------------------------------------
    # Canvas setup (4x Supersampling for 300+ DPI publication)
    # ---------------------------------------------------------
    scale = 4
    base_size = 1200
    size = base_size * scale
    center_x = size // 2
    center_y = size // 2

    img = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Fonts
    def get_font(name, pt_size):
        font_path = os.path.join("C:\\Windows\\Fonts", name)
        try:
            return ImageFont.truetype(font_path, int(pt_size * scale))
        except Exception:
            return ImageFont.load_default()

    font_title_large = get_font("msyhbd.ttc", 26)
    font_title_sec = get_font("msyhbd.ttc", 20)
    font_content_bold = get_font("msyhbd.ttc", 14)
    font_content = get_font("msyh.ttc", 13)
    font_sub = get_font("msyh.ttc", 11)

    # Sector Radii (in base pixels, multiplied by scale)
    r0 = 140 * scale   # Center circle radius
    r1 = 250 * scale   # Layer 1 outer (Inner ring)
    r2 = 370 * scale   # Layer 2 outer (Middle ring)
    r3 = 490 * scale   # Layer 3 outer (Outer ring)
    r_title = 550 * scale # Quadrant Header radius

    # Quadrant Definitions (Angles in degrees, 0 = Right/3 o'clock, 90 = Bottom/6 o'clock, etc.)
    # Pillow pie slices use standard angles: 0 = 3 o'clock, 90 = 6 o'clock, 180 = 9 o'clock, 270 = 12 o'clock
    sectors = [
        {
            "id": "NW",
            "name": "软件系统",
            "sub": "（算法大脑与交互控制）",
            "start_angle": 180,
            "end_angle": 270,
            "colors": ["#EBF4FA", "#D4E6F1", "#A9CCE3"], # Inner -> Outer
            "stroke": "#1B4F72",
            "text_color": "#154360",
            "layers": [
                {"title": "底层算法", "items": ["G代码解析", "CoreXY运动学解算", "EKF状态估计 / MPC温控"]},
                {"title": "计算与协议", "items": ["Klipper Host 运动规划", "Moonraker API 服务", "Unix Domain Socket 通信"]},
                {"title": "人机交互", "items": ["Mainsail / Fluidd Web控制台", "Orca / Slic3r 切片前处理", "远程监控与云端协同"]}
            ]
        },
        {
            "id": "NE",
            "name": "电气系统",
            "sub": "（神经网络与动力分配）",
            "start_angle": 270,
            "end_angle": 360,
            "colors": ["#FEF9E7", "#FDEBD0", "#F9E79F"],
            "stroke": "#B7950B",
            "text_color": "#7D6608",
            "layers": [
                {"title": "控制中枢", "items": ["RK3588 高算力上位机", "STM32H7 实时下位主板", "FLY SHT36 CAN工具板"]},
                {"title": "驱动与执行", "items": ["雷赛CL57闭环驱动器", "57CME 闭环步进电机", "水冷热端与加热块PWM"]},
                {"title": "电源与保护", "items": ["48V / 600W 高压驱动电源", "24V / 600W 逻辑控制电源", "掉电检测与固态继电器(SSR)"]}
            ]
        },
        {
            "id": "SE",
            "name": "机械系统",
            "sub": "（运动执行与热物理骨架）",
            "start_angle": 0,
            "end_angle": 90,
            "colors": ["#EAF2F8", "#E8F8F5", "#A3E4D7"],
            "stroke": "#117A65",
            "text_color": "#0E6251",
            "layers": [
                {"title": "核心执行部件", "items": ["CoreXY 低惯量平面机构", "双喷头水冷热端总成", "Z轴三点联动调平平台"]},
                {"title": "结构与传动", "items": ["铝合金高刚性机身骨架", "高精度双轴心直线导轨", "Z字形波纹风琴罩热隔离"]},
                {"title": "舱体与保温", "items": ["全封闭双层密封打印舱", "纳米级气凝胶绝热夹层", "铝基大功率加热床板"]}
            ]
        },
        {
            "id": "SW",
            "name": "传感系统",
            "sub": "（多物理场状态感官）",
            "start_angle": 90,
            "end_angle": 180,
            "colors": ["#F4ECF7", "#E8DAEF", "#D2B4DE"],
            "stroke": "#6C3483",
            "text_color": "#512E5F",
            "layers": [
                {"title": "核心感知节点", "items": ["PT1000 喷头高精度铂电阻", "共位应变片式挤出力传感器", "LIS2DW 3轴共振加速度计"]},
                {"title": "温场分布网格", "items": ["S16TC 16路K型热电偶模块", "4路热床温度分布网格", "8路腔体三维流场测温点"]},
                {"title": "状态与安全", "items": ["光电限位开关与归零探针", "光纤光电耗材断料检测", "电气舱/电机过温安全开关"]}
            ]
        }
    ]

    # Helper function to draw ring sector
    def draw_ring_sector(cx, cy, rin, rout, start_deg, end_deg, fill_color, stroke_color):
        # Create a temporary mask image for smooth pie drawing
        bbox_outer = [cx - rout, cy - rout, cx + rout, cy + rout]
        bbox_inner = [cx - rin, cy - rin, cx + rin, cy + rin]

        # Draw outer pie slice
        draw.pieslice(bbox_outer, start=start_deg, end=end_deg, fill=fill_color, outline=stroke_color, width=int(2 * scale))

        # Clear inner pie slice with white (or draw inner overlay)
        if rin > 0:
            draw.pieslice(bbox_inner, start=start_deg - 0.5, end=end_deg + 0.5, fill=(255, 255, 255, 255), outline=stroke_color, width=int(2 * scale))

    # 1. Draw outer background rings / sectors
    radii = [r0, r1, r2, r3]

    for sec in sectors:
        s_angle = sec["start_angle"]
        e_angle = sec["end_angle"]
        for i in range(3):
            rin = radii[i]
            rout = radii[i+1]
            fill = sec["colors"][i]
            stroke = sec["stroke"]
            draw_ring_sector(center_x, center_y, rin, rout, s_angle, e_angle, fill, stroke)

    # Draw quadrant dividing lines (Axis lines)
    draw.line([center_x - r3, center_y, center_x + r3, center_y], fill="#333333", width=int(3 * scale))
    draw.line([center_x, center_y - r3, center_x, center_y + r3], fill="#333333", width=int(3 * scale))

    # 2. Draw Center Circle (Printer Core)
    bbox_c = [center_x - r0, center_y - r0, center_x + r0, center_y + r0]
    draw.ellipse(bbox_c, fill="#2C3E50", outline="#1A252F", width=int(4 * scale))

    # Center Text
    text1 = "高温FFF 3D打印机"
    text2 = "（物理控制本体）"
    text3 = "Klipper Host-MCU"
    
    w1 = draw.textlength(text1, font=font_title_sec)
    w2 = draw.textlength(text2, font=font_sub)
    w3 = draw.textlength(text3, font=font_sub)

    draw.text((center_x - w1//2, center_y - 35*scale), text1, fill="#FFFFFF", font=font_title_sec)
    draw.text((center_x - w2//2, center_y + 5*scale), text2, fill="#E2E8F0", font=font_sub)
    draw.text((center_x - w3//2, center_y + 25*scale), text3, fill="#CBD5E1", font=font_sub)

    # 3. Text and Labels in Sectors
    # Calculate mid-angle for text placement
    for sec in sectors:
        mid_deg = (sec["start_angle"] + sec["end_angle"]) / 2
        mid_rad = math.radians(mid_deg)
        text_color = sec["text_color"]

        # Quadrant Outer Main Title
        tx_title = center_x + r_title * math.cos(mid_rad)
        ty_title = center_y + r_title * math.sin(mid_rad)

        title_str = f"【{sec['name']}】"
        sub_str = sec["sub"]
        wt = draw.textlength(title_str, font=font_title_large)
        ws = draw.textlength(sub_str, font=font_content)

        draw.text((tx_title - wt//2, ty_title - 25*scale), title_str, fill=sec["stroke"], font=font_title_large)
        draw.text((tx_title - ws//2, ty_title + 10*scale), sub_str, fill="#475569", font=font_content)

        # Ring Layers Content Text
        for layer_idx in range(3):
            r_mid = (radii[layer_idx] + radii[layer_idx+1]) / 2

            # Position for layer text block
            tx = center_x + r_mid * math.cos(mid_rad)
            ty = center_y + r_mid * math.sin(mid_rad)

            layer_info = sec["layers"][layer_idx]
            l_title = f"• {layer_info['title']}"
            items = layer_info["items"]

            # Calculate box bounds / text lines
            lines = [l_title] + [f"  - {it}" for it in items]

            # Render text centered around (tx, ty)
            line_height = 18 * scale
            total_h = len(lines) * line_height
            start_y = ty - total_h // 2

            for i, line in enumerate(lines):
                f = font_content_bold if i == 0 else font_content
                tc = sec["stroke"] if i == 0 else "#1E293B"
                lw = draw.textlength(line, font=f)
                draw.text((tx - lw//2, start_y + i * line_height), line, fill=tc, font=f)

    # Resize down with Lanczos anti-aliasing to target size (1200x1200)
    img_resampled = img.resize((base_size, base_size), Image.Resampling.LANCZOS)

    # Save PNG and JPG
    out_dir = os.path.join("latex", "fig", "chapter2")
    os.makedirs(out_dir, exist_ok=True)

    png_path = os.path.join(out_dir, "系统组成图_四扇区.png")
    jpg_path = os.path.join(out_dir, "系统组成图_四扇区.jpg")

    img_resampled.save(png_path, "PNG", dpi=(300, 300))

    # Convert RGBA to RGB for JPG
    rgb_img = Image.new("RGB", img_resampled.size, (255, 255, 255))
    rgb_img.paste(img_resampled, mask=img_resampled.split()[3])
    rgb_img.save(jpg_path, "JPEG", quality=95, dpi=(300, 300))

    print(f"Saved pie/ring sector diagram PNG to: {png_path}")
    print(f"Saved pie/ring sector diagram JPG to: {jpg_path}")

    # Also generate the drawio XML file
    generate_drawio_xml()

def generate_drawio_xml():
    xml_content = """<mxfile host="Electron" modified="2026-08-02T08:30:00.000Z" agent="Mozilla/5.0" version="21.6.8" type="device">
  <diagram id="pie-ring-architecture" name="高温FFF3D打印机_系统总体构成图_四扇区圆环">
    <mxGraphModel dx="1200" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1200" pageHeight="1200" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        
        <!-- Center Hub -->
        <mxCell id="center_hub" value="高温FFF 3D打印机&#10;（物理控制本体）&#10;Klipper Host-MCU" style="ellipse;whiteSpace=wrap;html=1;fillColor=#2C3E50;fontColor=#FFFFFF;fontStyle=1;fontSize=16;strokeColor=#1A252F;strokeWidth=3;" vertex="1" parent="1">
          <mxGeometry x="460" y="460" width="280" height="280" as="geometry" />
        </mxCell>
        
        <!-- Quadrant NW: Software System -->
        <mxCell id="sec_nw_title" value="【软件系统】&#10;（算法大脑与交互控制）" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontStyle=1;fontSize=18;fontColor=#1B4F72;" vertex="1" parent="1">
          <mxGeometry x="150" y="100" width="300" height="60" as="geometry" />
        </mxCell>
        <mxCell id="sec_nw_l3" value="[人机交互与切片]&#10;Mainsail/Fluidd Web控制台&#10;Orca/Slic3r 切片前处理&#10;远程监控与云端协同" style="shape=mxgraph.basic.pie;startAngle=0.5;endAngle=0.75;fillColor=#EBF4FA;strokeColor=#1B4F72;strokeWidth=2;fontSize=13;fontColor=#154360;align=center;verticalAlign=middle;" vertex="1" parent="1">
          <mxGeometry x="110" y="110" width="980" height="980" as="geometry" />
        </mxCell>
        
        <!-- Quadrant NE: Electrical System -->
        <mxCell id="sec_ne_title" value="【电气系统】&#10;（神经网络与动力分配）" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontStyle=1;fontSize=18;fontColor=#B7950B;" vertex="1" parent="1">
          <mxGeometry x="750" y="100" width="300" height="60" as="geometry" />
        </mxCell>
        <mxCell id="sec_ne_l3" value="[电源与动力分布]&#10;RK3588上位机 / STM32H7主板&#10;雷赛CL57闭环步进驱动&#10;48V/24V隔离开关电源 / SSR" style="shape=mxgraph.basic.pie;startAngle=0.75;endAngle=1.0;fillColor=#FEF9E7;strokeColor=#B7950B;strokeWidth=2;fontSize=13;fontColor=#7D6608;align=center;verticalAlign=middle;" vertex="1" parent="1">
          <mxGeometry x="110" y="110" width="980" height="980" as="geometry" />
        </mxCell>
        
        <!-- Quadrant SE: Mechanical System -->
        <mxCell id="sec_se_title" value="【机械系统】&#10;（运动执行与热物理骨架）" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontStyle=1;fontSize=18;fontColor=#117A65;" vertex="1" parent="1">
          <mxGeometry x="750" y="1040" width="300" height="60" as="geometry" />
        </mxCell>
        <mxCell id="sec_se_l3" value="[机构与热防护骨架]&#10;CoreXY平面低惯量机构&#10;双喷头水冷热端 / 气凝胶绝热&#10;Z字形波纹风琴罩热隔离" style="shape=mxgraph.basic.pie;startAngle=0.0;endAngle=0.25;fillColor=#EAF2F8;strokeColor=#117A65;strokeWidth=2;fontSize=13;fontColor=#0E6251;align=center;verticalAlign=middle;" vertex="1" parent="1">
          <mxGeometry x="110" y="110" width="980" height="980" as="geometry" />
        </mxCell>
        
        <!-- Quadrant SW: Sensing System -->
        <mxCell id="sec_sw_title" value="【传感系统】&#10;（多物理场状态感官）" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontStyle=1;fontSize=18;fontColor=#6C3483;" vertex="1" parent="1">
          <mxGeometry x="150" y="1040" width="300" height="60" as="geometry" />
        </mxCell>
        <mxCell id="sec_sw_l3" value="[多源传感采集网络]&#10;PT1000喷头高精度铂电阻&#10;S16TC 16路K型热电偶模块&#10;共位应变片挤出力传感器" style="shape=mxgraph.basic.pie;startAngle=0.25;endAngle=0.5;fillColor=#F4ECF7;strokeColor=#6C3483;strokeWidth=2;fontSize=13;fontColor=#512E5F;align=center;verticalAlign=middle;" vertex="1" parent="1">
          <mxGeometry x="110" y="110" width="980" height="980" as="geometry" />
        </mxCell>

      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""
    drawio_dir = os.path.join("Figure", "diagram")
    os.makedirs(drawio_dir, exist_ok=True)
    drawio_path = os.path.join(drawio_dir, "高温3D打印机_系统总体构成图_四扇区.drawio")
    with open(drawio_path, "w", encoding="utf-8") as f:
        f.write(xml_content)
    print(f"Saved drawio XML file to: {drawio_path}")

if __name__ == "__main__":
    create_pie_ring_diagram()

# -*- coding: utf-8 -*-
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
from PIL import Image, ImageDraw, ImageFont

# 1. Generate draw.io XML
mxfile = ET.Element('mxfile', host='Electron', agent='Hermes', pages='1')
diagram = ET.SubElement(mxfile, 'diagram', name='系统总体构成图_四扇区', id='overview_four_quadrants')
graph_model = ET.SubElement(diagram, 'mxGraphModel', dx='1200', dy='900', grid='1', gridSize='10', guides='1', tooltips='1', connect='1', arrows='1', fold='1', page='0', pageScale='1', pageWidth='1200', pageHeight='900', math='0', shadow='0')
root = ET.SubElement(graph_model, 'root')

ET.SubElement(root, 'mxCell', id='0')
ET.SubElement(root, 'mxCell', id='1', parent='0')

# Title
title_cell = ET.SubElement(root, 'mxCell', id='title', parent='1', style='text;html=1;fontSize=16;fontColor=#0f172a;align=center;verticalAlign=middle;fontStyle=1;', value='<b>高温三维打印机控制系统 — 总体构成图（四扇区）</b>', vertex='1')
ET.SubElement(title_cell, 'mxGeometry', x='200', y='20', width='800', height='40', as_='geometry')

# Center Box: Printer Body
center_cell = ET.SubElement(root, 'mxCell', id='center_body', parent='1', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#1e293b;strokeColor=#0f172a;strokeWidth=2;fontSize=13;fontColor=#ffffff;align=center;verticalAlign=middle;fontStyle=1;', value='<b>高温 FFF 3D 打印机本体</b><br><font style="font-size:10px;color:#94a3b8;">(物理与控制中枢)</font>', vertex='1')
ET.SubElement(center_cell, 'mxGeometry', x='470', y='380', width='260', height='140', as_='geometry')

# Quadrant 1: Software System (Top-Left)
sw_group = ET.SubElement(root, 'mxCell', id='sw_group', parent='1', style='swimlane;startSize=24;horizontal=0;fillColor=#e8f4f8;strokeColor=#1e40af;fontSize=11;fontStyle=1;fontColor=#1e40af;html=1;', value='软件系统 (Software System)', vertex='1')
ET.SubElement(sw_group, 'mxGeometry', x='60', y='80', width='480', height='260', as_='geometry')

sw_o = ET.SubElement(root, 'mxCell', id='sw_outer', parent='sw_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#1e40af;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最外层：人机交互与网关</b><br><font style="font-size:9px;color:#475569;">Mainsail / Fluidd Web UI · G代码解析 · Moonraker API</font>', vertex='1')
ET.SubElement(sw_o, 'mxGeometry', x='40', y='35', width='420', height='55', as_='geometry')

sw_m = ET.SubElement(root, 'mxCell', id='sw_mid', parent='sw_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#1e40af;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>中间层：系统服务与通信 IPC</b><br><font style="font-size:9px;color:#475569;">Armbian Linux · Unix Domain Socket · printer.cfg 配置</font>', vertex='1')
ET.SubElement(sw_m, 'mxGeometry', x='40', y='105', width='420', height='55', as_='geometry')

sw_i = ET.SubElement(root, 'mxCell', id='sw_inner', parent='sw_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#1e40af;strokeWidth=2;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最内层：核心控制与预测算法</b><br><font style="font-size:9px;color:#475569;">Klippy 主进程 · CoreXY 运动学规划 · NMPC 温控 · 输入整形</font>', vertex='1')
ET.SubElement(sw_i, 'mxGeometry', x='40', y='175', width='420', height='65', as_='geometry')

# Quadrant 2: Electrical System (Top-Right)
elec_group = ET.SubElement(root, 'mxCell', id='elec_group', parent='1', style='swimlane;startSize=24;horizontal=0;fillColor=#fef3c7;strokeColor=#b45309;fontSize=11;fontStyle=1;fontColor=#92400e;html=1;', value='电气系统 (Electrical System)', vertex='1')
ET.SubElement(elec_group, 'mxGeometry', x='660', y='80', width='480', height='260', as_='geometry')

elec_o = ET.SubElement(root, 'mxCell', id='elec_outer', parent='elec_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#b45309;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最外层：电源隔离与保护</b><br><font style="font-size:9px;color:#475569;">明纬 48V 电机供电 · 24V 逻辑供电 · UPS 断电续打</font>', vertex='1')
ET.SubElement(elec_o, 'mxGeometry', x='20', y='35', width='420', height='55', as_='geometry')

elec_m = ET.SubElement(root, 'mxCell', id='elec_mid', parent='elec_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#b45309;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>中间层：步进驱动与总线传输</b><br><font style="font-size:9px;color:#475569;">雷赛 CL57C 闭环驱动器 · CAN 总线链路 · SSR 继电器</font>', vertex='1')
ET.SubElement(elec_m, 'mxGeometry', x='20', y='105', width='420', height='55', as_='geometry')

elec_i = ET.SubElement(root, 'mxCell', id='elec_inner', parent='elec_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#b45309;strokeWidth=2;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最内层：分布式微控制器核</b><br><font style="font-size:9px;color:#475569;">RK3588 上位机 · STM32H7 主控板 · RP2040 工具板</font>', vertex='1')
ET.SubElement(elec_i, 'mxGeometry', x='20', y='175', width='420', height='65', as_='geometry')

# Quadrant 3: Mechanical System (Bottom-Right)
mech_group = ET.SubElement(root, 'mxCell', id='mech_group', parent='1', style='swimlane;startSize=24;horizontal=0;fillColor=#eceff1;strokeColor=#455a64;fontSize=11;fontStyle=1;fontColor=#37474f;html=1;', value='机械系统 (Mechanical System)', vertex='1')
ET.SubElement(mech_group, 'mxGeometry', x='660', y='560', width='480', height='260', as_='geometry')

mech_o = ET.SubElement(root, 'mxCell', id='mech_outer', parent='mech_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#455a64;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最外层：高温封闭机柜与隔热</b><br><font style="font-size:9px;color:#475569;">钣金骨架外壳 · 气凝胶绝热保温层 (200°C腔温)</font>', vertex='1')
ET.SubElement(mech_o, 'mxGeometry', x='20', y='35', width='420', height='55', as_='geometry')

mech_m = ET.SubElement(root, 'mxCell', id='mech_mid', parent='mech_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#455a64;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>中间层：平面运动与柔性隔热</b><br><font style="font-size:9px;color:#475569;">CoreXY 平面导轨机构 · 柔性 Z 字形风琴罩防护</font>', vertex='1')
ET.SubElement(mech_m, 'mxGeometry', x='20', y='105', width='420', height='55', as_='geometry')

mech_i = ET.SubElement(root, 'mxCell', id='mech_inner', parent='mech_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#455a64;strokeWidth=2;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最内层：核心成形与执行终端</b><br><font style="font-size:9px;color:#475569;">水风组合式高温热端 (500°C) · Z 轴滚珠丝杠升降台</font>', vertex='1')
ET.SubElement(mech_i, 'mxGeometry', x='20', y='175', width='420', height='65', as_='geometry')

# Quadrant 4: Sensing System (Bottom-Left)
sens_group = ET.SubElement(root, 'mxCell', id='sens_group', parent='1', style='swimlane;startSize=24;horizontal=0;fillColor=#e8f5e9;strokeColor=#16a34a;fontSize=11;fontStyle=1;fontColor=#166534;html=1;', value='传感系统 (Sensing System)', vertex='1')
ET.SubElement(sens_group, 'mxGeometry', x='60', y='560', width='480', height='260', as_='geometry')

sens_o = ET.SubElement(root, 'mxCell', id='sens_outer', parent='sens_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#16a34a;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最外层：环境与安全散点监测</b><br><font style="font-size:9px;color:#475569;">常温电气柜温升监测 · 光电限位 · 耗材断丝检测</font>', vertex='1')
ET.SubElement(sens_o, 'mxGeometry', x='40', y='35', width='420', height='55', as_='geometry')

sens_m = ET.SubElement(root, 'mxCell', id='sens_mid', parent='sens_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#16a34a;strokeWidth=1.5;fontSize=10;fontColor=#0f172a;align=center;', value='<b>中间层：全域热场与信号转换</b><br><font style="font-size:9px;color:#475569;">12 路角部热电偶 · S16TC Modbus 采集 · 24位高精度 ADC</font>', vertex='1')
ET.SubElement(sens_m, 'mxGeometry', x='40', y='105', width='420', height='55', as_='geometry')

sens_i = ET.SubElement(root, 'mxCell', id='sens_inner', parent='sens_group', style='rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#16a34a;strokeWidth=2;fontSize=10;fontColor=#0f172a;align=center;', value='<b>最内层：核心闭环状态感知</b><br><font style="font-size:9px;color:#475569;">PT1000 喷头温控反馈 · 串联共位挤出力/压降传感器</font>', vertex='1')
ET.SubElement(sens_i, 'mxGeometry', x='40', y='175', width='420', height='65', as_='geometry')

# Format XML
xml_str = minidom.parseString(ET.tostring(mxfile, encoding='utf-8')).toprettyxml(indent='  ')
os.makedirs('Figure/diagram', exist_ok=True)
os.makedirs('latex/fig/chapter2', exist_ok=True)

with open('Figure/diagram/高温3D打印机_系统总体构成图_四扇区.drawio', 'w', encoding='utf-8') as f:
    f.write(xml_str)
print("Saved draw.io XML to Figure/diagram/高温3D打印机_系统总体构成图_四扇区.drawio")

# 2. Render PNG/JPG using PIL
width, height = 2400, 1800
img = Image.new('RGB', (width, height), color='#f8fafc')
draw = ImageDraw.Draw(img)

# Load font
try:
    font_title = ImageFont.truetype("simhei.ttf", 42)
    font_header = ImageFont.truetype("simhei.ttf", 32)
    font_bold = ImageFont.truetype("simhei.ttf", 26)
    font_sub = ImageFont.truetype("simsun.ttc", 22)
except Exception:
    font_title = ImageFont.load_default()
    font_header = ImageFont.load_default()
    font_bold = ImageFont.load_default()
    font_sub = ImageFont.load_default()

# Title
draw.text((width//2, 80), "高温FFF 3D打印机系统总体构成（四扇区拓扑）", font=font_title, fill='#0f172a', anchor='mm')

def draw_pil_card(x, y, w, h, title, outer_t, mid_t, inner_t, bg_color, border_color):
    # Outer container
    draw.rounded_rectangle([x, y, x+w, y+h], radius=20, fill=bg_color, outline=border_color, width=4)
    draw.text((x + 30, y + 40), title, font=font_header, fill=border_color)
    
    # Layer 1
    draw.rounded_rectangle([x + 30, y + 90, x + w - 30, y + 190], radius=12, fill='#ffffff', outline=border_color, width=2)
    draw.text((x + 50, y + 115), outer_t[0], font=font_bold, fill='#0f172a')
    draw.text((x + 50, y + 155), outer_t[1], font=font_sub, fill='#475569')

    # Layer 2
    draw.rounded_rectangle([x + 30, y + 210, x + w - 30, y + 310], radius=12, fill='#ffffff', outline=border_color, width=2)
    draw.text((x + 50, y + 235), mid_t[0], font=font_bold, fill='#0f172a')
    draw.text((x + 50, y + 275), mid_t[1], font=font_sub, fill='#475569')

    # Layer 3
    draw.rounded_rectangle([x + 30, y + 330, x + w - 30, y + 450], radius=12, fill='#ffffff', outline=border_color, width=3)
    draw.text((x + 50, y + 355), inner_t[0], font=font_bold, fill='#0f172a')
    draw.text((x + 50, y + 395), inner_t[1], font=font_sub, fill='#475569')

# Q1: Software (Top-Left)
draw_pil_card(100, 160, 1050, 480, "软件系统 (Software System)",
              ("最外层：人机交互与网关", "Mainsail / Fluidd Web UI · G代码解析 · Moonraker API"),
              ("中间层：系统服务与通信 IPC", "Armbian Linux · Unix Domain Socket · printer.cfg 配置"),
              ("最内层：核心控制与预测算法", "Klippy 主进程 · CoreXY 运动学规划 · NMPC 温控 · 输入整形"),
              "#f0f9ff", "#0288d1")

# Q2: Electrical (Top-Right)
draw_pil_card(1250, 160, 1050, 480, "电气系统 (Electrical System)",
              ("最外层：电源隔离与保护", "明纬 48V 电机供电 · 24V 逻辑供电 · UPS 断电续打"),
              ("中间层：步进驱动与总线传输", "雷赛 CL57C 闭环驱动器 · CAN 总线链路 · SSR 继电器"),
              ("最内层：分布式微控制器核", "RK3588 上位机 · STM32H7 主控板 · RP2040 工具板"),
              "#fffbe6", "#d97706")

# Q3: Sensing (Bottom-Left)
draw_pil_card(100, 1150, 1050, 480, "传感系统 (Sensing System)",
              ("最外层：环境与安全散点监测", "常温电气柜温升监测 · 光电限位 · 耗材断丝检测"),
              ("中间层：全域热场与信号转换", "12 路角部热电偶 · S16TC Modbus 采集 · 24位高精度 ADC"),
              ("最内层：核心闭环状态感知", "PT1000 喷头温控反馈 · 串联共位挤出力/压降传感器"),
              "#f6ffed", "#388e3c")

# Q4: Mechanical (Bottom-Right)
draw_pil_card(1250, 1150, 1050, 480, "机械系统 (Mechanical System)",
              ("最外层：高温封闭机柜与隔热", "钣金骨架外壳 · 气凝胶绝热保温层 (200°C腔温)"),
              ("中间层：平面运动与柔性隔热", "CoreXY 平面导轨机构 · 柔性 Z 字形风琴罩防护"),
              ("最内层：核心成形与执行终端", "水风组合式高温热端 (500°C) · Z 轴滚珠丝杠升降台"),
              "#f8fafc", "#455a64")

# Center Box: Printer Body
draw.rounded_rectangle([920, 750, 1480, 1030], radius=25, fill='#1e293b', outline='#0f172a', width=5)
draw.text((1200, 840), "高温 FFF 3D 打印机本体", font=font_header, fill='#ffffff', anchor='mm')
draw.text((1200, 940), "(物理架构与控制中枢)", font=font_bold, fill='#94a3b8', anchor='mm')

png_path = 'latex/fig/chapter2/系统组成图_四扇区.png'
jpg_path = 'latex/fig/chapter2/系统组成图_四扇区.jpg'

img.save(png_path, 'PNG')
img.save(jpg_path, 'JPEG', quality=95)

print(f"Saved PNG image to {png_path}")
print(f"Saved JPG image to {jpg_path}")

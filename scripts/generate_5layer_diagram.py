import os
import xml.etree.ElementTree as ET
from xml.dom import minidom

def create_5layer_drawio():
    mxfile = ET.Element('mxfile', {
        'host': 'Electron',
        'modified': '2026-08-05T00:00:00.000Z',
        'agent': 'Mozilla/5.0',
        'version': '21.6.8',
        'type': 'device'
    })
    
    diagram = ET.SubElement(mxfile, 'diagram', {
        'id': 'five-layer-architecture',
        'name': '高温FFF3D打印机_控制系统五层架构图'
    })
    
    graph_model = ET.SubElement(diagram, 'mxGraphModel', {
        'dx': '1200', 'dy': '1000', 'grid': '1', 'gridSize': '10',
        'guides': '1', 'tooltips': '1', 'connect': '1', 'arrows': '1',
        'fold': '1', 'page': '1', 'pageScale': '1', 'pageWidth': '1100',
        'pageHeight': '880', 'math': '0', 'shadow': '0'
    })
    
    root = ET.SubElement(graph_model, 'root')
    
    ET.SubElement(root, 'mxCell', {'id': '0'})
    ET.SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})
    
    # Layer definitions
    layers_data = [
        {
            'id': 'layer5',
            'title': '5. 用户交互层 (User Interface Layer)',
            'y': 40, 'height': 110,
            'fill': '#E1F5FE', 'stroke': '#0288D1', 'fontColor': '#01579B',
            'cards': [
                {'title': 'Web 控制台', 'desc': 'Mainsail / Fluidd 界面\n实时状态监控 & 参数配置', 'x': 60, 'w': 280},
                {'title': '切片前处理系统', 'desc': 'OrcaSlicer / PrusaSlicer\nG-code 生成与特征注解', 'x': 410, 'w': 280},
                {'title': '远程控制与云端客户端', 'desc': 'RESTful API / WebSocket\n多终端协同与远程运维', 'x': 760, 'w': 280}
            ]
        },
        {
            'id': 'layer4',
            'title': '4. 上位机管理与算法控制层 (Host / Algorithm Layer)',
            'y': 190, 'height': 140,
            'fill': '#EDE7F6', 'stroke': '#512DA8', 'fontColor': '#311B92',
            'cards': [
                {'title': 'RK3588 高性能上位机系统', 'desc': 'Linux OS 环境\nMoonraker Web API 服务\n文件解析与任务调度管理', 'x': 60, 'w': 340},
                {'title': 'Klipper Host 核心进程 (Klippy) & 高级算法集', 'desc': '• NMPC 热端温度预测控制算法    • 高阶运动规划与加速度插补\n• 共振抑制 (Input Shaping) 滤波    • 挤出压力提前 (Pressure Advance)', 'x': 440, 'w': 600}
            ]
        },
        {
            'id': 'layer3',
            'title': '3. 下位机实时控制与固件层 (Firmware / MCU Layer)',
            'y': 370, 'height': 120,
            'fill': '#E0F2F1', 'stroke': '#00796B', 'fontColor': '#004D40',
            'cards': [
                {'title': 'STM32H7 主控板固件', 'desc': 'Kalico 定制增强分支\n实时 step-compress 步进脉冲解算\n多路 PWM 加热与电机驱动使能', 'x': 60, 'w': 460},
                {'title': 'RP2040 工具板固件 & 扩展通信栈', 'desc': 'CAN / USB 总线分布式通信节点\nModbus RTU 16通道热电偶驱动协议栈\n局域高频传感器数据打包透传', 'x': 580, 'w': 460}
            ]
        },
        {
            'id': 'layer2',
            'title': '2. 电气与传感层 (Electrical & Sensing Layer)',
            'y': 530, 'height': 140,
            'fill': '#FFF3E0', 'stroke': '#F57C00', 'fontColor': '#E65100',
            'cards': [
                {'title': '电气驱动与加热执行系统', 'desc': '• 雷赛 CL57C 闭环步进驱动器 & 57CME 闭环步进电机\n• 双路 600W 高功率开关电源 (48V / 24V)\n• 大功率固态继电器 (SSR) & 腔室 PTC / 热床加热板', 'x': 60, 'w': 460},
                {'title': '全域传感与数据采集网络', 'desc': '• S16TC 16通道 Modbus 高温热电偶采集板\n• 热端高精度二线制 PT1000 铂电阻传感器\n• 共位差分式挤出力传感器 & 腔体/设备区温度节点', 'x': 580, 'w': 460}
            ]
        },
        {
            'id': 'layer1',
            'title': '1. 机械物理与热管理层 (Mechanical & Thermal Layer)',
            'y': 710, 'height': 130,
            'fill': '#ECEFF1', 'stroke': '#455A64', 'fontColor': '#263238',
            'cards': [
                {'title': '高动态机械运动结构', 'desc': '• CoreXY 低惯量自平衡平面运动机构 (高精度导轨/皮带)\n• Z 轴三点联动自动调平升降床台\n• 高刚性工业级铝合金整体外框架', 'x': 60, 'w': 460},
                {'title': '多级物理防护与四温区隔热体系', 'desc': '• 双喷头水冷热端总成 (阻断温区Ⅰ→Ⅲ 轴向导热)\n• Z字形柔性风琴罩隔离层 (阻断温区Ⅱ→Ⅲ 对流侵蚀)\n• 全封闭双层气凝胶包覆腔体 (阻断温区Ⅱ→外界 热散失)', 'x': 580, 'w': 460}
            ]
        }
    ]
    
    # Render Layers & Cards
    cell_id = 10
    for layer in layers_data:
        # Layer Header / Background
        bg_style = f"shape=swimlane;whiteSpace=wrap;html=1;childLayout=stackLayout;horizontal=1;startSize=30;horizontalStack=0;fillColor={layer['fill']};strokeColor={layer['stroke']};fontColor={layer['fontColor']};fontStyle=1;fontSize=14;rounded=1;arcSize=4;"
        bg_cell = ET.SubElement(root, 'mxCell', {
            'id': f"layer_{layer['id']}",
            'value': layer['title'],
            'style': bg_style,
            'vertex': '1', 'parent': '1'
        })
        ET.SubElement(bg_cell, 'mxGeometry', {
            'x': '40', 'y': str(layer['y']),
            'width': '1020', 'height': str(layer['height']),
            'as': 'geometry'
        })
        
        # Cards inside layer
        for card in layer['cards']:
            cell_id += 1
            card_style = f"rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor={layer['stroke']};strokeWidth=1.5;align=center;verticalAlign=top;spacingTop=6;shadow=0;"
            card_val = f"<b><font color='{layer['fontColor']}' style='font-size: 13px;'>{card['title']}</font></b><hr style='margin:4px 0;'><font color='#333333' style='font-size: 11px;'>{card['desc'].replace(chr(10), '<br>')}</font>"
            
            card_cell = ET.SubElement(root, 'mxCell', {
                'id': f"card_{cell_id}",
                'value': card_val,
                'style': card_style,
                'vertex': '1', 'parent': f"layer_{layer['id']}"
            })
            ET.SubElement(card_cell, 'mxGeometry', {
                'x': str(card['x']), 'y': '38',
                'width': str(card['w']), 'height': str(layer['height'] - 48),
                'as': 'geometry'
            })
            
    # Connectors between layers
    connectors = [
        {'from': 'layer_layer5', 'to': 'layer_layer4', 'label': 'HTTP / WebSocket 通信 (指令下发 & 状态流推送)', 'y_mid': 165},
        {'from': 'layer_layer4', 'to': 'layer_layer3', 'label': 'Unix Socket / USB 高速虚拟串口 (G-code 向量 / 步进批处理)', 'y_mid': 345},
        {'from': 'layer_layer3', 'to': 'layer_layer2', 'label': 'GPIO / PWM / ADC / RS485 / CAN 总线 (脉冲驱动 & 多源传感采集)', 'y_mid': 505},
        {'from': 'layer_layer2', 'to': 'layer_layer1', 'label': '物理电能驱动 / 机械力学作用 / 热能传导与场分布', 'y_mid': 685}
    ]
    
    for conn in connectors:
        cell_id += 1
        edge_style = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=classic;startArrow=classic;strokeColor=#555555;strokeWidth=2;fontSize=11;fontColor=#444444;labelBackgroundColor=#FFFFFF;labelBorderColor=#CCCCCC;"
        edge_cell = ET.SubElement(root, 'mxCell', {
            'id': f"conn_{cell_id}",
            'value': conn['label'],
            'style': edge_style,
            'edge': '1', 'parent': '1',
            'source': conn['from'], 'target': conn['to']
        })
        ET.SubElement(edge_cell, 'mxGeometry', {'relative': '1', 'as': 'geometry'})

    # Write prettified XML
    raw_str = ET.tostring(mxfile, encoding='utf-8')
    parsed = minidom.parseString(raw_str)
    pretty_xml = parsed.toprettyxml(indent='  ')
    
    # Fix xml header
    lines = pretty_xml.split('\n')
    if lines[0].startswith('<?xml'):
        lines = lines[1:]
    pretty_xml = '\n'.join(lines)
    
    os.makedirs('Figure/diagram', exist_ok=True)
    out_path = 'Figure/diagram/高温3D打印机_系统总体构成图_五层架构.drawio'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(pretty_xml)
        
    print(f"Successfully generated Draw.io XML at: {out_path}")

if __name__ == '__main__':
    create_5layer_drawio()

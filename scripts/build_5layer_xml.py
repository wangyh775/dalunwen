import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom
import os

def build_5layer_drawio(out_path):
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
    
    # Expanded Canvas size to 1360 x 1200 to allow smooth outer corridor routing for feedback lines
    model = ET.SubElement(diagram, 'mxGraphModel', {
        'dx': '1400', 'dy': '1200', 'grid': '1', 'gridSize': '10',
        'guides': '1', 'tooltips': '1', 'connect': '1', 'arrows': '1',
        'fold': '1', 'page': '1', 'pageScale': '1',
        'pageWidth': '1360', 'pageHeight': '1200',
        'math': '0', 'shadow': '0'
    })
    
    root = ET.SubElement(model, 'root')
    
    # Base cells
    ET.SubElement(root, 'mxCell', {'id': '0'})
    ET.SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})
    
    node_id_seq = 10
    def get_id(prefix):
        nonlocal node_id_seq
        node_id_seq += 1
        return f"{prefix}_{node_id_seq}"
    
    # Strict 3-column x & width parameters for flawless vertical grid alignment
    # Swimlane width = 1220, inner padding = 20, col gaps = 20
    # Col 1: x=25, w=380
    # Col 2: x=420, w=380
    # Col 3: x=815, w=380
    C1_X, C1_W = 25, 380
    C2_X, C2_W = 420, 380
    C3_X, C3_W = 815, 380

    layers_data = [
        {
            'id': 'layer5',
            'title': '5. 用户交互层 (User Interface Layer)',
            'bg': '#E1F5FE', 'stroke': '#0288D1', 'font': '#01579B',
            'y': 40, 'h': 155,
            'cards': [
                {'id': 'card_5_1', 'title': 'Web 控制台前端', 'sub': 'Mainsail / Fluidd 界面\n• 实时 G-code / 温度轨迹流渲染\n• 打印参数在线配置与交互', 'x': C1_X, 'y': 38, 'w': C1_W, 'h': 100},
                {'id': 'card_5_2', 'title': '切片前处理系统', 'sub': 'OrcaSlicer / PrusaSlicer\n• G-code 生成与自定义特征宏注解\n• 分层轨迹 / 速度 / 温度规划', 'x': C2_X, 'y': 38, 'w': C2_W, 'h': 100},
                {'id': 'card_5_3', 'title': '远程控制与 API 客户端', 'sub': 'RESTful / WebSocket 接口\n• 多终端协同与远程运维\n• 传感器高频数据流式订阅', 'x': C3_X, 'y': 38, 'w': C3_W, 'h': 100},
            ]
        },
        {
            'id': 'layer4',
            'title': '4. 上位机管理与核心算法控制层 (Host Management & Algorithm Layer)',
            'bg': '#EDE7F6', 'stroke': '#512DA8', 'font': '#311B92',
            'y': 230, 'h': 210,
            'cards': [
                {'id': 'card_4_1', 'title': 'RK3588 高性能上位机系统', 'sub': 'Ubuntu Linux 操作系统\n• Moonraker Web API 服务\n• 任务调度与打印文件解析\n• 虚拟串口 (Unix Socket) 高速通信', 'x': C1_X, 'y': 38, 'w': C1_W, 'h': 155},
                {'id': 'card_4_2', 'title': 'Klipper Host 核心规划引擎', 'sub': 'Klippy 调度线程\n• 高阶运动规划与 S 曲线加减速\n• step-compress 步进指令批生成\n• 多轴协同运动学解算 (CoreXY)', 'x': C2_X, 'y': 38, 'w': C2_W, 'h': 155},
                {'id': 'card_4_3', 'title': '高级状态估计与温控算法集', 'sub': '• NMPC 热端温度模型预测控制算法\n• EKF 熔体真实温度虚拟传感估计器\n• Input Shaping 3D 共振抑制滤波\n• Pressure Advance 挤出压力提前补偿', 'x': C3_X, 'y': 38, 'w': C3_W, 'h': 155},
            ]
        },
        {
            'id': 'layer3',
            'title': '3. 下位机实时控制与分布式固件层 (Firmware & Real-Time MCU Layer)',
            'bg': '#E0F2F1', 'stroke': '#00796B', 'font': '#004D40',
            'y': 475, 'h': 185,
            'cards': [
                {'id': 'card_3_1', 'title': 'STM32H723 核心主控板固件', 'sub': 'Kalico 定制增强分支\n• 微秒级 step-compress 定时器脉冲\n• 多路高频 PWM 加热 & 驱动使能调度\n• 硬件关断与多重过温安全保护逻辑', 'x': C1_X, 'y': 38, 'w': C1_W, 'h': 130},
                {'id': 'card_3_2', 'title': 'RP2040 工具板固件 (Toolhead MCU)', 'sub': 'CAN 总线分布式从节点\n• 喷头端挤出/热端局域高频控制\n• 共位挤出力传感器信号前置放大\n• PT1000 铂电阻信号采集与调理', 'x': C2_X, 'y': 38, 'w': C2_W, 'h': 130},
                {'id': 'card_3_3', 'title': '总线通信与扩展协议栈', 'sub': '• CAN Bus 高速通信 (1Mbps 拓扑)\n• Modbus-RTU 工业串口总线协议\n• 高频传感器数据打包与透明传输', 'x': C3_X, 'y': 38, 'w': C3_W, 'h': 130},
            ]
        },
        {
            'id': 'layer2',
            'title': '2. 电气驱动与全域传感采集层 (Electrical Drive & Sensing Network Layer)',
            'bg': '#FFF3E0', 'stroke': '#F57C00', 'font': '#E65100',
            'y': 695, 'h': 210,
            'cards': [
                {'id': 'card_2_1', 'title': '闭环运动驱动系统', 'sub': '• 雷赛 CL57C 工业级闭环步进驱动器 (×4)\n• 57CME 闭环步进电机 (带光电编码器)\n• Z 轴三点独立联动自动调平驱动', 'x': C1_X, 'y': 38, 'w': C1_W, 'h': 155},
                {'id': 'card_2_2', 'title': '电源管理与大功率加热执行器', 'sub': '• 独立隔离电源: 48V (电机) / 24V (主板/风扇)\n• 交流固态继电器 (SSR ×2) 零交叉触发\n• 220V 硅胶大功率热床 & 800W 腔体 PTC', 'x': C2_X, 'y': 38, 'w': C2_W, 'h': 155},
                {'id': 'card_2_3', 'title': '全域传感器与数据采集阵列', 'sub': '• S16TC 16通道 K型热电偶采集模块\n• 喷头二线制 PT1000 铂电阻 (0~500℃)\n• 共位差分式挤出力传感器 (NMPC 反馈)\n• NTC 腔体/水冷/设备区多点温度节点', 'x': C3_X, 'y': 38, 'w': C3_W, 'h': 155},
            ]
        },
        {
            'id': 'layer1',
            'title': '1. 机械物理与四温区热管理层 (Mechanical System & Four-Zone Thermal Layer)',
            'bg': '#ECEFF1', 'stroke': '#455A64', 'font': '#263238',
            'y': 940, 'h': 210,
            'cards': [
                {'id': 'card_1_1', 'title': '高动态机械运动机构', 'sub': '• CoreXY 低惯量自平衡平面运动结构\n• 工业级高精度双轴线轨 & 20GT 同步带\n• 高刚性整体铝型材重型外框架结构', 'x': C1_X, 'y': 38, 'w': C1_W, 'h': 155},
                {'id': 'card_1_2', 'title': '四温区隔热与物理防护体系', 'sub': '• 双喷头水冷热端总成 (阻断温区Ⅰ→Ⅲ 轴向热传导)\n• Z字形柔性风琴罩隔离层 (阻断温区Ⅱ→Ⅲ 对流侵蚀)\n• 全封闭双层气凝胶包覆舱体 (阻断温区Ⅱ→外界 热散失)', 'x': C2_X, 'y': 38, 'w': C2_W, 'h': 155},
                {'id': 'card_1_3', 'title': '主动水冷与环境散热循环', 'sub': '• 双回路工业级水冷散热泵站\n• 大面积冷排散热风扇组与水流计\n• 驱动器/主板电气舱强制风冷风道', 'x': C3_X, 'y': 38, 'w': C3_W, 'h': 155},
            ]
        }
    ]
    
    # Render swimlanes and cards
    for layer in layers_data:
        lid = layer['id']
        style = (f"shape=swimlane;whiteSpace=wrap;html=1;childLayout=stackLayout;horizontal=1;"
                 f"startSize=32;horizontalStack=0;fillColor={layer['bg']};strokeColor={layer['stroke']};"
                 f"fontColor={layer['font']};fontStyle=1;fontSize=14;rounded=1;arcSize=3;strokeWidth=2;")
        
        swimlane = ET.SubElement(root, 'mxCell', {
            'id': lid, 'value': layer['title'],
            'style': style, 'vertex': '1', 'parent': '1'
        })
        ET.SubElement(swimlane, 'mxGeometry', {
            'x': '40', 'y': str(layer['y']),
            'width': '1220', 'height': str(layer['h']),
            'as': 'geometry'
        })
        
        for card in layer['cards']:
            cid = card['id']
            text_val = (f"<b><font color='{layer['font']}' style='font-size: 13px;'>{card['title']}</font></b>"
                        f"<hr style='margin:4px 0; border:0; border-top:1px solid {layer['stroke']}'>"
                        f"<font color='#333333' style='font-size: 11px;'>{card['sub'].replace(chr(10), '<br>')}</font>")
            
            card_style = (f"rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor={layer['stroke']};"
                          f"strokeWidth=1.5;align=left;verticalAlign=top;spacingTop=6;spacingLeft=10;"
                          f"spacingRight=10;shadow=0;")
            
            cnode = ET.SubElement(root, 'mxCell', {
                'id': cid, 'value': text_val,
                'style': card_style, 'vertex': '1', 'parent': lid
            })
            ET.SubElement(cnode, 'mxGeometry', {
                'x': str(card['x']), 'y': str(card['y']),
                'width': str(card['w']), 'height': str(card['h']),
                'as': 'geometry'
            })
            
    # Standard layer-to-layer bus connectors
    connectors = [
        {
            'src': 'layer5', 'target': 'layer4',
            'label': 'HTTP / WebSocket API 双向通信流 (任务指令下发 / 状态 & 传感器数据实时流式推送)',
            'color': '#0288D1',
            'startArrow': 'classic', 'endArrow': 'classic'
        },
        {
            'src': 'layer4', 'target': 'layer3',
            'label': 'Unix Socket / 高速虚拟串口 (G-code 运动向量 / step-compress 步进批处理指令流)',
            'color': '#512DA8',
            'startArrow': 'classic', 'endArrow': 'classic'
        },
        {
            'src': 'layer3', 'target': 'layer2',
            'label': 'CAN Bus / RS485 / GPIO / PWM (实时步进驱动脉冲 / 16通道热电偶 & 挤出力高频数据流)',
            'color': '#00796B',
            'startArrow': 'classic', 'endArrow': 'classic'
        },
        {
            'src': 'layer2', 'target': 'layer1',
            'label': '物理电能驱动 / 机械力学闭环作用 / 四温区热能对流与传导场',
            'color': '#F57C00',
            'startArrow': 'classic', 'endArrow': 'classic'
        }
    ]
    
    for conn in connectors:
        cid = get_id('conn')
        cstyle = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
                  f"startArrow={conn['startArrow']};endArrow={conn['endArrow']};strokeColor={conn['color']};"
                  f"strokeWidth=2;fontSize=11;fontColor=#333333;labelBackgroundColor=#FFFFFF;labelBorderColor={conn['color']};")
        
        edge = ET.SubElement(root, 'mxCell', {
            'id': cid, 'value': conn['label'],
            'style': cstyle, 'edge': '1', 'parent': '1',
            'source': conn['src'], 'target': conn['target']
        })
        ET.SubElement(edge, 'mxGeometry', {
            'relative': '1', 'as': 'geometry'
        })

    # High-precision outer corridor feedback edge (Purple Dashed Line)
    # Routing from card_2_3 right outer side (x=1245, y=770) -> outer gap (x=1295) -> up to card_4_3 right side (y=345)
    fb_edge_style = ("edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
                     "startArrow=none;endArrow=classic;strokeColor=#6B21A8;strokeWidth=2.5;dashed=1;"
                     "fontSize=11;fontColor=#6B21A8;fontStyle=1;labelBackgroundColor=#FFFFFF;labelBorderColor=#6B21A8;")
    
    fb_edge = ET.SubElement(root, 'mxCell', {
        'id': get_id('fb_conn'),
        'value': 'EKF / NMPC 实时测量温度与挤出力高频反馈闭环',
        'style': fb_edge_style, 'edge': '1', 'parent': '1',
        'source': 'card_2_3', 'target': 'card_4_3'
    })
    
    edge_geom = ET.SubElement(fb_edge, 'mxGeometry', {
        'relative': '1', 'as': 'geometry'
    })
    
    # Outer corridor waypoints: exit card_2_3 to right (x=1295), go up, enter card_4_3 from right
    pts = ET.SubElement(edge_geom, 'Array', {'as': 'points'})
    ET.SubElement(pts, 'mxPoint', {'x': '1295', 'y': '770'})
    ET.SubElement(pts, 'mxPoint', {'x': '1295', 'y': '345'})

    # Pretty format XML
    raw_str = ET.tostring(mxfile, encoding='utf-8')
    parsed = minidom.parseString(raw_str)
    pretty_xml = parsed.toprettyxml(indent='  ')
    
    lines = pretty_xml.split('\n')
    if lines[0].startswith('<?xml'):
        pretty_xml = '\n'.join(lines[1:])
        
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(pretty_xml.strip() + '\n')
    print(f"Generated successfully with outer corridor routing: {out_path}")

if __name__ == '__main__':
    build_5layer_drawio("Figure/diagram/高温3D打印机_系统总体构成图_五层架构.drawio")

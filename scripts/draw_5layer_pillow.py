import os
from PIL import Image, ImageDraw, ImageFont

def draw_fine_5layer_diagram(out_path):
    W, H = 2400, 1800
    img = Image.new('RGB', (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Fonts
    try:
        font_main = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 40)
        font_layer = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 30)
        font_title = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 22)
        font_body = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
        font_conn = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 20)
    except:
        font_main = ImageFont.load_default()
        font_layer = font_main
        font_title = font_main
        font_body = font_main
        font_conn = font_main

    # Definition of the 5 detailed layers
    layers = [
        {
            'name': '5.  用户交互层  (User Interface Layer)',
            'y': 50, 'h': 210,
            'bg': '#E1F5FE', 'border': '#0288D1', 'font_color': '#01579B',
            'cards': [
                ('Web 控制台\n(Mainsail / Fluidd)', '• 实时打印轨迹与状态监控\n• 参数在线微调与宏指令触发', 60, 720),
                ('切片前处理系统\n(OrcaSlicer / PrusaSlicer)', '• 三维模型切片与 G-code 生成\n• 风速/温度/速度特征注解', 830, 740),
                ('远程 API / 云端客户端\n(RESTful / WebSocket)', '• 多终端协同与局域网接入\n• 历史日志与设备健康监控', 1620, 720)
            ]
        },
        {
            'name': '4.  上位机管理与算法控制层  (Host / Algorithm Layer)',
            'y': 340, 'h': 290,
            'bg': '#EDE7F6', 'border': '#512DA8', 'font_color': '#311B92',
            'cards': [
                ('RK3588 高性能上位机硬件', '• 8核 64位 ARM 处理器\n• Linux OS 实时内核运行环境', 60, 520),
                ('Moonraker Web API 服务', '• 异步 HTTP/WebSocket 接口\n• 任务队列与切片文件解析管理', 610, 530),
                ('Klippy 核心调度引擎', '• 运动路径规划与二次插补\n• 极简指令分发与时间同步', 1170, 540),
                ('高级控制算法库', '• NMPC 喷头温度预测控制\n• 输入整形 (Input Shaping) 滤波\n• 挤出压力提前 (PA) 动态补偿', 1740, 600)
            ]
        },
        {
            'name': '3.  下位机实时控制与固件层  (Firmware / MCU Layer)',
            'y': 710, 'h': 270,
            'bg': '#E0F2F1', 'border': '#00796B', 'font_color': '#004D40',
            'cards': [
                ('STM32H7 主控板固件', '• Kalico 定制增强分支\n• 多轴脉冲定时器解算\n• 基础 PID 温控与急停保护', 60, 520),
                ('RP2040 工具板固件', '• 双核 133MHz 移动节点\n• 喷头局部传感器信号调理\n• CAN 总线协议数据打包', 610, 530),
                ('step-compress 步进引擎', '• 实时脉冲流解压缩\n• 纳秒级脉冲硬件定时输出\n• 运动电机多轴同步协同', 1170, 540),
                (' Modbus RTU 驱动栈', '• RS485 异步串行通信栈\n• 16通道热电偶高频轮询\n• 数据校验与抗干扰滤波', 1740, 600)
            ]
        },
        {
            'name': '2.  电气与传感层  (Electrical & Sensing Layer)',
            'y': 1060, 'h': 330,
            'bg': '#FFF3E0', 'border': '#F57C00', 'font_color': '#E65100',
            'cards': [
                ('闭环电机驱动单元', '• 雷赛 CL57C 闭环驱动器\n• 57CME 闭环步进电机\n• 1000线编码器位置反馈', 60, 520),
                ('强电供电与加热执行', '• 双路 600W 开关电源 (48V/24V)\n• SSR 固态继电器隔离驱动\n• 220V热床 & 腔室PTC加热器', 610, 530),
                ('S16TC 多通道采集板', '• 16路 K型热电偶测量\n• 24位高精度 ADC 模数转换\n• 隔离防浪涌保护设计', 1170, 540),
                ('精细传感器反馈网络', '• 热端高精度 PT1000 铂电阻\n• 共位差分式挤出力传感器\n• 腔体/运动/电气区温控节点', 1740, 600)
            ]
        },
        {
            'name': '1.  机械物理与热管理层  (Mechanical & Thermal Layer)',
            'y': 1470, 'h': 270,
            'bg': '#ECEFF1', 'border': '#455A64', 'font_color': '#263238',
            'cards': [
                ('CoreXY 平面运动机构', '• 低惯量自平衡双带布局\n• 高精度直线导轨与滑车\n• 运动质量大幅消减', 60, 520),
                ('高刚性结构与调平床台', '• 工业级铝合金整体框架\n• Z轴三点联动调平机构\n• 重载滚珠丝杠传动', 610, 530),
                ('水冷热端与喉管隔离', '• Phaetus 水冷热端总成\n• 0.1mm 超薄喉管轴向阻断\n• 阻断温区Ⅰ→Ⅲ 传导', 1170, 540),
                ('全封闭保温与风琴罩', '• Z字形柔性风琴罩隔离层\n• 全封闭双层气凝胶包覆\n• 四温区物理解耦体系', 1740, 600)
            ]
        }
    ]

    # Draw each layer container and cards
    for ly in layers:
        y0 = ly['y']
        fill_rgb = tuple(int(ly['bg'][i:i+2], 16) for i in (1, 3, 5))
        stroke_rgb = tuple(int(ly['border'][i:i+2], 16) for i in (1, 3, 5))
        font_rgb = tuple(int(ly['font_color'][i:i+2], 16) for i in (1, 3, 5))
        
        # Layer outer container
        draw.rounded_rectangle([40, y0, 2360, y0 + ly['h']], radius=10, fill=fill_rgb, outline=stroke_rgb, width=3)
        # Layer title
        draw.text((60, y0 + 10), ly['name'], fill=font_rgb, font=font_layer)
        
        # Sub-cards inside
        for head, body, cx, cw in ly['cards']:
            cy = y0 + 55
            ch = ly['h'] - 75
            # Card background
            draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=8, fill='#FFFFFF', outline=stroke_rgb, width=2)
            # Card header line
            draw.text((cx + 15, cy + 10), head, fill=font_rgb, font=font_title)
            draw.line([(cx + 10, cy + 50), (cx + cw - 10, cy + 50)], fill=stroke_rgb, width=1)
            # Card body
            draw.text((cx + 15, cy + 60), body, fill='#444444', font=font_body)

    # Inter-layer connectors (Arrows + labels)
    connectors = [
        (275, 275, 'HTTP / WebSocket 协议 (G-code 传输、指令下发 & 状态流推送)'),
        (645, 645, 'Unix Socket / 高速虚拟串口 (虚拟步进批处理与时间同步)'),
        (1005, 1005, 'GPIO / PWM / ADC / RS485 / CAN 总线 (实时脉冲驱动 & 传感器数据采集)'),
        (1405, 1405, '物理电能驱动 / 电机力矩作用 / 气体对流与固热传导')
    ]
    
    for y_line, y_label, label in connectors:
        draw.line([(40, y_line), (2360, y_line)], fill='#555555', width=4)
        # Arrows at left and right
        draw.polygon([(40, y_line), (65, y_line - 10), (65, y_line + 10)], fill='#555555')
        draw.polygon([(2360, y_line), (2335, y_line - 10), (2335, y_line + 10)], fill='#555555')
        
        # Label box in center
        bbox = draw.textbbox((0, 0), label, font=font_conn)
        lw = bbox[2] - bbox[0] + 30
        lh = bbox[3] - bbox[1] + 12
        lx = (W - lw) // 2
        ly = y_label - lh // 2
        draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=6, fill='#FFFFFF', outline='#999999', width=2)
        draw.text((lx + 15, ly + 4), label, fill='#333333', font=font_conn)

    # Overall diagram title banner at bottom
    draw.rounded_rectangle([40, 1720, 2360, 1780], radius=8, fill='#1A237E', outline='#0D47A1', width=2)
    draw.text((800, 1730), '图 2.1  高温 FFF 3D 打印机控制系统五层架构图', fill='#FFFFFF', font=font_main)

    img.save(out_path, dpi=(300, 300))
    print(f"Exported fine diagram: {out_path} ({os.path.getsize(out_path) / 1024:.1f} KB)")

if __name__ == '__main__':
    os.makedirs('latex/fig/chapter2', exist_ok=True)
    draw_fine_5layer_diagram('latex/fig/chapter2/系统组成图_四扇区.png')

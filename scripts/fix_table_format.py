# -*- coding: utf-8 -*-

with open('latex/chapters/chapter1.tex', 'rb') as f:
    content = f.read().decode('utf-8')

old_table_start = r'\begin{table}[htbp]'
old_table_end = r'\end{table}'

idx_start = content.find(old_table_start)
idx_end = content.find(old_table_end, idx_start)

if idx_start != -1 and idx_end != -1:
    idx_end += len(old_table_end)
    
    new_table = r'''\begin{table}[htbp]
  \centering
  \caption{主流商业高温FFF 3D打印机与本论文系统参数与成本对比}
  \label{tab:market-compare}
  \fontsize{9pt}{12pt}\selectfont
  \begin{tabularx}{\textwidth}{l c c >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}X}
    \toprule
    \textbf{设备机型 / 方案} & \textbf{参考售价} & \makecell[c]{\textbf{喷头/热床/腔室}\\\textbf{最高温度}} & \textbf{控制系统架构与固件} & \textbf{系统开放性与算法扩展能力} \\
    \midrule
    远铸 FUNMAT PRO 610HT & ~150万元 & 500\degree C / 300\degree C / 50\degree C & 商业私有伺服控制系统 & 封闭黑箱，参数不可调，无法接入自定义算法 \\
    德国 BigRep ALTRA 280 & 100万元+ & 450\degree C / 180\degree C / 180\degree C & 商业工业级控制系统 & 封闭系统，硬件与软件均不可扩展 \\
    一迈 MAGIC-HT-MAX & ~40万元 & 500\degree C / 200\degree C / 150\degree C & STM32F4 + RK3588 (Marlin) & 商业定制，固件封闭，无法运行高级控制算法 \\
    兴秀 ibridger i341 & 20~30万元 & 440\degree C / 160\degree C / 125\degree C & ARM Cortex M3 + RK3288 & 商业封闭，无法提取高频数据或实现闭环 \\
    佰韧科技 BR-PEEK-4040 & 15.8万元 & 450\degree C / 120\degree C / 120\degree C & 商业集成控制板 & 封闭黑箱，无法修改底层控制策略 \\
    CreatBot PEEK-300 & 11.9万元 & 480\degree C / 200\degree C / 120\degree C & ATmega2560 (Marlin) & 8位MCU算力受限，无MPC/EKF算法支持 \\
    \midrule
    \textbf{本文设计系统} & \textbf{低成本开源} & \textbf{500\degree C / 200\degree C / 200\degree C} & \textbf{Klipper (RK3588 + STM32H7)} & \textbf{完全开源开放，支持EKF-NMPC温控与双传感闭环} \\
    \bottomrule
  \end{tabularx}
\end{table}'''

    new_content = content[:idx_start] + new_table + content[idx_end:]
    with open('latex/chapters/chapter1.tex', 'wb') as f:
        f.write(new_content.encode('utf-8'))
    print('Successfully fixed table')
else:
    print('Error: Could not find table')
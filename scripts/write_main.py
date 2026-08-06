# -*- coding: utf-8 -*-
import os

main_tex = r"""% !TEX program = xelatex
% !BIB program = biber
% 大连交通大学学术学位硕士学位论文LaTeX模板
\documentclass[12pt,a4paper,openany]{ctexbook}

\usepackage[top=2.5cm,bottom=2cm,left=2cm,right=2cm,headheight=14.5pt,headsep=0.5cm,footskip=1.0cm]{geometry}
\usepackage{fontspec}
\setmainfont{Times New Roman}
\usepackage{setspace}
\usepackage{fancyhdr}
\usepackage{amsmath,amssymb,mathtools}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{float}
\usepackage{caption}
\usepackage{subcaption}
\usepackage{xcolor}
\usepackage[colorlinks=true,linkcolor=black,citecolor=black,urlcolor=blue,bookmarks=true,bookmarksnumbered=true,pdfstartview=FitH]{hyperref}
\usepackage{cleveref}
\usepackage[backend=biber,style=gb7714-2025,gbpub=false,gbnamefmt=lowercase]{biblatex}
\addbibresource{references.bib}
\usepackage{enumitem}
\usepackage{longtable}
\usepackage{multirow}
\usepackage{makecell}
\usepackage{appendix}
\usepackage{pdfpages}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric,arrows.meta,positioning,calc,fit,backgrounds,matrix,decorations.pathreplacing,decorations.pathmorphing}

\ctexset{
  chapter={format=\centering\heiti\zihao{-3}\setstretch{1.5},nameformat={},titleformat={},number=\arabic{chapter},name={第,章},aftername=\hspace{1em},beforeskip=0pt,afterskip=11pt,fixskip=true},
  section={format=\heiti\zihao{4}\setstretch{1.5},beforeskip=6pt,afterskip=6pt},
  subsection={format=\heiti\zihao{-4}\setstretch{1.5},beforeskip=6pt,afterskip=6pt},
}

\setlength{\parindent}{2em}
\AtBeginDocument{\zihao{-4}\setstretch{1.25}}

\captionsetup{font={small},labelfont={bf},labelsep=space,justification=centering}
\captionsetup[figure]{name=图}
\captionsetup[table]{name=表}
\renewcommand{\thefigure}{\thechapter.\arabic{figure}}
\renewcommand{\thetable}{\thechapter.\arabic{table}}
\renewcommand{\theequation}{\thechapter.\arabic{equation}}
\makeatletter
\def\tagform@#1{\maketag@@@{\text{（}#1\text{）}}\@@italiccorr}
\makeatother

\fancypagestyle{plain}{\fancyhf{}\renewcommand{\headrulewidth}{0.4pt}\renewcommand{\footrulewidth}{0pt}\fancyhead[C]{\songti\zihao{5}\leftmark}\fancyfoot[C]{\thepage}}
\fancypagestyle{frontmatter}{\fancyhf{}\renewcommand{\headrulewidth}{0.4pt}\renewcommand{\footrulewidth}{0pt}\fancyhead[C]{\songti\zihao{5}\leftmark}\fancyfoot[C]{\thepage}}
\fancypagestyle{mainmatter}{\fancyhf{}\renewcommand{\headrulewidth}{0.4pt}\renewcommand{\footrulewidth}{0pt}\fancyhead[CE]{\songti\zihao{5}大连交通大学学术学位硕士学位论文}\fancyhead[CO]{\songti\zihao{5}\leftmark}\fancyfoot[C]{\thepage}}

\setlength\bibitemsep{0pt}
\setlength\bibnamesep{0pt}

\newcommand{\figref}[1]{图\ref{#1}}
\newcommand{\tabref}[1]{表\ref{#1}}
\newcommand{\eqnref}[1]{式(\ref{#1})}
\newcommand{\chapref}[1]{第\ref{#1}章}

\title{基于Klipper的高温FFF打印机控制系统设计与挤出稳定性研究}
\author{王云鹤}
\date{2026年6月}

\begin{document}

\begin{titlepage}
  \begin{center}
    \vspace*{2cm}
    {\heiti\zihao{-2} 大连交通大学}\\[1.5cm]
    {\heiti\zihao{2} 学术学位硕士学位论文}\\[3cm]
    {\heiti\zihao{-2} 基于Klipper的高温FFF打印机控制系统设计与挤出稳定性研究}\\[1.5cm]
    {\zihao{4} Design and Extrusion Stability Study of High-Temperature FFF Printer Control System Based on Klipper}\\[3cm]
    {\zihao{4}
    \begin{tabular}{rl}
      \makebox[5em][s]{研究生姓名} & \underline{\makebox[10em]{王云鹤}} \\[0.8cm]
      \makebox[5em][s]{指导教师} & \underline{\makebox[10em]{武力\quad 教授}} \\[0.8cm]
      \makebox[5em][s]{学科专业} & \underline{\makebox[10em]{机械工程}} \\[0.8cm]
      \makebox[5em][s]{研究方向} & \underline{\makebox[10em]{3D打印控制技术}} \\[0.8cm]
      \makebox[5em][s]{学位类型} & \underline{\makebox[10em]{学术学位}} \\[0.8cm]
      \makebox[5em][s]{授予单位} & \underline{\makebox[10em]{大连交通大学}} \\[0.8cm]
      \makebox[5em][s]{论文答辩日期} & \underline{\makebox[10em]{2026年6月}} \\
    \end{tabular}
    }
    \vfill
  \end{center}
\end{titlepage}

\frontmatter
\pagestyle{frontmatter}
\pagenumbering{Roman}

\chapter*{摘\quad 要}
\addcontentsline{toc}{chapter}{摘要}
\markboth{摘要}{}

面向聚醚醚酮（PEEK）、聚醚酰亚胺（PEI）等高性能热塑性材料的熔融沉积成形（FFF）对打印装备的热管理能力、运动稳定性和控制系统集成能力提出了显著高于常规设备的要求。本文围绕高温FFF打印机的控制系统设计与挤出稳定性问题，开展了以下研究工作：

首先，构建了基于Klipper固件的四层分布式控制系统架构，包括机械本体层、传感与执行层、下位机实时控制层和上位机任务管理与控制层，设计了面向高性能材料打印的高温硬件平台，实现了上位机与下位机协同的控制体系。

其次，建立了热端三节点热网络传热模型，结合扩展卡尔曼滤波（EKF）状态估计和非线性模型预测控制（NMPC）算法，实现了热端温度$\pm1^{\circ}\mathrm{C}$的精确控制，并在实际挤出工况下验证了温控策略的有效性。

再次，构建了对称式外部加热腔强迫热风自循环腔体系统，建立了三维非稳态流热耦合CFD模型，提出了基于壁面多点静态加权的局域等效温度估算模型，实现了成型核心区域温度的闭环精确控制。

然后，系统研究了PEEK、PEI等高温材料的挤出过程力学，建立了多解析模型对比验证框架，深入分析了Percoco沉积反压模型在真实动态打印下的惯性力与黏弹性突变局限性，导出了"不打滑"安全边界与"温度-速度-层高"工艺参数决策表（LUT）。

最后，搭建了完整的高温FFF 3D打印机硬件平台，集成了多尺度温度控制与LUT工艺决策调优功能，成功打印出符合要求的PEEK和PEI零件原型，验证了系统的工程实用性。

\textbf{关键词：}高温FFF；Klipper固件；模型预测控制；强迫对流腔体；挤出机理；工艺参数决策表；PEEK；PEI

\chapter*{Abstract}
\addcontentsline{toc}{chapter}{Abstract}
\markboth{Abstract}{}

Fused Filament Fabrication (FFF) of high-performance thermoplastic materials such as Polyether Ether Ketone (PEEK) and Polyetherimide (PEI) imposes significantly higher requirements on thermal management, motion stability, and control system integration compared to conventional FFF equipment. This dissertation focuses on the control system design and extrusion stability of a high-temperature FFF printer, and the following research work is carried out:

First, a four-layer distributed control system architecture based on Klipper firmware is established, including the mechanical body layer, the sensing and actuation layer, the real-time control layer, and the task management and control layer. A high-temperature hardware platform for high-performance material printing is designed, and the cooperative control system between the host computer and the microcontroller unit is implemented.

Second, a three-node thermal network model of the hot end is developed. Combined with Extended Kalman Filter (EKF) state estimation and Nonlinear Model Predictive Control (NMPC) algorithm, precise temperature control of $\pm1^{\circ}\mathrm{C}$ at the hot end is achieved, and the effectiveness of the temperature control strategy is verified under actual extrusion conditions.

Third, a forced thermal air self-circulation chamber system with symmetrical external heating is developed. A three-dimensional unsteady fluid-thermal coupled CFD model is established, and a local equivalent temperature estimation model based on wall multi-point static weighted feedback is proposed, achieving precise closed-loop control of the forming zone.

Fourth, the mechanics of extrusion process for high-temperature materials (PEEK, PEI) is systematically studied. A multi-analytical model validation framework is established, and the limitations of the Percoco deposition backpressure model due to toolhead inertia and viscoelastic surges under dynamic printing conditions are thoroughly analyzed. An anti-slip safety boundary and a "temperature-velocity-layer height" process lookup table (LUT) are derived.

Finally, a complete high-temperature FFF 3D printer hardware platform is built, integrating multi-scale thermal control and LUT process optimization. PEEK and PEI part prototypes meeting the requirements are successfully printed, verifying the engineering practicality of the system.

\textbf{Keywords:} High-temperature FFF; Klipper firmware; Model Predictive Control; Forced convection chamber; Extrusion mechanics; Process lookup table; PEEK; PEI

\tableofcontents
\addcontentsline{toc}{chapter}{目录}
\markboth{目录}{}

\mainmatter
\pagestyle{mainmatter}
\pagenumbering{arabic}

\input{chapters/chapter1}
\input{chapters/chapter2}
\input{chapters/chapter3}
\input{chapters/chapter4}
\input{chapters/chapter5}
\input{chapters/chapter6}
\input{chapters/chapter7}

\printbibliography[heading=bibintoc,title={参考文献}]
\addcontentsline{toc}{chapter}{参考文献}
\markboth{参考文献}{}

\appendix
\input{chapters/appendix}
\input{chapters/publications}
\input{chapters/acknowledgments}

\end{document}
"""

ch7_tex = r"""\chapter{总结与展望}
\label{chap:conclusion}

\section{研究工作总结}

本文围绕高温FFF打印机的控制系统设计与挤出稳定性问题，开展了系统性的研究工作。主要研究成果包括：

（1）设计并搭建了基于Klipper固件的高温FFF 3D打印机硬件与分布式控制系统平台，实现了多源传感信号融合与下位机高精度运动控制。

（2）建立了热端三节点热网络模型与基于EKF的状态估计器，设计了非线性模型预测控制（NMPC）算法，实现了喷头温度$\pm 1^{\circ}\mathrm{C}$的高精度调控。

（3）提出了基于腔体壁面多点静态加权的局域等效温度估算与闭环PID控制方法，结合三维非稳态流热耦合CFD仿真，建立了均匀稳定的成型环境。

（4）系统分析了高温聚合物熔体的挤出机理与力学模型，指出了Percoco沉积反压模型在真实动态打印下的局限性，构建了"不打滑"安全边界与工艺参数决策表（LUT），有效指导了实机打印测试。

\section{创新点}

（1）提出了基于三节点热网络模型与EKF-NMPC的高温热端嵌入式温度预测控制方法。
（2）建立了基于壁面多点静态加权估计的强迫对流成型腔体等效闭环温控体系。
（3）揭示了动态打印工况下挤出力突变机理，导出了基于不打滑约束的高温材料工艺参数决策表。

\section{不足与展望}

（1）未来可进一步研究多物理场耦合下熔体流动的自适应前馈控制。
（2）可扩展大尺寸异形件打印过程中的温度梯度实时补偿策略。
"""

with open('latex/main.tex', 'w', encoding='utf-8') as f:
    f.write(main_tex)

with open('latex/chapters/chapter7.tex', 'w', encoding='utf-8') as f:
    f.write(ch7_tex)

print('Success!')
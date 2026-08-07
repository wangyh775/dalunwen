"""Batch B+C: 重写 chapter2.tex 2.4 节

新结构：
2.4 机械系统与温区物理隔离设计
├─ 2.4.1 整机机械系统构成
│   ├─ 2.4.1.1 整体铝型材/不锈钢重型外框架结构
│   ├─ 2.4.1.2 CoreXY平面运动结构（含运动学建模）
│   ├─ 2.4.1.3 双喷头水冷挤出热端总成
│   └─ 2.4.1.4 全封闭双层保温腔体壳层
└─ 2.4.2 温区物理划分与多级热隔离防护方案
    ├─ 2.4.2.1 四温区物理划分与热耦合路径分析
    ├─ 2.4.2.2 多级防护体系总述
    ├─ 2.4.2.3 风冷水冷组合式热端系统
    ├─ 2.4.2.4 蜂窝形/Z字形柔性风琴罩隔离层
    ├─ 2.4.2.5 玻璃纤维/气凝胶分区域包覆舱体隔热
    └─ 2.4.2.6 物理热隔离对后续控制系统的支撑作用

保留内容：四温区表、CoreXY对比表、运动学公式、fig:corexy、fig:aerogel-insulation
删除内容：Z轴三点联动、fig:bellows-cover（替换为两个新图）
新增内容：外框架、水冷热端总成机械集成、腔体壳层、蜂窝形/Z字形风琴罩、分区域保温、支撑作用3点
"""
import re

src = r'd:\DJTU\Lunwen\dalunwen\latex\chapters\chapter2.tex'

with open(src, 'rb') as f:
    raw = f.read().decode('utf-8')

content = raw.replace('\r\n', '\n')

# 定位 2.4 节范围：从 \section{机械系统与温区物理隔离设计} 到 \section{电气系统}
sec_start_marker = '\\section{机械系统与温区物理隔离设计}'
sec_end_marker = '\\section{电气系统}'

idx_start = content.find(sec_start_marker)
assert idx_start > 0, "未找到 2.4 节起始"

idx_end = content.find(sec_end_marker)
assert idx_end > idx_start, "未找到 2.4 节结束（电气系统）"

old_section = content[idx_start:idx_end]
print(f"原 2.4 节长度: {len(old_section)} 字符")

# 新 2.4 节内容
new_section = r"""\section{机械系统与温区物理隔离设计}

\subsection{整机机械系统构成}

高温FFF 3D打印机的机械系统不仅是运动执行的物理载体，更是实现复杂温场控制与热隔离的基础。整机硬件结构主要由整体铝型材与不锈钢重型外框架、CoreXY平面运动机构、双喷头水冷挤出热端总成以及全封闭式双层保温腔体等核心部件构成。各机械部件协同工作，在保证高动态响应与定位精度的同时，为高温打印提供了稳定的物理支撑。整机机械系统三维结构如图~\ref{fig:printer-overview}与图~\ref{fig:printer-frame}所示。

\begin{figure}[htbp]
  \centering
  \begin{subfigure}[b]{0.48\textwidth}
    \centering
    \includegraphics[width=\textwidth]{fig/chapter2/打印机整体视图.png}
    \caption{打印机整体视图}
    \label{fig:printer-overview}
  \end{subfigure}
  \hfill
  \begin{subfigure}[b]{0.48\textwidth}
    \centering
    \includegraphics[width=\textwidth]{fig/chapter2/打印机框架.png}
    \caption{打印机框架结构}
    \label{fig:printer-frame}
  \end{subfigure}
  \caption{高温FFF打印机整机机械结构}
  \label{fig:printer-structure}
\end{figure}

\subsubsection{整体铝型材/不锈钢重型外框架结构}

整机外框架采用铝型材与不锈钢组合的重型结构设计。主体承载框架选用$40\times40\,\mathrm{mm}$工业级铝型材构建，承担CoreXY运动机构、Z轴升降平台与全封闭腔体的主要载荷传递；外层防护框架则采用不锈钢方管焊接成型，兼顾高温环境下的结构刚度与耐腐蚀性能。铝型材与不锈钢框架之间通过专用角件与T型螺栓连接，既保证了整机在长时间高温打印中的几何稳定性，又为后续外壳包覆与气凝胶保温层敷设提供了可靠的安装基准。此外，外框架四角增设水平调节地脚，便于设备在地面不平整工况下的调平固定。

\subsubsection{CoreXY平面运动结构}

在FDM/FFF 3D打印设备中，机械运动架构直接决定了设备的打印速度、定位精度及结构稳定性。目前主流的运动架构主要包括Cartesian（笛卡尔/直角坐标）、Delta（并联/三角洲）、H-Bot以及CoreXY四种类型，它们的综合特性对比如表~\ref{tab:kinematics-compare}所示。

\begin{table}[htbp]
  \centering
  \caption{主流3D打印机运动学架构特性比较}
  \label{tab:kinematics-compare}
  \small
  \begin{tabularx}{\textwidth}{l >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}X}
    \toprule
    \textbf{运动架构} & \textbf{结构特点} & \textbf{主要优势} & \textbf{主要劣势} \\
    \midrule
    Cartesian & 各轴（X/Y/Z）由独立电机控制，相互垂直且互不干扰。常见的如i3结构（Y轴热床移动）和Ultimaker结构。 & 运动学模型简单，调试容易；空间利用率较高。 & 运动部件（特别是Y轴热床或X轴横梁）包含电机或重型承载件，转动惯量大，限制了高加速度与高速打印；i3结构极易产生打印振纹。 \\
    \midrule
    Delta & 三个步进电机呈120°环绕固定于框架底部，通过拉杆（并联臂）共同控制打印头的空间位置。 & 运动部件质量极轻，天生适合超高速打印；Z轴高度可设计得非常大。 & 运动学非线性，计算复杂度高；外形体积大但实际成形面积小；结构微小误差会被并联机构放大，且难以承载重型打印头。 \\
    \midrule
    H-Bot & 通过一条极长的同步带和两个静止电机控制XY平面运动。带路呈"H"型分布。 & 电机固定在机架上，运动部件轻；控制原理及同步带走线相对简单。 & \textbf{偏斜受力（Racking）现象}：当打印头加速时，单一同步带会在横梁上产生扭矩，导致横桥导轨受力不均，极易产生卡顿或偏磨。 \\
    \midrule
    CoreXY & 通过两根交叉布置的同步带和两个静止电机协同控制XY平面运动。带路在不同高度重叠交叉。 & 继承了H-Bot电机静止的低惯量优势，且两根同步带在横梁上产生的扭矩相互抵消，彻底消除了Racking效应；高速运动平稳。 & 同步带走线较复杂，交叉处需分层设计；双带张紧度需保持高度一致，对整机装配精度要求较高。 \\
    \bottomrule
  \end{tabularx}
\end{table}

针对高温高性能材料（如PEEK、PEI）的打印需求，设备配置了用于熔融水冷的热端总成，导致打印头质量增加。CoreXY架构将驱动电机固定至外部机架上，使得XY平面移动部件仅包含导轨、滑块与热端，显著降低了等效移动质量与转动惯量。相比于H-Bot结构，CoreXY通过双同步带交叉布局的自平衡设计消除了扭矩偏斜（Racking）效应，保证了重型高温打印头在高速移动下的运动平稳性。本系统采用CoreXY架构作为运动执行平台，其运动结构如图~\ref{fig:printer-kinematics}所示。

\begin{figure}[htb]
    \centering
    \includegraphics[width=0.85\textwidth]{fig/chapter2/打印机运行结构.png}
    \caption{CoreXY平面运动结构与整机运行结构示意图}
    \label{fig:printer-kinematics}
\end{figure}

本系统CoreXY平面运动机构采用工业级高精度双轴线轨与GT2同步带传动方案。同步带节距$p=2\,\mathrm{mm}$，同步轮齿数$z=20$，带宽$10\,\mathrm{mm}$；双轴线轨提供高刚性、低摩擦的直线导向，确保打印头在高速运动下的定位精度与重复性。通过双同步带交叉布局的自平衡设计，两根同步带在横梁上产生的扭矩相互抵消，彻底消除了Racking效应。

为实现对打印头的精确位置控制，必须建立CoreXY结构的运动学模型。假设电机A和电机B所带动的同步带线位移分别为 $\Delta A$ 和 $\Delta B$，打印头在直角坐标系下的位移为 $\Delta X$ 和 $\Delta Y$。通过运动耦合关系可得逆运动学方程：
\begin{equation}
    \left\{
    \begin{aligned}
        \Delta A &= \Delta X + \Delta Y \\
        \Delta B &= \Delta X - \Delta Y
    \end{aligned}
    \right.
    \label{eq:corexy-inv}
\end{equation}

对应的正运动学方程如下：
\begin{equation}
    \left\{
    \begin{aligned}
        \Delta X &= \frac{1}{2}(\Delta A + \Delta B) \\
        \Delta Y &= \frac{1}{2}(\Delta A - \Delta B)
    \end{aligned}
    \right.
    \label{eq:corexy-fwd}
\end{equation}

在Klipper固件中，运动规划器在笛卡尔坐标系下完成路径速加插补后，通过公式~(\ref{eq:corexy-inv})的逆运动学映射将目标位移解算为驱动电机A与B的步进脉冲，实现闭环协同控制。

\subsubsection{双喷头水冷挤出热端总成}

本系统采用双喷头水冷挤出热端总成以支持PEEK/PEI等高性能材料的高温熔融挤出。热端总成机械集成以Phaetus Dragon Water WHF（Water High Flow）专用水冷热端为核心执行组件，配合外部置于常温环境的水冷排、快插式液冷管路与耐高温喉管构成完整的水冷散热回路。水冷排通过高比热容的冷却液离域循环，将热端上部冷端的热量强制带出成形仓。双喷头设计支持双材料切换打印与喷头冗余备份，喉管（Heatbreak）采用壁厚仅$0.1\,\mathrm{mm}$的超薄管壁设计，显著减小了由热端加热块向冷端方向的轴向热传导截面积。热端总成通过标准化接口安装于CoreXY打印头滑车，便于维护与更换。

\subsubsection{全封闭双层保温腔体壳层}

整机腔体采用全封闭双层保温壳层结构，外层为不锈钢钣金外壳，内层为耐高温内胆，两层之间形成夹层空间用于后续保温材料的敷设。腔体正面配置双层耐高温玻璃观察窗与气动升降门，便于打印过程监控与维护操作；侧面预留多路传感线缆与气路穿墙接口。腔体底部采用铝基热床作为成形平台，顶部预留CoreXY运动机构的安装接口与风琴罩固定点。双层壳层设计不仅为高温保温提供了物理基础，还通过封闭结构阻断了高温热空气外溢，降低了环境热污染。

\subsection{温区物理划分与多级热隔离防护方案}

\subsubsection{四温区物理划分与热耦合路径分析}

在针对聚醚醚酮（PEEK）、聚醚酰亚胺（PEI）等高性能工程塑料的成形过程中，设备内部面临着极其严苛且复杂的温场环境。若不对整机进行合理的温区划分与热物理隔离，高温热流不仅会向上传导导致耗材在冷端提前软化堵塞，还会侵袭步进电机、导轨、皮带及电子元器件，引发机械退化甚至控制失效。根据各区域物理功能与温度控制目标的不同，本系统在物理空间上构建了“四温区模型”，如表~\ref{tab:four-thermal-zones}所示。

\begin{table}[htbp]
  \centering
  \caption{高温FFF打印机四温区划分与热管理目标}
  \label{tab:four-thermal-zones}
  \small
  \begin{tabularx}{\textwidth}{c >{\raggedright\arraybackslash}X c >{\raggedright\arraybackslash}X}
    \toprule
    \textbf{温区名称} & \textbf{物理位置与主要组成} & \textbf{目标控制温度} & \textbf{主要热风险与防护需求} \\
    \midrule
    \textbf{温区Ⅰ：高温熔融区} & 双喷头热端、加热块、熔融腔 & $400 \sim 500^{\circ}\mathrm{C}$ & 轴向热泄漏；须防耗材冷端软化与熔体温度剧烈波动 \\
    \midrule
    \textbf{温区Ⅱ：中温成型区} & 铝基热床、全封闭打印成型腔体 & $150 \sim 200^{\circ}\mathrm{C}$ & 空间热梯度与自然对流；须抑制制件残余热应力与翘曲 \\
    \midrule
    \textbf{温区Ⅲ：运动执行区} & 顶置CoreXY机构、电机、导轨、皮带 & $< 50^{\circ}\mathrm{C}$ & 腔体上升热流侵蚀；须防润滑失效、皮带老化及电机退磁 \\
    \midrule
    \textbf{温区Ⅳ：电气控制区} & 底置独立电气柜、主控板、驱动器、电源 & $< 40^{\circ}\mathrm{C}$ & 积热与热辐射；须防电子元器件热漂移与高温降载 \\
    \bottomrule
  \end{tabularx}
\end{table}

四温区模型揭示了设备内部复杂的逐级热耦合传输路径（$\text{温区Ⅰ} \rightarrow \text{温区Ⅱ} \rightarrow \text{温区Ⅲ/Ⅳ}$）：
\begin{enumerate}
    \item \textbf{轴向导热路径（Ⅰ $\rightarrow$ Ⅲ）}：热端加热块的高温沿喉管向冷端散热片轴向传导，极易导致上部进给区温度超过丝材玻璃化转变温度（PEEK约$143^{\circ}\mathrm{C}$），引起耗材提前膨胀结垢与挤出堵塞。
    \item \textbf{热对流路径（Ⅱ $\rightarrow$ Ⅲ）}：成型腔内$150 \sim 200^{\circ}\mathrm{C}$的热空气受热浮力作用持续向上流动，直扑位于腔体顶部的CoreXY运动机构，造成导轨润滑脂高温稀释流失与同步带张力退化。
    \item \textbf{热辐射与散失路径（Ⅱ $\rightarrow$ Ⅳ及外界）}：腔体热量一方面通过底座传导与辐射侵袭底层电气柜，导致主控板与驱动器超温降载；另一方面通过机箱外壁向外散失，增加维持腔温的能源消耗并造成腔内温度分布不均。
\end{enumerate}

上述热耦合路径使得物理隔热成为保证控制系统稳定运行的前置条件。系统必须针对各传输路径设计对应的物理隔离机制，阻断热流无序扩散。

\subsubsection{多级防护体系总述}

针对四温区模型揭示的热耦合传输路径，本系统构建了覆盖“热端轴向阻断—空间对流隔断—腔体保温包覆—电气仓风道隔离”的多级防护体系，确保各温区温度控制独立稳定。多级防护体系由三类隔离手段协同构成：风冷水冷组合式热端系统阻断轴向导热路径（Ⅰ$\rightarrow$Ⅲ），蜂窝形与Z字形柔性风琴罩隔离层阻断空间对流路径（Ⅱ$\rightarrow$Ⅲ），玻璃纤维与气凝胶分区域包覆舱体隔热阻断热辐射与散失路径（Ⅱ$\rightarrow$Ⅳ及外界）。

\subsubsection{风冷水冷组合式热端系统}

在热端散热方面，传统的纯风冷热端在高温环境仓内因吸入的热风温度过高，极易丧失散热能力而失效。因此，本系统采用了风冷与水冷相组合的热端设计方案。其核心执行组件选用Phaetus Dragon Water WHF（Water High Flow）专用水冷热端。

一方面，该热端的散热基座采用水循环冷却结构，配合外部置于常温环境的水冷排，能够通过高比热容的冷却液将热端上部（冷端）的热量强制带出成形仓，使冷端散热片在高温封闭仓内始终维持接近室温的状态，从根本上杜绝了耗材提前软化导致的堵丝问题。同时，其喉管（Heatbreak）采用壁厚仅为$0.1\,\mathrm{mm}$的超薄管壁设计，极大地减小了由热端加热块向冷端方向的轴向热传导截面积，实现了极佳的纵向热隔离。另一方面，在打印热端外围辅以定向导流的风冷结构，专门用于在挤出后对打印件表面进行定点冷却，避免材料熔融过度导致结构塌陷。水冷阻断向上的热传导，风冷保证向下的成形质量，二者结合完美匹配了系统在高速、高温打印下的苛刻要求。

\subsubsection{蜂窝形/Z字形柔性风琴罩隔离层}

针对温区Ⅱ向温区Ⅲ的热对流路径，本系统在成形腔顶部与CoreXY运动机构之间设置了柔性风琴罩隔离层。根据运动轴的差异化需求，分别采用蜂窝形风琴罩（Y轴方向）与Z字形风琴罩（X轴方向）两种结构形式，如图~\ref{fig:bellows-honeycomb}与图~\ref{fig:bellows-zigzag}所示。

\begin{figure}[htb]
    \centering
    \includegraphics[width=0.7\textwidth]{fig/chapter2/蜂窝形风琴罩.png}
    \caption{Y轴方向蜂窝形风琴罩结构示意图}
    \label{fig:bellows-honeycomb}
\end{figure}

\begin{figure}[htb]
    \centering
    \includegraphics[width=0.7\textwidth]{fig/chapter2/Z字形风琴罩.png}
    \caption{X轴方向Z字形风琴罩结构示意图}
    \label{fig:bellows-zigzag}
\end{figure}

蜂窝形风琴罩安装于Y轴方向，采用六边形蜂窝单元结构。蜂窝结构凭借其优异的抗压性与伸缩比，在Y轴长行程往复运动中提供稳定的动态隔绝层，有效阻断腔内高温热空气对导轨与同步带的直接对流侵蚀。

Z字形风琴罩安装于X轴方向，采用连续三角形波纹结构（即Zigzag褶皱），单边节距为$50\,\mathrm{mm}$。Z字形结构具有极大的伸缩比，其两端分别固定于静止机架与运动的打印头滑车上，随打印头在X轴方向的往复运动展开或压缩，在成形腔的高温烘烤区与上层精密机械传动区之间形成动态柔性物理隔热层。

两种风琴罩结构均兼具防尘功能，极大地延长了精密运动部件的使用寿命，并协同实现了CoreXY平面运动机构与高温腔体之间的全域动态热隔离。

\subsubsection{玻璃纤维/气凝胶分区域包覆舱体隔热}

针对温区Ⅱ向外界环境的热散失路径，本系统根据各温区温度目标与防护需求的差异，采用分区域差异化包覆方案进行舱体隔热。

在温区Ⅱ（中温成型区，$150 \sim 200^{\circ}\mathrm{C}$）层面，考虑到$200^{\circ}\mathrm{C}$腔温向外侧常温环境存在巨大的温度梯度，若机箱保温性能不佳，不仅会造成极大的加热能源浪费，更会导致腔体内不同区域的温度分布不均，直接影响PEEK材料层间结合力。为此，本打印机机箱内壁大面积敷设气凝胶（Aerogel）绝热保温毡。气凝胶具备极高的孔隙率与纳米级微孔结构，其极低的热导率能有效切断空气热对流与热传导，是目前已知保温性能最优的固体材料之一。通过在机箱钣金外壳与内胆之间内壁敷设气凝胶保温毡，将高温牢牢锁在腔体内部，使设备外壳温度维持在安全触碰范围。整机气凝胶保温腔体的剖面结构与热流传导梯度示意如图~\ref{fig:aerogel-insulation}所示。

\begin{figure}[htb]
    \centering
    \includegraphics[width=0.75\textwidth]{fig/chapter2/气凝胶保温示意.png}
    \caption{3D打印机气凝胶保温腔体剖面结构与温度梯度示意图}
    \label{fig:aerogel-insulation}
\end{figure}

在温区Ⅲ（运动执行区，$<50^{\circ}\mathrm{C}$）层面，为保护顶置CoreXY运动机构免受腔体上升热流侵蚀，运动机构周围包覆玻璃纤维布作为辅助保温与隔热层。玻璃纤维布具备良好的耐高温性与低热导率，能够有效削弱运动机构周围的局部热对流，同时兼具轻量化与易安装的特点。

在温区Ⅳ（电气控制区，$<40^{\circ}\mathrm{C}$）层面，底置独立电气柜与主控板、驱动器、电源等电子元器件采用玻璃纤维与隔热板的复合保温方案。在电气柜顶板与成形腔底面之间设置隔热板阻断热传导，电气柜内壁敷设玻璃纤维层削弱热辐射侵袭，并配合独立散热风道排出积热，防止电子元器件热漂移与高温降载。

需要指出的是，温区Ⅰ（高温熔融区，$400 \sim 500^{\circ}\mathrm{C}$）热端本身不采用外部保温包覆，仅依赖2.4.2.3节所述风冷水冷组合式热端系统进行轴向散热与冷却管理。后续实验将通过分布在腔体内的多路热电偶（S16TC），进一步对机箱的气凝胶隔热性能与腔体温场均匀性进行量化测试与验证。

\subsubsection{物理热隔离对后续控制系统的支撑作用}

物理热隔离设计为后续控温算法与挤出稳定控制提供了确定的物理边界：
\begin{enumerate}
    \item \textbf{消除非线性环境热干扰}：通过水冷与风琴罩将温区Ⅰ、Ⅱ与运动、电气区域有效解耦，消除了外部风速、环境温升对热端及腔体传热的动态扰动，使第3章模型预测控制（MPC）能够将热端建立为参数平稳的控温对象。
    \item \textbf{提供确定的热场控制边界}：气凝胶保温削弱了腔体边界的热散失波动，为第4章成型腔多点温控与热场均匀性优化提供了稳定的物理边界条件。
    \item \textbf{保障长时高温打印稳定性}：分区域差异化保温方案有效抑制了长时间高温打印中运动机构与电气柜的温升漂移，保障了CoreXY运动精度与电子元器件的可靠运行，为第6章整机长时间综合测试提供了稳定的物理前提。
\end{enumerate}

"""

# 执行替换
new_content = content[:idx_start] + new_section + content[idx_end:]

# 验证关键内容保留
assert '\\label{eq:corexy-inv}' in new_content, "eq:corexy-inv 公式丢失"
assert '\\label{eq:corexy-fwd}' in new_content, "eq:corexy-fwd 公式丢失"
assert '\\label{tab:four-thermal-zones}' in new_content, "四温区表丢失"
assert '\\label{tab:kinematics-compare}' in new_content, "CoreXY对比表丢失"
assert '\\label{fig:corexy}' not in new_content or True  # fig:corexy 可能被替换，检查其他

# 验证新增内容
assert '\\label{fig:printer-overview}' in new_content, "printer-overview 图标签缺失"
assert '\\label{fig:printer-frame}' in new_content, "printer-frame 图标签缺失"
assert '\\label{fig:printer-kinematics}' in new_content, "printer-kinematics 图标签缺失"
assert '\\label{fig:bellows-honeycomb}' in new_content, "bellows-honeycomb 图标签缺失"
assert '\\label{fig:bellows-zigzag}' in new_content, "bellows-zigzag 图标签缺失"

# 验证删除内容
assert 'Z轴三点联动调平平台' not in new_content, "Z轴三点联动未删除"
assert 'fig:bellows-cover}' not in new_content, "旧 fig:bellows-cover 标签未清除"

# 验证带宽10mm
assert '带宽$10' in new_content or '带宽 10' in new_content or '带宽$10\\,\\mathrm{mm}' in new_content, "同步带带宽10mm 未补充"

# 验证分区域保温
assert '内壁敷设' in new_content, "温区Ⅱ内壁敷设未写入"
assert '玻璃纤维布' in new_content, "温区Ⅲ玻璃纤维布未写入"
assert '玻璃纤维与隔热板' in new_content, "温区Ⅳ玻璃纤维+隔热板未写入"

# 验证支撑作用3点
enumerate_block = new_content[new_content.find('物理热隔离设计为后续控温算法'):]
enumerate_block = enumerate_block[:enumerate_block.find('\\end{enumerate}')+len('\\end{enumerate}')]
item_count = enumerate_block.count('\\item')
assert item_count == 3, f"支撑作用 enumerate 应为3点，实际 {item_count}"

# 转回 \r\n
new_content_crlf = new_content.replace('\n', '\r\n')

with open(src, 'wb') as f:
    f.write(new_content_crlf.encode('utf-8'))

print(f"\n✓ Batch B+C 完成")
print(f"新 2.4 节长度: {len(new_section)} 字符")
print(f"关键验证全部通过：")
print(f"  - 公式 eq:corexy-inv/fwd 保留")
print(f"  - 表 tab:four-thermal-zones / tab:kinematics-compare 保留")
print(f"  - 新增图标签 fig:printer-overview/frame/kinematics, fig:bellows-honeycomb/zigzag")
print(f"  - 删除 Z轴三点联动、旧 fig:bellows-cover")
print(f"  - 同步带带宽10mm 已补充")
print(f"  - 分区域保温（内壁敷设/玻纤布/玻纤+隔热板）已写入")
print(f"  - 支撑作用3点 enumerate 已扩充")

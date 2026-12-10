"""Render an auditable block-diagram JSON to editable SVG/drawio and PDF/PNG.

No measured curves or synthetic experimental results are produced. Coordinates
and text share one source; engineering numbers belong in the thesis SSOT.
Usage: uv run --python <runtime> python scripts/render_schematic.py Figure/diagram/name.json
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, PathPatch, Rectangle
from matplotlib.path import Path as PlotPath

ROOT = Path(__file__).resolve().parent.parent
PUB_STYLE = {
    "font.family": ["Times New Roman", "SimSun"], "font.size": 9,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "savefig.dpi": 300, "axes.unicode_minus": False,
}
PALETTE = {"control": ("#edf3f8", "#2b5c8f"),
           "thermal": ("#faf2e8", "#8a653b"),
           "sensor": ("#eef5f1", "#376751"),
           "neutral": ("#f5f5f5", "#444444")}


def rounded_wire(points, radius=9):
    """Generate equivalent quadratic paths for matplotlib and SVG."""
    vertices = [points[0]]
    codes = [PlotPath.MOVETO]
    commands = [f"M {points[0][0]} {points[0][1]}"]
    for before, corner, after in zip(points, points[1:], points[2:]):
        incoming = max(abs(b - a) for a, b in zip(before, corner))
        outgoing = max(abs(b - a) for a, b in zip(corner, after))
        bend = min(radius, incoming / 2, outgoing / 2)
        if bend == 0:
            continue
        enter = [c + (a - c) * bend / incoming for a, c in zip(before, corner)]
        leave = [c + (b - c) * bend / outgoing for c, b in zip(corner, after)]
        vertices.extend((enter, corner, leave))
        codes.extend((PlotPath.LINETO, PlotPath.CURVE3, PlotPath.CURVE3))
        commands.extend((f"L {enter[0]} {enter[1]}",
                         f"Q {corner[0]} {corner[1]} {leave[0]} {leave[1]}"))
    vertices.append(points[-1])
    codes.append(PlotPath.LINETO)
    commands.append(f"L {points[-1][0]} {points[-1][1]}")
    return PlotPath(vertices, codes), " ".join(commands)


def render(source: Path) -> None:
    spec = json.loads(source.read_text(encoding="utf-8"))
    interconnect = spec.get("appearance") == "interconnect"
    ink, copper = "#242424", "#c45e19"
    width, height = spec.get("width", 1000), spec.get("height", 570)
    mm = spec.get("width_mm", 145)
    fig, ax = plt.subplots(figsize=(mm/25.4, mm/25.4*height/width))
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.set(xlim=(0, width), ylim=(height, 0)); ax.axis("off")
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=f"{mm}mm", height=f"{mm*height/width}mm",
                     viewBox=f"0 0 {width} {height}")
    defs = ET.SubElement(svg, "defs")
    for role, (_, stroke) in PALETTE.items():
        marker = ET.SubElement(defs, "marker", id=f"arrow_{role}", markerWidth="10",
                               markerHeight="8", refX="9", refY="4", orient="auto")
        ET.SubElement(marker, "path", d="M 0 0 L 10 4 L 0 8 Z", fill=stroke)
    mxfile = ET.Element("mxfile", host="drawio", version="26.0.0")
    diagram = ET.SubElement(mxfile, "diagram", name=spec["name"])
    root = ET.SubElement(ET.SubElement(diagram, "mxGraphModel"), "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    pxfont = PUB_STYLE["font.size"] * width / (mm / 25.4 * 72)

    def place_label(label_id, x, y, value, color="#222222"):
        ax.text(x, y, value, ha="center", va="center", color=color)
        text = ET.SubElement(svg, "text", x=str(x), y=str(y),
            attrib={"text-anchor": "middle", "dominant-baseline": "central",
                    "fill": color, "font-family": "Times New Roman, SimSun",
                    "font-size": str(pxfont)})
        text.text = value
        label_width = max(55, len(value) * pxfont)
        cell = ET.SubElement(root, "mxCell", id=label_id, value=value, vertex="1",
            parent="1", style="text;html=0;align=center;verticalAlign=middle;"
            f"fontFamily=SimSun;fontSize={pxfont};fontColor={color};")
        ET.SubElement(cell, "mxGeometry", attrib={
            "x": str(x - label_width / 2), "y": str(y - 15),
            "width": str(label_width), "height": "30", "as": "geometry"})

    for index, region in enumerate(spec.get("regions", [])):
        x, y, w, h = (region[key] for key in ("x", "y", "w", "h"))
        stroke = "#a6adb5"
        ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=stroke,
                              linewidth=.7, linestyle=(0, (4, 3))))
        ET.SubElement(svg, "rect", x=str(x), y=str(y), width=str(w), height=str(h),
                      fill="none", stroke=stroke, attrib={"stroke-dasharray": "8 6"})
        cell = ET.SubElement(root, "mxCell", id=f"region_{index}", vertex="1",
            parent="1", style=f"fillColor=none;strokeColor={stroke};dashed=1;")
        ET.SubElement(cell, "mxGeometry", attrib={
            "x": str(x), "y": str(y), "width": str(w), "height": str(h), "as": "geometry"})
        place_label(f"region_title_{index}", x + w / 2, y + 20, region["text"])
    nodes = {n["id"]: n for n in spec["nodes"]}
    for node in nodes.values():
        x, y, w, h = (node[k] for k in ("x", "y", "w", "h"))
        fill, stroke = PALETTE[node.get("role", "neutral")]
        if interconnect:
            fill, stroke = "#ffffff", ink
        badge = node.get("badge") if interconnect else None
        shift = 18 if badge else 0
        dashed = node.get("dashed", False)
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=stroke,
                               linewidth=.73 if interconnect else 1,
                               linestyle="--" if dashed else "-"))
        ax.text(x+w/2+shift, y+h/2, node["text"], ha="center", va="center",
                linespacing=1.30 if interconnect else 1.5, color="#222222")
        rect = ET.SubElement(svg, "rect", x=str(x), y=str(y), width=str(w),
                             height=str(h), fill=fill, stroke=stroke,
                             attrib={"stroke-width": "1.9" if interconnect else "2.4"})
        if dashed: rect.set("stroke-dasharray", "8 5")
        lines = node["text"].split("\n")
        for i, line in enumerate(lines):
            text = ET.SubElement(svg, "text", x=str(x+w/2+shift),
                y=str(y+h/2+(i-(len(lines)-1)/2)*pxfont*1.5),
                attrib={"text-anchor":"middle", "dominant-baseline":"central",
                        "font-family":"Times New Roman, SimSun", "font-size":str(pxfont)})
            text.text = line
        style = (f"rounded=0;whiteSpace=wrap;html=1;fontFamily=SimSun;"
                 f"fontSize={pxfont};fillColor={fill};strokeColor={stroke};"
                 f"strokeWidth={1.9 if interconnect else 2.4};"
                 + (f"spacingLeft={2 * shift};" if badge else "")
                 + ("dashed=1;" if dashed else ""))
        cell = ET.SubElement(root, "mxCell", id=node["id"], value=node["text"],
                             style=style, vertex="1", parent="1")
        ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w),
                      height=str(h), attrib={"as":"geometry"})
        if badge:
            cx, cy, radius = x+33, y+h/2, 19
            ax.add_patch(Circle((cx, cy), radius, edgecolor=ink, fill=False, linewidth=.65))
            ax.text(cx, cy, badge, ha="center", va="center")
            ET.SubElement(svg, "circle", cx=str(cx), cy=str(cy), r=str(radius),
                          fill="none", stroke=ink, attrib={"stroke-width":"1.6"})
            letter = ET.SubElement(svg, "text", x=str(cx), y=str(cy),
                attrib={"text-anchor":"middle", "dominant-baseline":"central",
                        "font-family":"Times New Roman", "font-size":str(pxfont)})
            letter.text = badge
            symbol = ET.SubElement(root, "mxCell", id=f'{node["id"]}_symbol',
                parent=node["id"], vertex="1", value=badge,
                style=f"ellipse;fillColor=none;strokeColor={ink};strokeWidth=1.6;"
                      f"fontFamily=Times New Roman;fontSize={pxfont};")
            ET.SubElement(symbol, "mxGeometry", x=str(33-radius), y=str(h/2-radius),
                          width=str(2*radius), height=str(2*radius), attrib={"as":"geometry"})
    for i, edge in enumerate(spec.get("edges", [])):
        # Explicit source/target boundary points and waypoints prevent crossings.
        points = edge["points"]
        dash = edge.get("dashed", False)
        role = edge.get("role", "neutral")
        color = PALETTE[role][1]
        arrow = edge.get("arrow", True)
        if interconnect:
            highlighted = edge.get("highlight", False)
            color = copper if highlighted else ink
            linewidth = 1.0 if highlighted else .64
            stroke_width = 2.7 if highlighted else 1.7
            arrow = False
            route, d = rounded_wire(points)
            ax.add_patch(PathPatch(route, fill=False, edgecolor=color,
                                   linewidth=linewidth, capstyle="round"))
            ET.SubElement(svg, "path", d=d, fill="none", stroke=color,
                          attrib={"stroke-width":str(stroke_width), "stroke-linecap":"round"})
        else:
            stroke_width = 2.4
            for p1, p2 in zip(points[:-2], points[1:-1]):
                ax.plot([p1[0],p2[0]], [p1[1],p2[1]], color=color,
                        linewidth=1, linestyle="--" if dash else "-")
            ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>" if arrow else "-",
                                        mutation_scale=9, linewidth=1,
                                        shrinkA=0 if len(points) > 2 else 2,
                                        color=color, linestyle="--" if dash else "-"))
            attrs={"points":" ".join(f"{x},{y}" for x,y in points), "fill":"none",
                   "stroke":color, "stroke-width":"2.4"}
            if arrow: attrs["marker-end"]=f"url(#arrow_{role})"
            if dash: attrs["stroke-dasharray"]="8 5"
            ET.SubElement(svg, "polyline", attrs)
        source_node, target_node = nodes[edge["from"]], nodes[edge["to"]]
        exit_x = (points[0][0] - source_node["x"]) / source_node["w"]
        exit_y = (points[0][1] - source_node["y"]) / source_node["h"]
        entry_x = (points[-1][0] - target_node["x"]) / target_node["w"]
        entry_y = (points[-1][1] - target_node["y"]) / target_node["h"]
        routing = ("edgeStyle=segmentEdgeStyle;rounded=1;arcSize=9;"
                   if interconnect else "edgeStyle=orthogonalEdgeStyle;rounded=0;")
        cell=ET.SubElement(root,"mxCell", id=f"edge_{i}", parent="1", edge="1",
                           source=edge["from"], target=edge["to"], value="",
                           style=routing+"html=1;"
                                 "orthogonalLoop=1;jettySize=auto;"
                                 f"endArrow={'block' if arrow else 'none'};strokeColor={color};strokeWidth={stroke_width};"
                                 f"exitX={exit_x};exitY={exit_y};entryX={entry_x};entryY={entry_y};"
                                 "exitPerimeter=0;entryPerimeter=0;"+("dashed=1;" if dash else ""))
        geometry=ET.SubElement(cell,"mxGeometry", relative="1", attrib={"as":"geometry"})
        if len(points)>2:
            array=ET.SubElement(geometry,"Array", attrib={"as":"points"})
            for x,y in points[1:-1]: ET.SubElement(array,"mxPoint",x=str(x),y=str(y))
        if interconnect:
            for end, point, adjacent, node in (
                    ("start", points[0], points[1], source_node),
                    ("end", points[-1], points[-2], target_node)):
                pw, ph = (11, 7) if point[1] == adjacent[1] else (7, 11)
                px, py = point[0] - pw / 2, point[1] - ph / 2
                ax.add_patch(Rectangle((px, py), pw, ph, facecolor="white",
                                       edgecolor=color, linewidth=.6, zorder=4))
                ET.SubElement(svg, "rect", x=str(px), y=str(py), width=str(pw),
                              height=str(ph), fill="#ffffff", stroke=color,
                              attrib={"stroke-width":"1.5"})
                port = ET.SubElement(root, "mxCell", id=f"port_{i}_{end}",
                    parent=node["id"], vertex="1",
                    style=f"fillColor=#ffffff;strokeColor={color};strokeWidth=1.5;")
                ET.SubElement(port, "mxGeometry", x=str(px-node["x"]), y=str(py-node["y"]),
                              width=str(pw), height=str(ph), attrib={"as":"geometry"})
        if label := edge.get("label"):
            place_label(f"edge_label_{i}", *edge["label_at"], label, color)
    if note:=spec.get("note"):
        ax.text(width/2,height-14,note,ha="center",va="center",color="#444444")
        text=ET.SubElement(svg,"text",x=str(width/2),y=str(height-14),
            attrib={"text-anchor":"middle","font-family":"Times New Roman, SimSun",
                    "font-size":str(pxfont)})
        text.text=note
        cell=ET.SubElement(root,"mxCell",id="diagram_note",parent="1",vertex="1",value=note,
            style=f"text;html=1;align=center;verticalAlign=middle;fontFamily=SimSun;fontSize={pxfont};")
        ET.SubElement(cell,"mxGeometry",x="0",y=str(height-35),width=str(width),height="35",attrib={"as":"geometry"})
    # Existing vector sources are backed up before every rerender.
    from datetime import datetime
    import shutil
    for suffix, element in ((".svg",svg),(".drawio",mxfile)):
        path=source.with_suffix(suffix)
        if path.exists():
            backup=ROOT/"Figure"/"bak"/f"{path.stem}_{datetime.now():%Y%m%d_%H%M%S%f}{suffix}"
            backup.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(path,backup)
        ET.ElementTree(element).write(path,encoding="utf-8",xml_declaration=True)
    out=(ROOT/spec["output"]).resolve()
    if not out.is_relative_to(ROOT/"latex"/"fig"):
        raise ValueError("Output must be under latex/fig")
    out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(out.with_suffix(".pdf"),format="pdf")
    fig.savefig(out.with_suffix(".png"),format="png",dpi=300)
    plt.close(fig)
    print(f"Rendered {source.name}: SVG + drawio + PDF + PNG")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources",nargs="+",type=Path)
    args=parser.parse_args(); plt.rcParams.update(PUB_STYLE)
    for source in args.sources: render(source)

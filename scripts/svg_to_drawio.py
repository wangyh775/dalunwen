#!/usr/bin/env python3
"""Convert a flat, semantic system SVG into an editable draw.io page.

Supported SVG subset: groups, rectangles, text/tspan, and straight M/L/H/V
paths. CSS class declarations and inherited presentation attributes are read.
Groups whose first rectangle is a boundary become real draw.io containers;
other rectangle groups become editable native nodes. Semantic paths use
data-source/data-target IDs to create attached native connectors. An optional
decorative icon group may be embedded as one vector SVG image.

Example::

    uv run python scripts/svg_to_drawio.py input.svg --page-name Overview \
      --page-id overview-v2 --output-page temp/overview-page.xml \
      --edge-label 'USB=main_usb' --edge-label 'CAN=tool_can'

Only the diagram fragment is written; this tool never edits a source SVG or
an existing draw.io document. Unsupported visual elements fail explicitly.
"""

from __future__ import annotations

import argparse
import copy
import html
import json
import math
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path


SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
NUMBER = r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?"
TOKEN = re.compile(rf"[A-Za-z]|{NUMBER}")


def tag(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def number(value: str | float | int | None, default: float = 0) -> float:
    if value is None:
        return default
    match = re.match(NUMBER, str(value))
    if not match:
        raise ValueError(f"Expected a numeric SVG coordinate, got {value!r}")
    return float(match.group())


def fmt(value: float) -> str:
    return f"{value:.5f}".rstrip("0").rstrip(".") if value else "0"


def declarations(text: str) -> dict[str, str]:
    return {
        key.strip(): value.strip()
        for fragment in text.split(";")
        if ":" in fragment
        for key, value in [fragment.split(":", 1)]
    }


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    width: float
    height: float

    def contains(self, other: "Box", tolerance: float = 0.2) -> bool:
        return (
            self.x - tolerance <= other.x
            and self.y - tolerance <= other.y
            and self.x + self.width + tolerance >= other.x + other.width
            and self.y + self.height + tolerance >= other.y + other.height
        )

    @property
    def area(self) -> float:
        return self.width * self.height

    def local(self, parent: "Box") -> "Box":
        return Box(self.x - parent.x, self.y - parent.y, self.width, self.height)


def rect_box(element: ET.Element) -> Box:
    return Box(*(number(element.get(key)) for key in ("x", "y", "width", "height")))


def path_points(path: str, curves: bool = False) -> list[tuple[float, float]]:
    """Read absolute/relative straight SVG paths, with optional cubic controls."""
    tokens = TOKEN.findall(path)
    points: list[tuple[float, float]] = []
    index = 0
    command = ""
    x = y = 0.0
    start = (0.0, 0.0)
    while index < len(tokens):
        if tokens[index].isalpha():
            command = tokens[index]
            index += 1
        if command.upper() == "Z":
            x, y = start
            points.append(start)
            command = ""
            continue
        upper = command.upper()
        if upper not in ({"M", "L", "H", "V", "C"} if curves else {"M", "L", "H", "V"}):
            raise ValueError(f"Unsupported SVG path command {command!r}: {path}")
        count = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6}[upper]
        values = list(map(float, tokens[index : index + count]))
        if len(values) != count:
            raise ValueError(f"Incomplete SVG path: {path}")
        index += count
        relative = command.islower()
        if upper in {"M", "L"}:
            x, y = (x + values[0], y + values[1]) if relative else (values[0], values[1])
            points.append((x, y))
            if upper == "M":
                start = (x, y)
                command = "l" if relative else "L"
        elif upper == "H":
            x = x + values[0] if relative else values[0]
            points.append((x, y))
        elif upper == "V":
            y = y + values[0] if relative else values[0]
            points.append((x, y))
        else:
            controls = [(values[i], values[i + 1]) for i in range(0, 6, 2)]
            if relative:
                controls = [(x + px, y + py) for px, py in controls]
            points.extend(controls)
            x, y = controls[-1]
    return points


def line_midpoint(points: list[tuple[float, float]]) -> tuple[float, float]:
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    remaining = sum(lengths) / 2
    for (a, b), length in zip(zip(points, points[1:]), lengths):
        if remaining <= length and length:
            ratio = remaining / length
            return a[0] + (b[0] - a[0]) * ratio, a[1] + (b[1] - a[1]) * ratio
        remaining -= length
    return points[-1]


class Converter:
    def __init__(self, source: ET.Element, page_name: str, page_id: str,
                 label_map: dict[str, str], icon_ids: set[str]) -> None:
        self.source = source
        self.label_map = label_map
        self.icon_ids = icon_ids
        self.used_labels: set[str] = set()
        self.styles: dict[str, dict[str, str]] = {}
        self.parent_element = {child: element for element in source.iter() for child in element}
        self.cells: dict[str, ET.Element] = {}
        self.boxes: dict[str, Box] = {"1": Box(0, 0, 0, 0)}
        self.native_nodes: set[str] = set()
        self.boundaries: set[str] = set()
        self.group_ids: dict[ET.Element, str] = {}
        self.consumed: set[ET.Element] = set()
        self.edge_paths: dict[str, list[tuple[float, float]]] = {}
        self.report: dict[str, object] = {
            "native_nodes": 0, "native_containers": 0, "native_texts": 0,
            "native_edges": 0, "attached_edges": 0, "edge_labels": 0,
            "vector_icons": 0, "skipped_empty_text": 0, "unsupported": [],
        }
        self.diagram = ET.Element("diagram", {"id": page_id, "name": page_name})
        viewbox = [number(item) for item in source.get("viewBox", "0 0 1600 1000").split()]
        if viewbox[:2] != [0, 0]:
            raise ValueError("Only SVG viewBoxes beginning at 0 0 are supported")
        self.width, self.height = viewbox[2:]
        self.model = ET.SubElement(self.diagram, "mxGraphModel", {
            "dx": fmt(self.width), "dy": fmt(self.height), "grid": "1", "gridSize": "10",
            "guides": "1", "tooltips": "1", "connect": "1", "arrows": "1", "fold": "1",
            "page": "1", "pageScale": "1", "pageWidth": fmt(self.width),
            "pageHeight": fmt(self.height), "math": "0", "shadow": "0", "background": "#ffffff",
        })
        self.root = ET.SubElement(self.model, "root")
        ET.SubElement(self.root, "mxCell", {"id": "0"})
        ET.SubElement(self.root, "mxCell", {"id": "1", "parent": "0"})
        for style in source.iter(f"{{{SVG_NS}}}style"):
            for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", style.text or ""):
                for selector in selectors.split(","):
                    self.styles[selector.strip()] = declarations(body)

    def computed(self, element: ET.Element) -> dict[str, str]:
        result: dict[str, str] = {}
        parent = self.parent_element.get(element)
        if parent is not None and tag(parent) != "svg":
            result.update(self.computed(parent))
        result.update(self.styles.get(tag(element), {}))
        for cls in element.get("class", "").split():
            result.update(self.styles.get("." + cls, {}))
        for key, value in element.attrib.items():
            if key in {"fill", "stroke", "stroke-width", "stroke-dasharray", "font-size",
                       "font-family", "font-weight", "text-anchor", "marker-start", "marker-end"}:
                result[key] = value
        result.update(declarations(element.get("style", "")))
        return result

    def new_id(self, prefix: str) -> str:
        index = 1
        while f"{prefix}_{index}" in self.cells:
            index += 1
        return f"{prefix}_{index}"

    def vertex(self, cell_id: str, box: Box, style: str, parent: str = "1",
               value: str = "", extra: dict[str, str] | None = None) -> ET.Element:
        if cell_id in self.cells:
            raise ValueError(f"Duplicate cell ID: {cell_id}")
        cell = ET.SubElement(self.root, "mxCell", {
            "id": cell_id, "value": value, "style": style, "vertex": "1", "parent": parent,
            **(extra or {}),
        })
        local = box.local(self.boxes[parent]) if parent in self.boxes else box
        ET.SubElement(cell, "mxGeometry", {
            "x": fmt(local.x), "y": fmt(local.y), "width": fmt(local.width),
            "height": fmt(local.height), "as": "geometry",
        })
        self.cells[cell_id] = cell
        self.boxes[cell_id] = box
        return cell

    def owner(self, box: Box, exclude: str | None = None) -> str:
        candidates = [cell_id for cell_id in self.native_nodes | self.boundaries
                      if cell_id != exclude and self.boxes[cell_id].contains(box)
                      and self.boxes[cell_id].area > box.area + 1]
        return min(candidates, key=lambda item: self.boxes[item].area) if candidates else "1"

    def rect_style(self, element: ET.Element, container: bool = True) -> str:
        style = self.computed(element)
        fill = style.get("fill", "none")
        stroke = style.get("stroke", "none")
        result = (f"rounded={int(number(element.get('rx')) > 0)};arcSize=8;whiteSpace=wrap;html=1;"
                  f"fillColor={fill};strokeColor={stroke};strokeWidth={style.get('stroke-width', '1')};"
                  "fontFamily=SimSun;fontStyle=0;collapsible=0;recursiveResize=0;")
        if container:
            result += "container=1;pointerEvents=0;"
        if style.get("stroke-dasharray", "none") != "none":
            result += "dashed=1;dashPattern=" + style["stroke-dasharray"] + ";fixDash=1;"
        return result

    def discover_rectangles(self) -> None:
        groups = [element for element in self.source if tag(element) == "g"]
        for group in groups:
            if group.get("id") in self.icon_ids:
                self.consumed.update(group.iter())
                continue
            rectangles = [child for child in group if tag(child) == "rect"]
            if not rectangles:
                continue
            cell_id = group.get("id") or self.new_id("group")
            self.group_ids[group] = cell_id
            if len(rectangles) == 1:
                rectangle = rectangles[0]
                self.boxes[cell_id] = rect_box(rectangle)
                classes = rectangle.get("class", "").split()
                (self.boundaries if "boundary" in classes or "sub-boundary" in classes
                 else self.native_nodes).add(cell_id)
            else:
                boxes = [rect_box(rectangle) for rectangle in rectangles]
                x = min(box.x for box in boxes)
                y = min(box.y for box in boxes)
                right = max(box.x + box.width for box in boxes)
                bottom = max(box.y + box.height for box in boxes)
                self.boxes[cell_id] = Box(x, y, right - x, bottom - y)
                self.native_nodes.add(cell_id)
        for element in self.source:
            if tag(element) != "rect":
                continue
            box = rect_box(element)
            if box == Box(0, 0, self.width, self.height):
                self.consumed.add(element)
                continue
            cell_id = "legend" if "legend-frame" in element.get("class", "").split() else self.new_id("boundary")
            while cell_id in self.boxes:
                cell_id += "_next"
            self.boxes[cell_id] = box
            self.boundaries.add(cell_id)
            self.group_ids[element] = cell_id

    def build_rectangles(self) -> None:
        entries = sorted(self.group_ids.items(), key=lambda item: -self.boxes[item[1]].area)
        for element, cell_id in entries:
            box = self.boxes[cell_id]
            parent = self.owner(box, cell_id)
            rectangles = [child for child in element if tag(child) == "rect"] if tag(element) == "g" else [element]
            if len(rectangles) == 1:
                self.vertex(cell_id, box, self.rect_style(rectangles[0]), parent)
                self.consumed.add(rectangles[0])
            else:
                self.vertex(cell_id, box, "group;html=1;container=1;pointerEvents=0;collapsible=0;", parent)
                for index, rectangle in enumerate(rectangles, 1):
                    self.vertex(f"{cell_id}_part_{index}", rect_box(rectangle), self.rect_style(rectangle, False), cell_id)
                    self.consumed.add(rectangle)
            self.consumed.add(element)
        self.report["native_nodes"] = len(self.native_nodes)
        self.report["native_containers"] = len(self.boundaries)

    def embed_icon(self, group: ET.Element) -> None:
        points: list[tuple[float, float]] = []
        for element in group:
            if tag(element) == "path":
                points.extend(path_points(element.get("d", ""), curves=True))
            elif tag(element) == "rect":
                box = rect_box(element)
                points.extend([(box.x, box.y), (box.x + box.width, box.y + box.height)])
            elif tag(element) == "circle":
                cx, cy, radius = (number(element.get(key)) for key in ("cx", "cy", "r"))
                points.extend([(cx - radius, cy - radius), (cx + radius, cy + radius)])
            else:
                raise ValueError(f"Unsupported element in vector icon: {tag(element)}")
        margin = 6
        x, y = min(point[0] for point in points) - margin, min(point[1] for point in points) - margin
        width = max(point[0] for point in points) - x + margin
        height = max(point[1] for point in points) - y + margin
        svg = ET.Element(f"{{{SVG_NS}}}svg", {
            "viewBox": f"{fmt(x)} {fmt(y)} {fmt(width)} {fmt(height)}",
            "width": fmt(width), "height": fmt(height),
        })
        svg.append(copy.deepcopy(group))
        encoded = urllib.parse.quote(ET.tostring(svg, encoding="unicode"), safe="")
        self.vertex(group.get("id", "vector_icon"), Box(x, y, width, height),
                    "shape=image;html=1;imageAspect=0;aspect=fixed;verticalLabelPosition=bottom;"
                    f"image=data:image/svg+xml,{encoded};", extra={"connectable": "0"})
        self.report["vector_icons"] = int(self.report["vector_icons"]) + 1

    def edge(self, element: ET.Element) -> None:
        edge_id = element.get("id") or self.new_id("edge")
        points = path_points(element.get("d", ""))
        if len(points) < 2:
            raise ValueError(f"Edge {edge_id} must have at least two points")
        style = self.computed(element)
        edge_style = ("edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;"
                      "html=1;curved=0;arcSize=4;fontFamily=SimSun;fontStyle=0;"
                      f"strokeColor={style.get('stroke', '#30343a')};strokeWidth={style.get('stroke-width', '1.5')};")
        end_arrow = "block" if style.get("marker-end") else "none"
        start_arrow = "block" if style.get("marker-start") else "none"
        edge_style += f"endArrow={end_arrow};startArrow={start_arrow};endFill=1;startFill=1;"
        if style.get("stroke-dasharray", "none") != "none":
            edge_style += "dashed=1;dashPattern=" + style["stroke-dasharray"] + ";fixDash=1;"
        source, target = element.get("data-source"), element.get("data-target")
        attributes = {"id": edge_id, "value": "", "edge": "1", "parent": "1"}
        attached = source in self.native_nodes and target in self.native_nodes
        if source or target:
            if not attached and (source, target) != ("legend", "legend"):
                raise ValueError(f"Unknown native edge endpoints for {edge_id}: {source!r} -> {target!r}")
        if attached:
            attributes.update({"source": str(source), "target": str(target)})
            for endpoint, prefix, point in ((source, "exit", points[0]), (target, "entry", points[-1])):
                box = self.boxes[str(endpoint)]
                px, py = (point[0] - box.x) / box.width, (point[1] - box.y) / box.height
                if not (-0.01 <= px <= 1.01 and -0.01 <= py <= 1.01):
                    raise ValueError(f"Edge {edge_id} has endpoint outside {endpoint}: {point}")
                edge_style += f"{prefix}X={fmt(px)};{prefix}Y={fmt(py)};{prefix}Dx=0;{prefix}Dy=0;{prefix}Perimeter=0;"
            self.report["attached_edges"] = int(self.report["attached_edges"]) + 1
        attributes["style"] = edge_style
        cell = ET.SubElement(self.root, "mxCell", attributes)
        self.cells[edge_id] = cell
        geometry = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
        if not attached:
            for position, point in (("sourcePoint", points[0]), ("targetPoint", points[-1])):
                ET.SubElement(geometry, "mxPoint", {"x": fmt(point[0]), "y": fmt(point[1]), "as": position})
        if len(points) > 2:
            waypoints = ET.SubElement(geometry, "Array", {"as": "points"})
            for point in points[1:-1]:
                ET.SubElement(waypoints, "mxPoint", {"x": fmt(point[0]), "y": fmt(point[1])})
        self.edge_paths[edge_id] = points
        self.consumed.add(element)
        self.report["native_edges"] = int(self.report["native_edges"]) + 1

    def text_html(self, element: ET.Element) -> str:
        def segment(value: str | None, style: dict[str, str]) -> str:
            if not value:
                return ""
            family = style.get("font-family", 'SimSun,"宋体",serif').replace('"', "'")
            return f'<span style="font-family:{html.escape(family, quote=True)}">{html.escape(value)}</span>'
        parts = [segment(element.text, self.computed(element))]
        for child in element:
            if tag(child) != "tspan" or any(key in child.attrib for key in ("x", "y", "dx", "dy", "rotate")):
                raise ValueError("Only inline tspan text without individual coordinates is supported")
            parts.append(self.text_html(child))
            parts.append(segment(child.tail, self.computed(element)))
        return "".join(parts)

    def text(self, element: ET.Element) -> None:
        plain = "".join(element.itertext())
        if not plain.strip():
            self.report["skipped_empty_text"] = int(self.report["skipped_empty_text"]) + 1
            self.consumed.update(element.iter())
            return
        style = self.computed(element)
        size = number(style.get("font-size"), 24)
        width = sum(0.56 if ord(character) < 128 else 1 for character in plain) * size + 4
        height = size * 1.3
        x, y = number(element.get("x")), number(element.get("y"))
        anchor = style.get("text-anchor", "start")
        left = x - width / 2 if anchor == "middle" else x - width if anchor == "end" else x
        box = Box(left, y - height / 2, width, height)
        parent_element = self.parent_element.get(element)
        parent = self.group_ids.get(parent_element, self.owner(box))
        cell_id = self.new_id("text")
        native_style = (f"text;html=1;strokeColor=none;fillColor=none;align={ {'start': 'left', 'middle': 'center', 'end': 'right'}.get(anchor, 'left') };"
                        f"verticalAlign=middle;whiteSpace=nowrap;overflow=visible;spacing=0;fontSize={fmt(size)};"
                        f"fontFamily=SimSun;fontColor={style.get('fill', '#181818')};fontStyle=0;resizable=0;")
        edge_id = self.label_map.get(plain.strip())
        if edge_id:
            if edge_id not in self.edge_paths:
                raise ValueError(f"Label {plain!r} refers to missing edge {edge_id!r}")
            parent = edge_id
            cell = ET.SubElement(self.root, "mxCell", {
                "id": cell_id, "value": self.text_html(element), "style": native_style,
                "vertex": "1", "connectable": "0", "parent": edge_id,
            })
            geometry = ET.SubElement(cell, "mxGeometry", {
                "x": "0", "y": "0", "width": fmt(width), "height": fmt(height),
                "relative": "1", "as": "geometry",
            })
            midpoint = line_midpoint(self.edge_paths[edge_id])
            ET.SubElement(geometry, "mxPoint", {
                "x": fmt(box.x - midpoint[0]), "y": fmt(box.y - midpoint[1]), "as": "offset",
            })
            self.cells[cell_id] = cell
            self.used_labels.add(plain.strip())
            self.report["edge_labels"] = int(self.report["edge_labels"]) + 1
        else:
            self.vertex(cell_id, box, native_style, parent, self.text_html(element), {"connectable": "0"})
        self.consumed.update(element.iter())
        self.report["native_texts"] = int(self.report["native_texts"]) + 1

    def validate(self) -> None:
        cells = list(self.root)
        identifiers = [cell.get("id") for cell in cells]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError("Duplicate XML cell identifiers")
        for cell in cells:
            for attribute in ("parent", "source", "target"):
                if cell.get(attribute) and cell.get(attribute) not in identifiers:
                    raise ValueError(f"Missing {attribute} reference on cell {cell.get('id')}")
            if cell.get("edge") == "1":
                geometry = cell.find("mxGeometry")
                if geometry is None or geometry.get("relative") != "1":
                    raise ValueError(f"Invalid native edge geometry: {cell.get('id')}")
        missing_labels = set(self.label_map) - self.used_labels
        if missing_labels:
            raise ValueError("Edge label text not found in SVG: " + ", ".join(sorted(missing_labels)))
        for element in self.source.iter():
            if element in self.consumed or tag(element) in {"svg", "title", "desc", "defs", "style", "marker"}:
                continue
            ancestors = []
            parent = self.parent_element.get(element)
            while parent is not None:
                ancestors.append(parent)
                parent = self.parent_element.get(parent)
            if any(tag(ancestor) == "defs" for ancestor in ancestors):
                continue
            self.report["unsupported"].append(f"{tag(element)}#{element.get('id', '')}")
        if self.report["unsupported"]:
            raise ValueError("Unsupported SVG elements: " + ", ".join(self.report["unsupported"]))
        self.report["total_cells"] = len(cells)
        self.report["validated"] = True

    def convert(self) -> ET.Element:
        for element in self.source.iter():
            ancestor = element
            exempt = False
            while ancestor is not None:
                if tag(ancestor) == "defs" or ancestor.get("id") in self.icon_ids:
                    exempt = True
                    break
                ancestor = self.parent_element.get(ancestor)
            if not exempt:
                unsupported = set(element.attrib) & {"transform", "clip-path", "mask", "filter", "opacity", "fill-opacity", "stroke-opacity"}
                if unsupported:
                    raise ValueError(f"Unsupported visual attributes on {tag(element)}#{element.get('id', '')}: {', '.join(sorted(unsupported))}")
        self.vertex("background", Box(0, 0, self.width, self.height),
                    "rounded=0;html=1;fillColor=#ffffff;strokeColor=none;locked=1;"
                    "selectable=0;movable=0;resizable=0;rotatable=0;deletable=0;", extra={"connectable": "0"})
        self.discover_rectangles()
        self.build_rectangles()
        for element in self.source:
            if tag(element) == "g" and element.get("id") in self.icon_ids:
                self.embed_icon(element)
        for element in self.source.iter():
            if element not in self.consumed and tag(element) == "path":
                ancestors = []
                parent = self.parent_element.get(element)
                while parent is not None:
                    ancestors.append(parent)
                    parent = self.parent_element.get(parent)
                if not any(tag(ancestor) == "defs" for ancestor in ancestors):
                    self.edge(element)
        for element in self.source.iter():
            if element not in self.consumed and tag(element) == "text":
                self.text(element)
        self.validate()
        return self.diagram


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input_svg", type=Path)
    parser.add_argument("--page-name", required=True)
    parser.add_argument("--page-id", required=True)
    parser.add_argument("--output-page", required=True, type=Path)
    parser.add_argument("--edge-label", action="append", default=[], metavar="TEXT=EDGE_ID")
    parser.add_argument("--vector-icon", action="append", default=["printer_illustration"], metavar="SVG_GROUP_ID")
    arguments = parser.parse_args()
    labels: dict[str, str] = {}
    for mapping in arguments.edge_label:
        if "=" not in mapping:
            parser.error("--edge-label requires TEXT=EDGE_ID")
        label, edge_id = mapping.rsplit("=", 1)
        if not label or not edge_id or label in labels:
            parser.error("Each --edge-label must have unique nonempty TEXT and nonempty EDGE_ID")
        labels[label] = edge_id
    try:
        converter = Converter(ET.parse(arguments.input_svg).getroot(), arguments.page_name,
                              arguments.page_id, labels, set(arguments.vector_icon))
        diagram = converter.convert()
        ET.indent(diagram, space="  ")
        arguments.output_page.parent.mkdir(parents=True, exist_ok=True)
        ET.ElementTree(diagram).write(arguments.output_page, encoding="utf-8", xml_declaration=True)
        ET.parse(arguments.output_page)
        print(json.dumps({"output": str(arguments.output_page), **converter.report}, ensure_ascii=False, indent=2))
    except (ValueError, ET.ParseError) as error:
        print(f"Conversion failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

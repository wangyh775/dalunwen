# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "nicegui>=3.0.0",
#     "pyyaml>=6.0",
# ]
# ///
# -*- coding: utf-8 -*-
"""高温 FFF 3D 打印机控制系统 · 树形 SSOT 可视化表格管理工作台。

基于 NiceGUI 与 AG-Grid 构建：
- 采用企业级交互式表格 (AG-Grid) 呈现与编辑参数
- 支持单元格即时编辑、下拉量纲白名单选择、键盘快捷键与复制粘贴
- 深度联动 ssot_manager 核心后端 (Schema 校验、YAML 排版、LaTeX 宏导出、三线表生成)

启动方式:
    uv run --with nicegui --with pyyaml python scripts/ssot_web.py
"""

from __future__ import annotations

import ast
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Any

from nicegui import app, ui

# 载入核心管理模块
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ssot_manager
from ssot_manager import (
    DATA_DIR,
    LATEX_DEFS_DEFAULT,
    PROJECT_ROOT,
    SSOT_MANIFEST,
    UNIT_WHITELIST,
    format_all_yaml_files,
    format_latex_number,
    format_parameter_dict,
    generate_latex_macros,
    get_manifest,
    read_yaml,
    save_manifest,
    to_camel_case,
    validate_parameter,
    validate_tree,
    write_yaml,
)

# ==============================================================================
# 全局应用状态
# ==============================================================================
class AppState:
    def __init__(self) -> None:
        self.current_domain: str = ""
        self.current_section: str = ""
        self.current_file_rel: str = ""
        self.current_status: str = "active"
        self.current_desc: str = ""
        self.grid: Any = None
        self.table_container: Any = None
        self.sidebar_container: Any = None
        self.header_stats_container: Any = None


state = AppState()


# ==============================================================================
# 数据转换辅助函数
# ==============================================================================
def section_to_aggrid_rows(section_name: str, sec_dict: dict[str, Any]) -> list[dict[str, Any]]:
    """将 section 参数字典解析为 AG-Grid 渲染行。"""
    rows: list[dict[str, Any]] = []
    sec_camel = to_camel_case(section_name)

    for p_key, p_val in sec_dict.items():
        if not isinstance(p_val, dict):
            continue
        if p_val.get("type") == "table":
            continue

        is_stat = "mean" in p_val or "std" in p_val
        val_or_mean = p_val.get("mean") if is_stat else p_val.get("value", "")
        std_val = p_val.get("std", "") if is_stat else ""
        unit_val = p_val.get("unit", "")
        desc_val = p_val.get("description", "")
        source_val = p_val.get("source", "")
        symbol_val = p_val.get("symbol", "")

        bounds_val = ""
        if "bounds" in p_val:
            b = p_val["bounds"]
            bounds_val = str(b) if isinstance(b, (list, tuple)) else f"[{b}]"

        p_camel = to_camel_case(p_key)
        macro_name = f"\\SSOT{sec_camel}{p_camel}" + ("Mean" if is_stat else "")

        rows.append({
            "key": p_key,
            "type": "statistical" if is_stat else "scalar",
            "value_or_mean": str(val_or_mean) if val_or_mean is not None else "",
            "std": str(std_val) if std_val is not None else "",
            "unit": unit_val,
            "symbol": symbol_val,
            "description": desc_val,
            "source": source_val,
            "bounds": bounds_val,
            "latex_macro": macro_name,
        })
    return rows


def parse_numeric(val: Any) -> int | float | str:
    """尝试将字符串或原始数据转为整型或浮点数。"""
    if isinstance(val, (int, float)):
        return val
    s = str(val).strip()
    if not s:
        return ""
    try:
        if "." in s or "e" in s.lower():
            return float(s)
        return int(s)
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return s


def parse_bounds(bounds_str: str) -> list[float] | None:
    """解析 bounds 表达式，如 '[0.1, 1.2]' 或 '0.1, 1.2'。"""
    s = bounds_str.strip()
    if not s:
        return None
    try:
        parsed = ast.literal_eval(s)
        if isinstance(parsed, (list, tuple)) and len(parsed) == 2:
            return [float(parsed[0]), float(parsed[1])]
    except Exception:
        pass
    parts = re.split(r"[,;，\s]+", s.strip("[]()"))
    if len(parts) == 2:
        try:
            return [float(parts[0]), float(parts[1])]
        except ValueError:
            pass
    return None


def generate_booktabs_latex(domain: str, section: str, rows: list[dict[str, Any]]) -> str:
    """自动生成出版级 LaTeX 三线表 (Booktabs) 代码。"""
    lines = [
        r"\begin{table}[htbp]",
        r"  \centering",
        f"  \\caption{{{domain} - {section} 参数数据汇总表}}",
        f"  \\label{{tab:{section}}}",
        r"  \begin{tabular}{lllll}",
        r"    \toprule",
        r"    参数项 & 符号 & 标称值/统计量 & 量纲 & 物理释义与数据源 \\",
        r"    \midrule",
    ]

    for r in rows:
        key = r.get("key", "").replace("_", r"\_")
        sym = r.get("symbol", "").strip()
        sym_latex = f"${sym}$" if sym else "--"
        val = r.get("value_or_mean", "")
        std = r.get("std", "")
        unit = r.get("unit", "")
        unit_str = f"\\mathrm{{{unit}}}" if unit and unit != "-" else ""
        desc = r.get("description", "")
        src = r.get("source", "")
        note = f"{desc} ({src})" if src else desc

        if std:
            num_expr = f"${val} \\pm {std}$"
        elif val != "":
            num_expr = f"${val}$"
        else:
            num_expr = "--"

        lines.append(f"    {key} & {sym_latex} & {num_expr} & {unit_str} & {note} \\\\")

    lines.extend([
        r"    \bottomrule",
        r"  \end{tabular}",
        r"\end{table}",
    ])
    return "\n".join(lines)


# ==============================================================================
# UI 逻辑构建
# ==============================================================================
@ui.page("/")
def main_page() -> None:
    # 自定义样式注入 (现代化科研工作台风格)
    ui.add_head_html("""
    <style>
        body { font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif; }
        .ag-theme-alpine { font-size: 13px !important; }
        .ag-header-cell-label { font-weight: 600; color: #1e293b; }
        .macro-chip { font-family: 'Consolas', 'Courier New', monospace; background: #f1f5f9; padding: 2px 6px; border-radius: 4px; }
    </style>
    """)

    # 1. 顶部 Header
    with ui.header().classes("bg-slate-900 text-white px-6 py-3 flex items-center justify-between shadow-md"):
        with ui.row().classes("items-center gap-3"):
            ui.icon("precision_manufacturing", size="md").classes("text-sky-400")
            with ui.column().classes("gap-0"):
                ui.label("高温 FFF 3D 打印机控制系统").classes("text-lg font-bold leading-tight tracking-wide")
                ui.label("树形 SSOT (Single Source of Truth) 参数管理工作台").classes("text-xs text-slate-400")

        # 统计徽章容器
        state.header_stats_container = ui.row().classes("items-center gap-4 text-xs")
        refresh_header_stats()

        # 核心功能按键
        with ui.row().classes("items-center gap-2"):
            ui.button("全树体检", icon="health_and_safety", on_click=open_validate_dialog).props("outline color=white dense")
            ui.button("排版美化", icon="auto_fix_high", on_click=action_format_all).props("outline color=white dense")
            ui.button("导出 LaTeX", icon="receipt_long", on_click=action_export_latex).props("color=sky-500 dense")

    # 2. 主页面布局 (侧边栏 + 主表格区)
    with ui.row().classes("w-full min-h-[calc(100vh-64px)] no-wrap items-stretch gap-0 bg-slate-50"):
        # 左侧目录树
        with ui.column().classes("w-80 border-r border-slate-200 bg-white p-4 gap-4 shrink-0 shadow-sm"):
            with ui.row().classes("w-full items-center justify-between"):
                ui.label("📂 领域模块清单").classes("font-bold text-slate-800 text-sm")
                ui.button(icon="add", on_click=open_register_dialog).props("flat round dense size=sm color=primary").tooltip("注册新模块")

            state.sidebar_container = ui.column().classes("w-full gap-2")
            refresh_sidebar()

        # 右侧主内容编辑区
        with ui.column().classes("flex-grow p-6 gap-4 overflow-x-hidden"):
            state.table_container = ui.column().classes("w-full gap-4")
            # 默认加载第一个活跃模块
            manifest = get_manifest()
            modules = [m for m in manifest.get("modules", []) if m.get("status") == "active"]
            if modules:
                load_module_view(modules[0]["domain"], modules[0]["section"])
            else:
                with state.table_container:
                    ui.label("当前没有活跃模块，请在左侧点击 '+' 注册新模块。").classes("text-slate-500 italic p-8 text-center w-full")


def refresh_header_stats() -> None:
    """刷新顶部状态统计指标。"""
    if not state.header_stats_container:
        return
    state.header_stats_container.clear()
    manifest = get_manifest()
    modules = manifest.get("modules", [])
    active_mods = [m for m in modules if m.get("status") == "active"]
    errors, total_params = validate_tree()
    crit_errs = [e for e in errors if e.severity == "ERROR"]

    with state.header_stats_container:
        ui.badge(f"活跃模块: {len(active_mods)} / {len(modules)}", color="slate").props("outline")
        ui.badge(f"参数总数: {total_params}", color="sky")
        if crit_errs:
            ui.badge(f"异常: {len(crit_errs)} 处", color="red").props("outline")
        else:
            ui.badge("契约正常", color="green")


def refresh_sidebar() -> None:
    """刷新侧边栏模块树。"""
    if not state.sidebar_container:
        return
    state.sidebar_container.clear()
    manifest = get_manifest()
    modules = manifest.get("modules", [])

    # 按领域分组
    domains: dict[str, list[dict[str, Any]]] = {}
    for m in modules:
        domains.setdefault(m["domain"], []).append(m)

    with state.sidebar_container:
        for dom, m_list in sorted(domains.items()):
            with ui.expansion(f"{dom} ({len(m_list)})", value=True).classes("w-full border border-slate-100 rounded-lg"):
                with ui.list().classes("w-full dense"):
                    for mod in m_list:
                        is_active = (mod["status"] == "active")
                        is_selected = (mod["domain"] == state.current_domain and mod["section"] == state.current_section)

                        card_classes = "w-full cursor-pointer px-3 py-2 rounded transition-all text-xs flex items-center justify-between "
                        if is_selected:
                            card_classes += "bg-sky-100 text-sky-900 font-semibold border-l-4 border-sky-500"
                        else:
                            card_classes += "hover:bg-slate-100 text-slate-700"

                        with ui.item().classes(card_classes).on("click", lambda m=mod: load_module_view(m["domain"], m["section"])):
                            with ui.column().classes("gap-0.5 overflow-hidden"):
                                ui.label(mod["section"]).classes("truncate")
                                ui.label(mod.get("description", "")).classes("text-[10px] text-slate-400 truncate max-w-[180px]")
                            status = mod.get("status", "active")
                            if status == "active":
                                ui.icon("circle", size="xs").classes("text-emerald-500 shrink-0").tooltip("活跃中")
                            elif status == "disabled":
                                ui.icon("pause_circle", size="xs").classes("text-amber-500 shrink-0").tooltip("已停用")
                            else:
                                ui.icon("archive", size="xs").classes("text-slate-400 shrink-0").tooltip("已归档")


def load_module_view(domain: str, section: str) -> None:
    """加载并渲染特定模块的 AG-Grid 数据表格。"""
    state.current_domain = domain
    state.current_section = section

    manifest = get_manifest()
    mod = next((m for m in manifest.get("modules", []) if m["domain"] == domain and m["section"] == section), None)
    if not mod:
        return

    state.current_file_rel = mod["file"]
    state.current_status = mod.get("status", "active")
    state.current_desc = mod.get("description", "")

    # 重新渲染主工作台
    state.table_container.clear()
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    file_path = tree_root / state.current_file_rel

    data = read_yaml(file_path) if file_path.exists() else {}
    sec_dict = data.get(section, {})
    grid_rows = section_to_aggrid_rows(section, sec_dict)

    with state.table_container:
        # 1. 模块信息横幅 (Banner)
        with ui.card().classes("w-full bg-white p-4 shadow-sm border border-slate-200"):
            with ui.row().classes("w-full items-center justify-between"):
                with ui.row().classes("items-center gap-3"):
                    ui.icon("dataset", size="md").classes("text-sky-600")
                    with ui.column().classes("gap-0.5"):
                        with ui.row().classes("items-center gap-2"):
                            ui.label(f"{domain} / {section}").classes("text-base font-bold text-slate-800")
                            if state.current_status == "active":
                                ui.badge("active", color="emerald").props("outline")
                            elif state.current_status == "disabled":
                                ui.badge("disabled", color="amber").props("outline")
                            else:
                                ui.badge("archived", color="grey").props("outline")
                        ui.label(state.current_desc).classes("text-xs text-slate-500")

                # 操作按钮组
                with ui.row().classes("items-center gap-2"):
                    if state.current_status == "active":
                        ui.button("停用模块", icon="pause", on_click=action_toggle_module_status).props("dense outline color=amber size=sm")
                    else:
                        ui.button("启用模块", icon="play_arrow", on_click=action_toggle_module_status).props("dense outline color=emerald size=sm")

                    ui.button("归档注销", icon="archive", on_click=open_unregister_dialog).props("dense flat color=negative size=sm")

        # 2. 表格操作工具栏 (Toolbar)
        with ui.row().classes("w-full items-center justify-between mt-2"):
            with ui.row().classes("items-center gap-2"):
                ui.button("保存修改 (Save)", icon="save", on_click=action_save_grid_data).props("color=sky-600")
                ui.button("添加参数 (Add Row)", icon="add_circle", on_click=action_add_row).props("outline color=sky-600")
                ui.button("删除选中行", icon="delete_outline", on_click=action_delete_selected_rows).props("flat color=negative")
                ui.button("重载 (Reload)", icon="refresh", on_click=lambda: load_module_view(domain, section)).props("flat color=slate")

            with ui.row().classes("items-center gap-2"):
                ui.button("导出 LaTeX 三线表", icon="table_chart", on_click=lambda: open_booktabs_dialog(grid_rows)).props("outline color=indigo-600 dense")

        # 3. 核心交互式 AG-Grid 表格组件
        column_defs = [
            {
                "headerName": "",
                "field": "select",
                "checkboxSelection": True,
                "headerCheckboxSelection": True,
                "width": 50,
                "pinned": "left",
                "suppressMenu": True,
            },
            {
                "headerName": "参数键名 (Key)",
                "field": "key",
                "editable": True,
                "width": 170,
                "sortable": True,
                "filter": True,
                "cellStyle": {"fontWeight": "600", "color": "#0284c7"},
            },
            {
                "headerName": "类型",
                "field": "type",
                "editable": True,
                "width": 110,
                "cellEditor": "agSelectCellEditor",
                "cellEditorParams": {"values": ["scalar", "statistical"]},
            },
            {
                "headerName": "数值 / 样本均值",
                "field": "value_or_mean",
                "editable": True,
                "width": 150,
                "cellStyle": {"fontFamily": "Consolas, monospace"},
            },
            {
                "headerName": "标准差 (Std)",
                "field": "std",
                "editable": True,
                "width": 120,
                "cellStyle": {"fontFamily": "Consolas, monospace", "color": "#64748b"},
            },
            {
                "headerName": "量纲 (Unit)",
                "field": "unit",
                "editable": True,
                "width": 110,
                "cellEditor": "agSelectCellEditor",
                "cellEditorParams": {"values": sorted(list(UNIT_WHITELIST))},
                "cellStyle": {"fontWeight": "500", "color": "#d97706"},
            },
            {
                "headerName": "符号 (Symbol)",
                "field": "symbol",
                "editable": True,
                "width": 120,
                "cellStyle": {"fontFamily": "Consolas, monospace"},
            },
            {
                "headerName": "物理释义 / 含义说明",
                "field": "description",
                "editable": True,
                "width": 260,
            },
            {
                "headerName": "数据来源出处 (Source)",
                "field": "source",
                "editable": True,
                "width": 190,
            },
            {
                "headerName": "合理区间 [min, max]",
                "field": "bounds",
                "editable": True,
                "width": 140,
                "cellStyle": {"fontFamily": "Consolas, monospace", "color": "#475569"},
            },
            {
                "headerName": "LaTeX 宏引用",
                "field": "latex_macro",
                "editable": False,
                "width": 260,
                "cellRenderer": "function(params) { return '<span class=\"macro-chip\">' + params.value + '</span>'; }",
            },
        ]

        state.grid = ui.aggrid({
            "columnDefs": column_defs,
            "rowData": grid_rows,
            "rowSelection": "multiple",
            "stopEditingWhenCellsLoseFocus": True,
            "animateRows": True,
            "defaultColDef": {
                "resizable": True,
                "sortable": True,
                "filter": True,
            },
        }).classes("w-full h-[540px] shadow-sm rounded-lg border border-slate-200 ag-theme-alpine")

    refresh_sidebar()
    refresh_header_stats()


# ==============================================================================
# 表格操作事件动作
# ==============================================================================
async def action_save_grid_data() -> None:
    """读取 AG-Grid 编辑后的完整数据并写回 YAML 文件。"""
    if not state.grid:
        return

    client_rows = await state.grid.get_client_data()
    manifest = get_manifest()
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    file_path = tree_root / state.current_file_rel

    new_sec_dict: dict[str, Any] = {}
    sec_camel = to_camel_case(state.current_section)

    for r in client_rows:
        key = str(r.get("key", "")).strip()
        if not key:
            continue

        p_type = r.get("type", "scalar")
        desc = str(r.get("description", "")).strip()
        unit = str(r.get("unit", "")).strip()
        source = str(r.get("source", "")).strip()
        symbol = str(r.get("symbol", "")).strip()
        bounds_str = str(r.get("bounds", "")).strip()

        param_dict: dict[str, Any] = {
            "description": desc,
            "unit": unit,
            "source": source,
        }
        if symbol:
            param_dict["symbol"] = symbol

        b_parsed = parse_bounds(bounds_str)
        if b_parsed:
            param_dict["bounds"] = b_parsed

        if p_type == "statistical":
            param_dict["mean"] = parse_numeric(r.get("value_or_mean", 0.0))
            param_dict["std"] = parse_numeric(r.get("std", 0.0))
        else:
            param_dict["value"] = parse_numeric(r.get("value_or_mean", 0.0))

        # 契约单体校验
        errs = validate_parameter(str(state.current_file_rel), key, param_dict)
        crit = [e for e in errs if e.severity == "ERROR"]
        if crit:
            ui.notify(f"参数 '{key}' 校验不通过: {crit[0].message}", type="negative")
            return

        new_sec_dict[key] = format_parameter_dict(param_dict)

    # 包装并写入 YAML
    yaml_data = {state.current_section: new_sec_dict}
    write_yaml(file_path, yaml_data)

    # 自动重整排版并刷新视图
    format_all_yaml_files()
    ui.notify(f"模块 '{state.current_section}' 已成功保存！", type="positive", icon="check_circle")
    load_module_view(state.current_domain, state.current_section)


async def action_add_row() -> None:
    """向表格追加新行。"""
    if not state.grid:
        return
    client_rows = await state.grid.get_client_data()
    sec_camel = to_camel_case(state.current_section)
    new_key = f"new_param_{len(client_rows) + 1}"
    new_row = {
        "key": new_key,
        "type": "scalar",
        "value_or_mean": "0.0",
        "std": "",
        "unit": "-",
        "symbol": "",
        "description": "新参数说明",
        "source": "手册/实测",
        "bounds": "[0.0, 100.0]",
        "latex_macro": f"\\SSOT{sec_camel}{to_camel_case(new_key)}",
    }
    client_rows.append(new_row)
    state.grid.options["rowData"] = client_rows
    state.grid.update()
    ui.notify(f"已添加新行: {new_key}，请双击编辑后点击保存", type="info")


async def action_delete_selected_rows() -> None:
    """删除 AG-Grid 中选中的行。"""
    if not state.grid:
        return
    selected = await state.grid.get_selected_rows()
    if not selected:
        ui.notify("请先勾选需要删除的参数行", type="warning")
        return

    keys_to_del = {r["key"] for r in selected}
    client_rows = await state.grid.get_client_data()
    remaining = [r for r in client_rows if r["key"] not in keys_to_del]

    state.grid.options["rowData"] = remaining
    state.grid.update()
    ui.notify(f"已移除 {len(selected)} 行参数，点击【保存修改】后永久生效", type="info")


def action_toggle_module_status() -> None:
    """切换当前模块的 active / disabled 状态。"""
    manifest = get_manifest()
    for m in manifest.get("modules", []):
        if m["domain"] == state.current_domain and m["section"] == state.current_section:
            if m.get("status") == "active":
                m["status"] = "disabled"
                ui.notify(f"模块 '{m['section']}' 已切换为停用状态", type="warning")
            else:
                m["status"] = "active"
                ui.notify(f"模块 '{m['section']}' 已重新激活", type="positive")
            break
    save_manifest(manifest)
    load_module_view(state.current_domain, state.current_section)


def action_format_all() -> None:
    """一键美化全树 YAML。"""
    count = format_all_yaml_files()
    ui.notify(f"全树排版美化完成，共规范化 {count} 个文件！", type="positive", icon="auto_fix_high")
    load_module_view(state.current_domain, state.current_section)


def action_export_latex() -> None:
    """一键导出 LaTeX 宏定义文件。"""
    content = generate_latex_macros()
    out_path = LATEX_DEFS_DEFAULT
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
        ui.notify("已成功更新 latex/ssot_defs.tex 宏定义库！", type="positive", icon="receipt_long")
    except OSError as err:
        ui.notify(f"写入 LaTeX 宏定义失败: {err}", type="negative")


# ==============================================================================
# 弹窗逻辑 (Dialogs)
# ==============================================================================
def open_validate_dialog() -> None:
    """全树体检结果弹窗。"""
    errors, total = validate_tree()
    crit = [e for e in errors if e.severity == "ERROR"]
    warn = [e for e in errors if e.severity == "WARNING"]

    with ui.dialog() as dialog, ui.card().classes("w-[640px] max-w-[90vw] p-6 gap-4"):
        with ui.row().classes("items-center justify-between w-full border-b pb-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("health_and_safety", size="md").classes("text-sky-600")
                ui.label("SSOT 全树数据契约体检报告").classes("text-base font-bold text-slate-800")
            ui.button(icon="close", on_click=dialog.close).props("flat round dense")

        ui.label(f"本次共扫描检查了 {total} 个参数项。").classes("text-xs text-slate-500")

        if not errors:
            with ui.column().classes("w-full items-center p-6 bg-emerald-50 rounded-lg"):
                ui.icon("check_circle", size="xl").classes("text-emerald-500")
                ui.label("完美！未发现任何合规性问题").classes("font-bold text-emerald-800 mt-2")
                ui.label("全树必填字段完整、量纲全部符合白名单、数值均在合理边界内。").classes("text-xs text-emerald-600")
        else:
            with ui.scroll_area().classes("h-72 w-full pr-2"):
                for err in crit:
                    with ui.card().classes("w-full bg-red-50 border border-red-200 p-2 text-xs mb-2"):
                        ui.label(f"❌ [{err.file_path}] -> '{err.param_name}'").classes("font-bold text-red-800")
                        ui.label(err.message).classes("text-red-600")
                for w in warn:
                    with ui.card().classes("w-full bg-amber-50 border border-amber-200 p-2 text-xs mb-2"):
                        ui.label(f"⚠️ [{w.file_path}] -> '{w.param_name}'").classes("font-bold text-amber-800")
                        ui.label(w.message).classes("text-amber-700")

        with ui.row().classes("justify-end w-full pt-2"):
            ui.button("确定", on_click=dialog.close).props("color=primary dense")
    dialog.open()


def open_register_dialog() -> None:
    """注册新模块弹窗。"""
    with ui.dialog() as dialog, ui.card().classes("w-96 p-6 gap-3"):
        ui.label("➕ 注册新 SSOT 模块").classes("text-base font-bold text-slate-800 border-b pb-2")

        dom_input = ui.input("领域名 (Domain)", placeholder="例如: motion_control").classes("w-full dense")
        sec_input = ui.input("小节名 (Section)", placeholder="例如: belt_specs").classes("w-full dense")
        desc_input = ui.input("中文描述", placeholder="例如: 同步带传动与刚度参数").classes("w-full dense")

        def submit() -> None:
            dom = dom_input.value.strip()
            sec = sec_input.value.strip()
            desc = desc_input.value.strip() or f"{dom} {sec} 模块"
            if not dom or not sec:
                ui.notify("领域名和节名不可为空！", type="warning")
                return

            manifest = get_manifest()
            for m in manifest.get("modules", []):
                if m["domain"] == dom and m["section"] == sec:
                    ui.notify(f"模块 {dom}.{sec} 已存在！", type="negative")
                    return

            # 创建骨架文件
            rel_file = f"{dom}/{sec}.yaml"
            tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
            target_file = tree_root / rel_file
            if not target_file.exists():
                template_data = {
                    sec: {
                        "example_param": {
                            "description": "示例标量参数",
                            "value": 0.0,
                            "unit": "-",
                            "source": "设计选型",
                            "bounds": [0.0, 100.0],
                        }
                    }
                }
                write_yaml(target_file, template_data)

            manifest.setdefault("modules", []).append({
                "domain": dom,
                "section": sec,
                "file": rel_file,
                "status": "active",
                "description": desc,
            })
            save_manifest(manifest)
            dialog.close()
            ui.notify(f"成功创建并注册模块: {dom}.{sec}", type="positive")
            load_module_view(dom, sec)

        with ui.row().classes("justify-end w-full gap-2 pt-2"):
            ui.button("取消", on_click=dialog.close).props("flat dense")
            ui.button("确认创建", on_click=submit).props("color=primary dense")
    dialog.open()


def open_unregister_dialog() -> None:
    """注销归档确认弹窗。"""
    with ui.dialog() as dialog, ui.card().classes("w-96 p-6 gap-3"):
        ui.label("⚠️ 确认注销并归档模块？").classes("text-base font-bold text-red-700")
        ui.label(f"即将注销: {state.current_domain} / {state.current_section}").classes("text-xs text-slate-600 font-semibold")
        ui.label("注销后，原文件将被移动至 data/ssot/_archive/，不再参与全局加载和宏导出。").classes("text-xs text-slate-500")

        reason_input = ui.input("注销原因", value="章节重构合并").classes("w-full dense")

        def confirm() -> None:
            reason = reason_input.value.strip()
            manifest = get_manifest()
            tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
            archive_dir = tree_root / "_archive"
            archive_dir.mkdir(parents=True, exist_ok=True)

            mod = next((m for m in manifest.get("modules", []) if m["domain"] == state.current_domain and m["section"] == state.current_section), None)
            if not mod:
                return

            src_file = tree_root / mod["file"]
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            dest_file = archive_dir / f"{state.current_domain}_{state.current_section}_{timestamp}.yaml"

            if src_file.exists():
                try:
                    src_file.rename(dest_file)
                except OSError as err:
                    ui.notify(f"归档文件失败: {err}", type="negative")
                    return

            mod["status"] = "archived"
            mod["archive_file"] = str(dest_file.relative_to(tree_root))
            save_manifest(manifest)
            dialog.close()
            ui.notify(f"模块 '{state.current_section}' 已安全移动至归档区！", type="info")

            active_mods = [m for m in manifest.get("modules", []) if m.get("status") == "active"]
            if active_mods:
                load_module_view(active_mods[0]["domain"], active_mods[0]["section"])
            else:
                refresh_sidebar()

        with ui.row().classes("justify-end w-full gap-2 pt-2"):
            ui.button("取消", on_click=dialog.close).props("flat dense")
            ui.button("确认归档", on_click=confirm).props("color=negative dense")
    dialog.open()


def open_booktabs_dialog(rows: list[dict[str, Any]]) -> None:
    """弹出标准三线表 LaTeX 代码弹窗。"""
    latex_code = generate_booktabs_latex(state.current_domain, state.current_section, rows)

    with ui.dialog() as dialog, ui.card().classes("w-[700px] max-w-[90vw] p-6 gap-3"):
        with ui.row().classes("items-center justify-between w-full border-b pb-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("table_chart", size="md").classes("text-indigo-600")
                ui.label(f"LaTeX 三线表代码 · {state.current_section}").classes("text-base font-bold text-slate-800")
            ui.button(icon="close", on_click=dialog.close).props("flat round dense")

        ui.label("以下为根据当前参数表格全自动生成的标准 Booktabs 代码，直接复制可粘贴至 LaTeX 正文中：").classes("text-xs text-slate-500")

        code_area = ui.textarea(value=latex_code).classes("w-full h-72 font-mono text-xs").props("readonly outlined")

        with ui.row().classes("justify-end w-full gap-2 pt-2"):
            def copy_code() -> None:
                ui.clipboard.write(latex_code)
                ui.notify("已复制三线表 LaTeX 代码到剪贴板！", type="positive", icon="content_copy")

            ui.button("复制到剪贴板", icon="content_copy", on_click=copy_code).props("color=indigo-600 dense")
            ui.button("关闭", on_click=dialog.close).props("flat dense")
    dialog.open()


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        title="SSOT 参数管理工作台",
        port=8501,
        reload=False,
        show=True,
    )

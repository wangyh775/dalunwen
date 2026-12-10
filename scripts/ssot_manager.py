# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pyyaml>=6.0",
# ]
# ///
# -*- coding: utf-8 -*-
"""SSOT (Single Source of Truth) 管理系统核心脚本。

具备命令行工具 (CLI) 与 Python 导入库双重功能：
1. CLI: register, disable, enable, unregister, list, validate, format, export-latex, get, search
2. Python API: from ssot_manager import load_ssot
"""

from __future__ import annotations

import argparse
import datetime
import io
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml

# ==============================================================================
# 路径与全局常量
# ==============================================================================
# 解决 Windows 终端输出 UTF-8 编码问题
if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except (AttributeError, io.UnsupportedOperation, OSError):
        pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SSOT_MANIFEST = DATA_DIR / "ssot.yaml"
LATEX_DEFS_DEFAULT = PROJECT_ROOT / "latex" / "ssot_defs.tex"
CHAPTERS_DIR = PROJECT_ROOT / "latex" / "chapters"

# 规范化学术量纲白名单
UNIT_WHITELIST = {
    # 温度
    "°C", "K",
    # 长度 / 几何 / 角度
    "mm", "μm", "um", "m", "cm", "nm", "°", "deg", "rad", "m^2",
    # 时间 / 频率
    "s", "ms", "μs", "us", "min", "h", "Hz", "kHz", "MHz",
    # 力学 / 质量 / 运动
    "N", "N*m", "N*mm", "m/s", "mm/s", "m/s^2", "mm/s^2",
    "kg", "g", "mg", "kg/m", "kg*m^2", "g*cm^2", "N/mm", "MPa", "GPa", "kPa", "bar",
    # 电学 / 热学
    "W", "kW", "mW", "V", "mV", "A", "mA", "J/(kg*K)", "W/(m*K)", "W/(m^2*K)", "W/(m^2*K^4)", "s^-1", "K/s", "°C/s",
    "Ohm", "Ω", "mF", "μF", "uF", "pF", "H", "mH",
    # 流量 / 转速 / 控制
    "r/min", "rpm", "mm^3/s", "steps/mm", "steps/deg", "steps/s",
    # 无量纲 / 比例
    "%", "-", "无", "dimensionless", "ratio",
}

# 常见非法/不规范量纲重定向建议
UNIT_SUGGESTIONS = {
    "c": "°C",
    "degc": "°C",
    "deg_c": "°C",
    "sec": "s",
    "hr": "h",
    "rpm": "r/min",
    "ohm": "Ω",
    "mm2": "mm^2",
    "mm3/s": "mm^3/s",
}

# 参数字段标准化排序
FIELD_ORDER_SCALAR = ["description", "value", "unit", "source", "symbol", "bounds", "note"]
FIELD_ORDER_STAT = ["description", "mean", "std", "unit", "source", "symbol", "ci95", "cv_pct", "note"]
FIELD_ORDER_TABLE = ["description", "type", "source", "columns", "rows", "note"]

# ==============================================================================
# 底层 YAML 读写辅助函数
# ==============================================================================
def read_yaml(file_path: Path) -> dict:
    """安全读取 UTF-8 编码的 YAML 文件。"""
    if not file_path.exists():
        raise FileNotFoundError(f"YAML 文件不存在: {file_path}")
    try:
        with open(file_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except (OSError, yaml.YAMLError) as err:
        raise RuntimeError(f"读取或解析 YAML 文件失败: {file_path}, 错误: {err}") from err
    return data if isinstance(data, dict) else {}


class IndentedYamlDumper(yaml.SafeDumper):
    """确保映射下的列表项具有标准的 2 空格相对缩进。"""

    def increase_indent(self, flow: bool = False, indentless: bool = False) -> None:
        super().increase_indent(flow=flow, indentless=False)


def write_yaml(file_path: Path, data: dict) -> None:
    """规范化写入 YAML 文件，带顶层文档分割符 ---。"""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(file_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("---\n")
            yaml.dump(
                data,
                f,
                Dumper=IndentedYamlDumper,
                allow_unicode=True,
                sort_keys=False,
                default_flow_style=False,
                indent=2,
            )
    except OSError as err:
        raise OSError(f"写入 YAML 文件失败: {file_path}, 错误: {err}") from err


def get_manifest() -> dict:
    """获取挂载清单字典。"""
    if not SSOT_MANIFEST.exists():
        raise FileNotFoundError(f"SSOT 挂载清单未找到: {SSOT_MANIFEST}")
    return read_yaml(SSOT_MANIFEST)


def save_manifest(manifest: dict) -> None:
    """持久化挂载清单。"""
    write_yaml(SSOT_MANIFEST, manifest)


def append_meta_changelog(entry_msg: str) -> None:
    """向 meta.yaml 追加 changelog 记录。"""
    manifest = get_manifest()
    meta_rel = manifest.get("meta_file", "ssot/meta.yaml")
    meta_path = DATA_DIR / meta_rel
    if not meta_path.exists():
        return
    meta_data = read_yaml(meta_path)
    meta = meta_data.setdefault("meta", {})
    changelog = meta.setdefault("changelog", [])
    today_str = datetime.date.today().isoformat()
    changelog.insert(0, f"{today_str}: {entry_msg}")
    meta["last_updated"] = today_str
    write_yaml(meta_path, meta_data)


# ==============================================================================
# 数据校验与格式化逻辑
# ==============================================================================
class ValidationError:
    def __init__(self, file_path: str, param_name: str, message: str, severity: str = "ERROR"):
        self.file_path = file_path
        self.param_name = param_name
        self.message = message
        self.severity = severity  # "ERROR" 或 "WARNING"

    def __str__(self) -> str:
        return f"[{self.severity}] {self.file_path} -> '{self.param_name}': {self.message}"


def validate_parameter(file_path: str, key: str, param: Any) -> list[ValidationError]:
    """单参数契约校验。"""
    errors: list[ValidationError] = []

    # 1. 类型校验
    if not isinstance(param, dict):
        errors.append(ValidationError(file_path, key, f"参数内容必须为字典键值对，实际为 {type(param).__name__}"))
        return errors

    # 2. 占位符拦截
    if "example_param" in key.lower() or "todo" in key.lower():
        errors.append(ValidationError(file_path, key, "发现模板残留占位符，未填写真实参数", "WARNING"))

    # 3. 区分表格型 / 统计型 / 标量型
    is_table = param.get("type") == "table"
    is_stat = "mean" in param or "std" in param

    if is_table:
        # 表格型必填校验
        for required in ["description", "columns", "rows"]:
            if required not in param or param[required] is None:
                errors.append(ValidationError(file_path, key, f"表格型参数缺少必填字段: '{required}'"))
        if "rows" in param and isinstance(param["rows"], list) and "columns" in param:
            cols_len = len(param["columns"])
            for idx, r in enumerate(param["rows"]):
                if len(r) != cols_len:
                    errors.append(ValidationError(file_path, key, f"表格第 {idx+1} 行列数 ({len(r)}) 与表头 ({cols_len}) 不匹配"))
        return errors

    if is_stat:
        # 统计型必填校验
        for required in ["mean", "std", "unit", "description", "source"]:
            if required not in param or param[required] is None:
                errors.append(ValidationError(file_path, key, f"统计型参数缺少必填字段: '{required}'"))
    else:
        # 标量型必填校验
        for required in ["value", "unit", "description", "source"]:
            if required not in param or param[required] is None:
                errors.append(ValidationError(file_path, key, f"标量型参数缺少必填字段: '{required}'"))

    # 4. 单位合规性校验
    unit = str(param.get("unit", "")).strip()
    if unit and unit not in UNIT_WHITELIST:
        suggestion = UNIT_SUGGESTIONS.get(unit.lower())
        if suggestion:
            errors.append(ValidationError(file_path, key, f"使用了不规范量纲 '{unit}'，建议修正为 '{suggestion}'", "WARNING"))
        else:
            errors.append(ValidationError(file_path, key, f"量纲 '{unit}' 不在规范白名单中，请确认是否为有效国际标准量纲", "WARNING"))

    # 5. 合理边界校验 (bounds)
    if "bounds" in param and "value" in param:
        bounds = param["bounds"]
        val = param["value"]
        if isinstance(bounds, (list, tuple)) and len(bounds) == 2:
            try:
                low, high = float(bounds[0]), float(bounds[1])
                val_num = float(val)
                if not (low <= val_num <= high):
                    errors.append(ValidationError(file_path, key, f"数值 {val_num} 超出设计合理界限 [{low}, {high}]", "WARNING"))
            except (ValueError, TypeError):
                errors.append(ValidationError(file_path, key, f"bounds 或 value 格式非法无法比对数值大小: bounds={bounds}, val={val}"))

    return errors


def validate_tree() -> tuple[list[ValidationError], int]:
    """对全树 active 模块进行全量校验。"""
    manifest = get_manifest()
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    all_errors: list[ValidationError] = []
    total_params = 0

    modules = manifest.get("modules", [])
    active_modules = [m for m in modules if m.get("status") == "active"]

    seen_sections = set()

    for mod in active_modules:
        section = mod["section"]
        rel_file = mod["file"]
        file_path = tree_root / rel_file

        if section in seen_sections:
            all_errors.append(ValidationError(str(rel_file), section, f"存在重复的 section 命名空间: '{section}'"))
        seen_sections.add(section)

        if not file_path.exists():
            all_errors.append(ValidationError(str(rel_file), section, f"挂载的文件实际不存在: {file_path}"))
            continue

        data = read_yaml(file_path)
        if section not in data:
            all_errors.append(ValidationError(str(rel_file), section, f"文件顶层未定义与 section 同名的键 '{section}'"))
            continue

        sec_dict = data[section]
        if not isinstance(sec_dict, dict):
            all_errors.append(ValidationError(str(rel_file), section, f"顶层键 '{section}' 内容应为参数字典"))
            continue

        for param_key, param_val in sec_dict.items():
            total_params += 1
            errs = validate_parameter(str(rel_file), param_key, param_val)
            all_errors.extend(errs)

    return all_errors, total_params


def format_parameter_dict(param: dict) -> dict:
    """对单参数字典内部字段进行标准重排。"""
    if not isinstance(param, dict):
        return param

    is_table = param.get("type") == "table"
    is_stat = "mean" in param or "std" in param

    if is_table:
        order = FIELD_ORDER_TABLE
    elif is_stat:
        order = FIELD_ORDER_STAT
    else:
        order = FIELD_ORDER_SCALAR

    ordered = {}
    for k in order:
        if k in param:
            ordered[k] = param[k]
    # 保留用户其他补充键
    for k, v in param.items():
        if k not in ordered:
            ordered[k] = v
    return ordered


def format_all_yaml_files() -> int:
    """对所有 active YAML 文件进行规范化排版。"""
    manifest = get_manifest()
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    modules = manifest.get("modules", [])
    active_modules = [m for m in modules if m.get("status") == "active"]
    count = 0

    for mod in active_modules:
        file_path = tree_root / mod["file"]
        if not file_path.exists():
            continue
        data = read_yaml(file_path)
        section = mod["section"]
        if section in data and isinstance(data[section], dict):
            formatted_sec = {}
            for param_key, param_val in data[section].items():
                formatted_sec[param_key] = format_parameter_dict(param_val)
            data[section] = formatted_sec

        write_yaml(file_path, data)
        count += 1
    return count


# ==============================================================================
# LaTeX 宏导出逻辑
# ==============================================================================
# 数字转英文单字词典 (保证 LaTeX 宏名纯字母合法性)
DIGIT_WORDS = {
    "0": "Zero",
    "1": "One",
    "2": "Two",
    "3": "Three",
    "4": "Four",
    "5": "Five",
    "6": "Six",
    "7": "Seven",
    "8": "Eight",
    "9": "Nine",
}


def to_camel_case(s: str) -> str:
    """snake_case 转纯字母 CamelCase (TeX 宏名严禁包含数字)。"""
    converted = []
    for ch in s:
        if ch in DIGIT_WORDS:
            converted.append(f"_{DIGIT_WORDS[ch]}_")
        else:
            converted.append(ch)
    s_word = "".join(converted)
    parts = re.split(r"[_\-]+", s_word)
    return "".join(p.capitalize() for p in parts if p)


def format_latex_number(val: Any) -> str:
    """将 Python 数值格式化为标准 LaTeX 表达 (科学计数法包装在 \\ensuremath 中)。"""
    if isinstance(val, (int,)):
        return str(val)
    if isinstance(val, float):
        # 科学计数法格式化
        s = f"{val:.6g}"
        if "e" in s.lower():
            base, exp = re.split(r"[eE]", s)
            try:
                exp_int = int(exp)
            except ValueError:
                exp_int = 0
            return f"\\ensuremath{{{base} \\times 10^{{{exp_int}}}}}"
        return s
    return str(val)


def generate_latex_macros() -> str:
    """扫描全树并生成 LaTeX 宏定义内容。"""
    manifest = get_manifest()
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "% ==============================================================================",
        "% SSOT 宏定义文件 · 由 scripts/ssot_manager.py 自动生成",
        f"% 导出时间: {now_str}",
        "% 严禁手动直接修改本文件！请在 data/ssot/ 中修改并重新运行 export-latex",
        "% ==============================================================================\n",
    ]

    modules = manifest.get("modules", [])
    active_modules = [m for m in modules if m.get("status") == "active"]

    macro_count = 0

    for mod in active_modules:
        file_path = tree_root / mod["file"]
        if not file_path.exists():
            continue
        data = read_yaml(file_path)
        section = mod["section"]
        sec_dict = data.get(section, {})
        if not isinstance(sec_dict, dict):
            continue

        sec_camel = to_camel_case(section)
        lines.append(f"% --- [{mod['domain']}.{section}] {mod.get('description', '')} ---")

        for p_name, p_val in sec_dict.items():
            if not isinstance(p_val, dict):
                continue
            if p_val.get("type") == "table":
                continue  # 表格暂不导为单值标量宏

            param_camel = to_camel_case(p_name)
            desc = p_val.get("description", "")
            unit = p_val.get("unit", "")

            # 1. 标量型
            if "value" in p_val:
                val_str = format_latex_number(p_val["value"])
                macro_name = f"\\SSOT{sec_camel}{param_camel}"
                comment = f"{desc} [{unit}]" if unit else desc
                lines.append(f"\\newcommand{{{macro_name}}}{{{val_str}}} % {comment}")
                macro_count += 1

            # 2. 统计型
            elif "mean" in p_val:
                mean_str = format_latex_number(p_val["mean"])
                macro_mean = f"\\SSOT{sec_camel}{param_camel}Mean"
                comment_mean = f"{desc}均值 [{unit}]" if unit else f"{desc}均值"
                lines.append(f"\\newcommand{{{macro_mean}}}{{{mean_str}}} % {comment_mean}")
                macro_count += 1

                if "std" in p_val:
                    std_str = format_latex_number(p_val["std"])
                    macro_std = f"\\SSOT{sec_camel}{param_camel}Std"
                    lines.append(f"\\newcommand{{{macro_std}}}{{{std_str}}} % {desc}标准差")
                    macro_count += 1

        lines.append("")  # 空行

    lines.append(f"% 共导出 {macro_count} 个全局 SSOT 宏定义")
    return "\n".join(lines)


# ==============================================================================
# Python 外部加载接口 (API)
# ==============================================================================
def load_ssot(strict: bool = True) -> dict[str, Any]:
    """
    加载并返回全局 SSOT 组合字典。

    返回字典顶层键即各 section 名字：
        d['identified_parameters']['theta_1']['mean']
    同时支持通过 _by_domain 访问：
        d['_by_domain']['thermal_nozzle']['identified_parameters']...
    """
    if strict:
        errors, _ = validate_tree()
        critical_errors = [e for e in errors if e.severity == "ERROR"]
        if critical_errors:
            err_msg = "\n".join(str(e) for e in critical_errors)
            raise ValueError(f"SSOT 数据严重错误，拒绝加载:\n{err_msg}")

    manifest = get_manifest()
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    merged: dict[str, Any] = {}
    by_domain: dict[str, Any] = {}

    for mod in manifest.get("modules", []):
        if mod.get("status") != "active":
            continue
        domain = mod["domain"]
        section = mod["section"]
        file_path = tree_root / mod["file"]
        if not file_path.exists():
            continue

        data = read_yaml(file_path)
        sec_content = data.get(section, {})
        merged[section] = sec_content
        by_domain.setdefault(domain, {})[section] = sec_content

    merged["_by_domain"] = by_domain
    merged["_version"] = manifest.get("version", "1.0.0")
    return merged


# ==============================================================================
# CLI 命令实现
# ==============================================================================
def cmd_list(args: argparse.Namespace) -> None:
    """打印挂载状态清单。"""
    manifest = get_manifest()
    modules = manifest.get("modules", [])
    print("\n=======================================================")
    print(f"  SSOT 模块挂载清单 (版本 {manifest.get('version', '1.0')})")
    print("=======================================================")
    if not modules:
        print("  (当前未挂载任何模块)")
        return

    domains: dict[str, list[dict]] = {}
    for m in modules:
        domains.setdefault(m["domain"], []).append(m)

    for dom, m_list in sorted(domains.items()):
        print(f"\n[领域] {dom}")
        for m in m_list:
            status = m.get("status", "unknown")
            if status == "active":
                st_icon = "[active]  "
            elif status == "disabled":
                st_icon = "[disabled]"
            else:
                st_icon = "[archived]"
            sec = m["section"]
            desc = m.get("description", "")
            fpath = m.get("file", "")
            print(f"   {st_icon} {sec:<24} {desc}  ({fpath})")
    print("\n")


def cmd_register(args: argparse.Namespace) -> None:
    """注册新模块。"""
    domain = args.domain.strip()
    section = args.section.strip()
    desc = args.desc or f"{domain} {section} 模块"
    mod_type = args.type or "scalar"

    manifest = get_manifest()
    modules = manifest.setdefault("modules", [])

    # 检查是否已存在
    for m in modules:
        if m["domain"] == domain and m["section"] == section:
            print(f"❌ 模块 {domain}.{section} 已存在！当前状态: {m.get('status')}")
            return

    rel_file = f"{domain}/{section}.yaml"
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    target_file = tree_root / rel_file

    if not target_file.exists():
        # 生成标准模板骨架
        if mod_type == "statistical":
            content = {
                section: {
                    "example_param": {
                        "description": "示例统计参数说明",
                        "mean": 0.0,
                        "std": 0.0,
                        "unit": "-",
                        "source": "实验标定",
                    }
                }
            }
        elif mod_type == "table":
            content = {
                section: {
                    "example_table": {
                        "type": "table",
                        "description": "示例数据对比表",
                        "source": "测量数据",
                        "columns": ["item", "measurement", "unit"],
                        "rows": [["测试项1", 100.0, "mm"]],
                    }
                }
            }
        else:
            content = {
                section: {
                    "example_param": {
                        "description": "示例标量参数说明",
                        "value": 0.0,
                        "unit": "-",
                        "source": "设计选型/规格书",
                        "bounds": [0.0, 100.0],
                    }
                }
            }
        write_yaml(target_file, content)
        print(f"[新建] 已创建新模块骨架文件: {target_file.relative_to(PROJECT_ROOT)}")

    # 登记到 manifest
    new_module = {
        "domain": domain,
        "section": section,
        "file": rel_file,
        "status": "active",
        "description": desc,
    }
    modules.append(new_module)
    save_manifest(manifest)
    append_meta_changelog(f"新增注册模块 {domain}.{section} ({desc})")
    print(f"[成功] 成功注册并激活模块: {domain}.{section}")


def cmd_disable(args: argparse.Namespace) -> None:
    """临时停用模块。"""
    target = args.target.strip()
    parts = target.split(".")
    if len(parts) != 2:
        print("❌ 请使用 <domain>.<section> 格式，例如: motion_control.motor_sizing")
        return
    dom, sec = parts

    manifest = get_manifest()
    found = False
    for m in manifest.get("modules", []):
        if m["domain"] == dom and m["section"] == sec:
            m["status"] = "disabled"
            found = True
            break

    if not found:
        print(f"❌ 未找到模块: {target}")
        return

    save_manifest(manifest)
    append_meta_changelog(f"临时停用模块 {target}")
    print(f"[停用] 已停用模块: {target} (已从全局加载与导出中排除，文件原地保留)")


def cmd_enable(args: argparse.Namespace) -> None:
    """重新启用模块。"""
    target = args.target.strip()
    parts = target.split(".")
    if len(parts) != 2:
        print("❌ 请使用 <domain>.<section> 格式，例如: motion_control.motor_sizing")
        return
    dom, sec = parts

    manifest = get_manifest()
    found = False
    for m in manifest.get("modules", []):
        if m["domain"] == dom and m["section"] == sec:
            m["status"] = "active"
            found = True
            break

    if not found:
        print(f"❌ 未找到模块: {target}")
        return

    save_manifest(manifest)
    append_meta_changelog(f"重新启用模块 {target}")
    print(f"[激活] 已重新激活模块: {target}")


def cmd_unregister(args: argparse.Namespace) -> None:
    """注销并安全归档模块。"""
    target = args.target.strip()
    reason = args.reason or "章节重构/不再使用"
    parts = target.split(".")
    if len(parts) != 2:
        print("❌ 请使用 <domain>.<section> 格式，例如: motion_control.motor_sizing")
        return
    dom, sec = parts

    # 1. 扫描 LaTeX 断链情况
    sec_camel = to_camel_case(sec)
    macro_pattern = re.compile(rf"\\SSOT{sec_camel}[A-Za-z0-9]+")
    hits = []
    if CHAPTERS_DIR.exists():
        for tex_path in CHAPTERS_DIR.glob("*.tex"):
            try:
                content = tex_path.read_text(encoding="utf-8", errors="ignore")
                matches = macro_pattern.findall(content)
                if matches:
                    hits.append((tex_path.name, set(matches)))
            except OSError:
                continue

    if hits:
        print(f"⚠️ 警告: 正在被注销的模块 '{target}' 在 LaTeX 章节中有宏引用！")
        for fn, m_list in hits:
            print(f"   - {fn}: {', '.join(m_list)}")
        print("   注销后编译可能会因找不到宏而报错，请同步修改正文或提供替代参数！")

    # 2. 移动文件至 _archive
    manifest = get_manifest()
    tree_root = DATA_DIR / manifest.get("tree_root", "ssot/")
    archive_dir = tree_root / "_archive"
    archive_dir.mkdir(parents=True, exist_ok=True)

    found_mod = None
    for m in manifest.get("modules", []):
        if m["domain"] == dom and m["section"] == sec:
            found_mod = m
            break

    if not found_mod:
        print(f"❌ 未找到模块: {target}")
        return

    src_file = tree_root / found_mod["file"]
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dest_file = archive_dir / f"{dom}_{sec}_{timestamp}.yaml"

    if src_file.exists():
        try:
            shutil.move(str(src_file), str(dest_file))
            print(f"[归档] 源文件已安全移动至归档区: {dest_file.relative_to(PROJECT_ROOT)}")
        except OSError as err:
            print(f"[错误] 移动归档文件失败: {err}")
            return

    found_mod["status"] = "archived"
    found_mod["archive_file"] = str(dest_file.relative_to(tree_root))
    save_manifest(manifest)
    append_meta_changelog(f"注销归档模块 {target} (原因: {reason})")
    print(f"[完成] 模块 {target} 已注销并归档！")


def cmd_validate(args: argparse.Namespace) -> None:
    """全面校验所有 active 模块。"""
    print("🔍 正在全量校验 SSOT 数据契约...")
    errors, total_params = validate_tree()
    warnings = [e for e in errors if e.severity == "WARNING"]
    crit_errs = [e for e in errors if e.severity == "ERROR"]

    print(f"📊 扫描完成: 共检查 {total_params} 个参数项。")

    if warnings:
        print(f"\n[警告] 发现 {len(warnings)} 个轻微问题 (Warnings):")
        for w in warnings:
            print(f"   {w}")

    if crit_errs:
        print(f"\n[错误] 发现 {len(crit_errs)} 个阻断性错误 (Errors):")
        for err in crit_errs:
            print(f"   {err}")
        sys.exit(1)
    else:
        print("\n[通过] 完美！未发现任何阻断性错误，SSOT 数据全部合规！")


def cmd_format(args: argparse.Namespace) -> None:
    """自动排版格式化所有 active YAML 文件。"""
    print("🧹 正在规范化排版所有 active YAML 文件...")
    count = format_all_yaml_files()
    print(f"✅ 排版完成，共美化 {count} 个模块文件 (2空格缩进、标准化键顺序、去尾空)。")


def cmd_export_latex(args: argparse.Namespace) -> None:
    """导出宏，或只读检查现有宏是否与通过校验的参数一致。"""
    out_path = Path(args.out) if args.out else LATEX_DEFS_DEFAULT
    if getattr(args, "check", False):
        cmd_validate(args)
        if not out_path.is_file():
            print(f"[错误] 参数宏文件不存在: {out_path}；请先执行 export-latex")
            sys.exit(1)
        expected = generate_latex_macros()
        actual = out_path.read_text(encoding="utf-8-sig")

        def comparable(content: str) -> list[str]:
            # 导出时间不是参数内容；兼容换行格式及文件末尾换行。
            return [line.rstrip() for line in content.strip().splitlines()
                    if not line.startswith("% 导出时间:")]

        if comparable(actual) != comparable(expected):
            print("[错误] 参数宏与当前 SSOT 不一致；请核对变更后执行 export-latex，再重新验证。")
            sys.exit(1)
        print("[通过] 参数宏与 SSOT 一致（只读检查，未修改文件）。")
        return
    print(f"🚀 正在导出 LaTeX 宏定义文件至: {out_path.relative_to(PROJECT_ROOT)}...")
    latex_content = generate_latex_macros()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(latex_content)
    except OSError as err:
        print(f"[错误] 写入 LaTeX 宏定义文件失败: {err}")
        return
    print("[成功] 导出成功！请在 LaTeX 主文档中通过 \\input{ssot_defs.tex} 引入即可。")


def cmd_get(args: argparse.Namespace) -> None:
    """查询指定键值。"""
    keypath = args.keypath.strip()
    ssot = load_ssot(strict=False)
    parts = keypath.split(".")

    curr = ssot
    for p in parts:
        if isinstance(curr, dict) and p in curr:
            curr = curr[p]
        else:
            print(f"❌ 未找到键路径: '{keypath}' (在 '{p}' 断开)")
            return

    print(f"\n[SSOT Query] {keypath}:")
    if isinstance(curr, dict):
        print(yaml.dump(curr, allow_unicode=True, sort_keys=False, default_flow_style=False))
    else:
        print(f"  {curr}")


def cmd_search(args: argparse.Namespace) -> None:
    """模糊搜索关键词。"""
    keyword = args.keyword.strip().lower()
    ssot = load_ssot(strict=False)
    hits = []

    def walk_search(d: dict, prefix: str):
        for k, v in d.items():
            if k.startswith("_"):
                continue
            path_str = f"{prefix}.{k}" if prefix else k
            if isinstance(v, dict):
                # 检查自身是不是叶子参数
                if "value" in v or "mean" in v:
                    desc = str(v.get("description", ""))
                    src = str(v.get("source", ""))
                    if keyword in k.lower() or keyword in desc.lower() or keyword in src.lower():
                        hits.append((path_str, v))
                else:
                    walk_search(v, path_str)

    walk_search(ssot, "")
    print(f"\n[搜索] 搜索关键词: '{args.keyword}'，共命中 {len(hits)} 条参数:")
    for path_str, p_val in hits:
        val_disp = p_val.get("value") if "value" in p_val else f"{p_val.get('mean')} ± {p_val.get('std')}"
        unit_disp = p_val.get("unit", "")
        desc_disp = p_val.get("description", "")
        print(f"  • {path_str}: {val_disp} {unit_disp}  # {desc_disp}")
    print()


def cmd_import_parameters(args: argparse.Namespace) -> None:
    """从审计后的 JSON 导入已注册模块，先校验再写入；不接触原始实验数据。"""
    manifest = get_manifest()
    matches = [m for m in manifest.get("modules", [])
               if f"{m['domain']}.{m['section']}" == args.target]
    if len(matches) != 1:
        raise ValueError(f"模块不存在或不唯一: {args.target}")
    mod = matches[0]
    tree_root = (DATA_DIR / manifest.get("tree_root", "ssot/")).resolve()
    target = (tree_root / mod["file"]).resolve()
    if not target.is_relative_to(tree_root):
        raise ValueError("目标路径不在 SSOT 数据树内")
    incoming = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
    if not isinstance(incoming, dict) or not incoming:
        raise ValueError("输入必须为非空参数映射")
    failures = [e for key, value in incoming.items()
                for e in validate_parameter(mod["file"], key, value)]
    if failures:
        raise ValueError("\n".join(map(str, failures)))
    data = read_yaml(target)
    current = {} if args.replace else data.get(mod["section"], {})
    data[mod["section"]] = {**current, **incoming}
    if args.dry_run:
        print(f"校验通过，未写入: {args.target} ({len(incoming)} 项)")
        return
    write_yaml(target, data)
    append_meta_changelog(f"导入 {args.target}: {len(incoming)} 项；来源 {Path(args.input).name}")
    print(f"已导入: {args.target} ({len(incoming)} 项)")


# ==============================================================================
# CLI 入口
# ==============================================================================
def main() -> None:
    parser = argparse.ArgumentParser(
        prog="ssot_manager.py",
        description="《高温 FFF 3D 打印机控制系统》树形 SSOT 管理工具",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. list
    subparsers.add_parser("list", help="列出所有模块挂载状态")

    # 2. register
    p_reg = subparsers.add_parser("register", help="注册新模块并创建模板骨架")
    p_reg.add_argument("domain", help="所属物理/工程领域 (如 motion_control)")
    p_reg.add_argument("section", help="小节名 (如 belt_specs)")
    p_reg.add_argument("--desc", help="模块中文简要描述")
    p_reg.add_argument("--type", choices=["scalar", "statistical", "table"], default="scalar", help="参数类型 (默认 scalar)")

    # 3. disable
    p_dis = subparsers.add_parser("disable", help="临时停用模块 (软拔出)")
    p_dis.add_argument("target", help="目标模块，格式 <domain>.<section>")

    # 4. enable
    p_en = subparsers.add_parser("enable", help="重新启用模块 (插入)")
    p_en.add_argument("target", help="目标模块，格式 <domain>.<section>")

    # 5. unregister
    p_unreg = subparsers.add_parser("unregister", help="注销并归档模块至 _archive/")
    p_unreg.add_argument("target", help="目标模块，格式 <domain>.<section>")
    p_unreg.add_argument("--reason", help="注销原因")

    # 6. validate
    subparsers.add_parser("validate", help="全量校验所有 active 模块契约与量纲")

    # 7. format
    subparsers.add_parser("format", help="自动排版美化所有 active YAML 文件")

    # 8. export-latex
    p_latex = subparsers.add_parser("export-latex", help="导出 LaTeX 宏定义文件")
    p_latex.add_argument("--out", help="输出路径 (默认 latex/ssot_defs.tex)")
    p_latex.add_argument("--check", action="store_true", help="校验 SSOT 并只读检查宏是否同步，不写文件")

    # 9. get
    p_get = subparsers.add_parser("get", help="精确查询参数")
    p_get.add_argument("keypath", help="参数键路径，如 thermal_limits.nozzle_max_temp")

    # 10. search
    p_search = subparsers.add_parser("search", help="模糊搜索参数")
    p_search.add_argument("keyword", help="搜索关键词")

    p_import = subparsers.add_parser("import-parameters", help="校验并导入模块参数 JSON")
    p_import.add_argument("target", help="已注册的 domain.section")
    p_import.add_argument("input", help="参数映射 JSON 文件")
    p_import.add_argument("--replace", action="store_true", help="替换模块内参数映射")
    p_import.add_argument("--dry-run", action="store_true", help="只校验不写入")

    args = parser.parse_args()

    cmd_map = {
        "list": cmd_list,
        "register": cmd_register,
        "disable": cmd_disable,
        "enable": cmd_enable,
        "unregister": cmd_unregister,
        "validate": cmd_validate,
        "format": cmd_format,
        "export-latex": cmd_export_latex,
        "get": cmd_get,
        "search": cmd_search,
        "import-parameters": cmd_import_parameters,
    }

    cmd_map[args.command](args)


if __name__ == "__main__":
    main()

"""导出层：把统计结果写成 CSV / JSON。

只接收纯数据（dict / 列表），不依赖 pandas，和 chart.py 一个思路。
"""

import csv
import json
from pathlib import Path


def _write_csv(rows: list[list[str]], out_path: Path) -> None:
    """把二维表写入 CSV。"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # encoding 用 utf-8-sig：前面带 BOM，Excel 打开中文才不会乱码
    # newline=""：csv 模块在 Windows 上的要求，否则每行之间会多一个空行
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)


def export_totals_csv(totals: dict[str, float], out_path: Path, name_header: str) -> None:
    """把 {名称: 销售额} 按金额降序写成两列 CSV。"""
    rows = [[name_header, "销售额"]]
    rows += [
        [name, f"{amount:.0f}"]
        for name, amount in sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    ]
    _write_csv(rows, out_path)


def export_points_csv(points: list[tuple[str, float]], out_path: Path, x_header: str) -> None:
    """把 [(x, y)] 写成两列 CSV。"""
    rows = [[x_header, "数值"]]
    rows += [[label, f"{value:.0f}"] for label, value in points]
    _write_csv(rows, out_path)


def export_json(data: dict, out_path: Path) -> None:
    """把整个摘要 dict 写成 JSON。ensure_ascii=False 才能正常显示中文。"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

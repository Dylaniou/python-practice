"""导出层测试：把 BOM / newline="" 这两个坑用断言固化下来，防止以后改坏。

读文件一律用 read_bytes() / 指定编码读——测试要看的就是「字节长什么样」，
不能让 Python 替我们把编码问题悄悄抹平。
"""

import json

from exporter import export_json, export_points_csv, export_totals_csv


def test_totals_csv_has_bom_and_clean_crlf(tmp_path):
    out = tmp_path / "totals.csv"
    export_totals_csv({"北京": 160.0, "上海": 250.0}, out, name_header="城市")

    raw = out.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")  # BOM：Excel 双击打开才认 UTF-8
    assert b"\r\r\n" not in raw  # newline="" 挡住了二次换行转换
    assert b"\r\n" in raw


def test_totals_csv_sorted_desc_and_formatted(tmp_path):
    out = tmp_path / "totals.csv"
    export_totals_csv({"北京": 160.0, "上海": 250.0}, out, name_header="城市")

    lines = out.read_text(encoding="utf-8-sig").splitlines()
    assert lines == ["城市,销售额", "上海,250", "北京,160"]


def test_points_csv_header_and_value(tmp_path):
    out = tmp_path / "points.csv"
    export_points_csv([("2026-01-01", 200.0)], out, x_header="日期")

    lines = out.read_text(encoding="utf-8-sig").splitlines()
    assert lines == ["日期,数值", "2026-01-01,200"]


def test_json_keeps_chinese_and_writes_no_bom(tmp_path):
    out = tmp_path / "summary.json"
    export_json({"最佳城市": "上海"}, out)

    raw = out.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")  # JSON 给程序读，BOM 会让解析器报错
    text = raw.decode("utf-8")
    assert "上海" in text  # ensure_ascii=False：中文不变成 \uXXXX
    assert json.loads(text) == {"最佳城市": "上海"}


def test_export_creates_missing_parent_dirs(tmp_path):
    out = tmp_path / "a" / "b" / "summary.json"
    export_json({"x": 1}, out)
    assert out.exists()

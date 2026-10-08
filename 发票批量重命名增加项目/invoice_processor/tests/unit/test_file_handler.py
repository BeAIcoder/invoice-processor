#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FileHandler 回归测试。

覆盖：
- ZIP 内部路径必须使用 / 分隔符（POSIX），不能用 Windows 反斜杠
- 文件重命名基本流程
- 项目分类逻辑
"""

import os
import tempfile
import zipfile

from src.config_manager import ConfigManager
from src.file_handler import FileHandler
from src.models import InvoiceInfo
from pathlib import Path


def _make_invoice_info(**kwargs):
    """构造一个默认完整的 InvoiceInfo，参数覆盖。"""
    defaults = dict(
        invoice_number="12345678",
        buyer_name="测试公司",
        amount="1000.00",
        invoice_type="普票",
        invoice_date="2024年03月20日",
        project_name="测试项目",
        extraction_success=True,
    )
    defaults.update(kwargs)
    return InvoiceInfo(**defaults)


def test_zip_uses_posix_separator():
    """ZIP 内部文件路径必须使用 / 而非 \\。"""
    config = ConfigManager()

    with tempfile.TemporaryDirectory() as tmpdir:
        # 准备一个 PDF 文件
        pdf_name = "测试发票.pdf"
        pdf_path = os.path.join(tmpdir, pdf_name)
        with Path(pdf_path).open("wb") as f:
            f.write(b"%PDF-1.4 fake content")

        info = _make_invoice_info()
        handler = FileHandler(tmpdir, config)

        moved_files = {
            "测试项目": [{"file_path": pdf_path, "invoice_info": info}]
        }

        zip_files = handler.create_zip_packages(moved_files)

        assert len(zip_files) == 1
        assert os.path.exists(zip_files[0])

        # 检查 ZIP 内部路径分隔符
        with zipfile.ZipFile(zip_files[0], "r") as zf:
            names = zf.namelist()
            assert len(names) > 0
            for name in names:
                assert "\\" not in name, \
                    f"ZIP 内部路径不能包含反斜杠，实际: {name}"
                assert "/" in name or "/" == name, \
                    f"ZIP 内部路径应使用 / 分隔符，实际: {name}"


def test_rename_invoice_file_basic():
    """重命名后的文件名应包含购方名称、金额、发票类型。"""
    config = ConfigManager()

    with tempfile.TemporaryDirectory() as tmpdir:
        original_name = "original.pdf"
        original_path = os.path.join(tmpdir, original_name)
        with Path(original_path).open("wb") as f:
            f.write(b"%PDF-1.4 fake content")

        info = _make_invoice_info()
        handler = FileHandler(tmpdir, config)

        renamed = handler.rename_invoice_file(original_path, info)
        basename = os.path.basename(renamed)

        assert "测试公司" in basename
        assert "1000.00" in basename
        assert "普票" in basename
        assert renamed.endswith(".pdf")


def test_classify_invoices_groups_by_project():
    """分类逻辑应按 project_name 分组。"""
    config = ConfigManager()

    with tempfile.TemporaryDirectory() as tmpdir:
        pdf1 = os.path.join(tmpdir, "a.pdf")
        pdf2 = os.path.join(tmpdir, "b.pdf")
        for p in (pdf1, pdf2):
            with Path(p).open("wb") as f:
                f.write(b"%PDF-1.4")

        info1 = _make_invoice_info(project_name="项目A")
        info2 = _make_invoice_info(project_name="项目B")

        handler = FileHandler(tmpdir, config)
        classified = handler.classify_invoices([pdf1, pdf2], [info1, info2])

        assert "项目A" in classified
        assert "项目B" in classified
        assert len(classified["项目A"]) == 1
        assert len(classified["项目B"]) == 1

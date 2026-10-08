#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第四轮新增功能回归测试。

覆盖：
- ProcessingResult 扩展字段（incomplete_count/duplicate_count/red_matched_count/red_unmatched_count）
- get_all_pdfs 排除输出目录
- Excel 金额列数字格式（#,##0.00）
- 文件操作模式可配置（copy vs move）
"""

import os
import tempfile

from openpyxl import load_workbook

from src.config_manager import ConfigManager
from src.excel_generator import ExcelGenerator
from src.file_handler import FileHandler
from src.models import InvoiceInfo, ProcessingResult
from src.pdf_processor import PDFInvoiceProcessor
from src.utils import AMOUNT_NUMBER_FORMAT
from pathlib import Path


def _make_info(**kwargs):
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


# ---------- ProcessingResult 扩展字段 ----------

def test_processing_result_new_fields_default_zero():
    """ProcessingResult 新增字段默认值应为 0。"""
    r = ProcessingResult()
    assert r.incomplete_count == 0
    assert r.duplicate_count == 0
    assert r.red_matched_count == 0
    assert r.red_unmatched_count == 0


# ---------- get_all_pdfs 排除输出目录 ----------

def test_get_all_pdfs_excludes_output_dir():
    """扫描时应排除输出目录，避免重复处理已生成的文件。"""
    config = ConfigManager()
    processor = PDFInvoiceProcessor(config)

    with tempfile.TemporaryDirectory() as tmpdir:
        input_dir = os.path.join(tmpdir, "input")
        output_dir = os.path.join(tmpdir, "output")
        os.makedirs(input_dir)
        os.makedirs(output_dir)

        # 输入目录放 1 个 PDF
        src_pdf = os.path.join(input_dir, "real.pdf")
        with Path(src_pdf).open("wb") as f:
            f.write(b"%PDF-1.4")

        # 输出目录也放 1 个 PDF（模拟已处理的文件）
        out_pdf = os.path.join(output_dir, "processed.pdf")
        with Path(out_pdf).open("wb") as f:
            f.write(b"%PDF-1.4")

        # 不排除时应该扫到 2 个
        all_pdfs = processor.get_all_pdfs(tmpdir)
        assert len(all_pdfs) == 2

        # 排除输出目录时应该只扫到 1 个
        filtered = processor.get_all_pdfs(tmpdir, exclude_dir=output_dir)
        assert len(filtered) == 1
        assert "real.pdf" in filtered[0]


def test_get_all_pdfs_no_exclude_dir():
    """不传 exclude_dir 时应扫描全部（向后兼容）。"""
    config = ConfigManager()
    processor = PDFInvoiceProcessor(config)

    with tempfile.TemporaryDirectory() as tmpdir:
        pdf = os.path.join(tmpdir, "test.pdf")
        with Path(pdf).open("wb") as f:
            f.write(b"%PDF-1.4")

        result = processor.get_all_pdfs(tmpdir)
        assert len(result) == 1


# ---------- Excel 金额列数字格式 ----------

def test_excel_amount_number_format():
    """Excel 金额列应设置 #,##0.00 数字格式。"""
    config = ConfigManager()

    with tempfile.TemporaryDirectory() as tmpdir:
        info = _make_info(amount="1234.56")
        moved_files = {"测试项目": [{"file_path": "fake.pdf", "invoice_info": info}]}

        gen = ExcelGenerator(tmpdir, config)
        filepath = gen.generate_summary_list(moved_files)

        assert filepath and os.path.exists(filepath)
        wb = load_workbook(filepath)
        ws = wb.active

        # 找到金额列（第4列），检查数字格式
        # 第2行是第一条数据行
        amount_cell = ws.cell(row=2, column=4)
        assert amount_cell.number_format == AMOUNT_NUMBER_FORMAT, \
            f"金额列格式应为 {AMOUNT_NUMBER_FORMAT}，实际: {amount_cell.number_format}"


def test_excel_ledger_amount_format():
    """台账 Excel 的金额列和税额列也应设置数字格式。"""
    config = ConfigManager()

    with tempfile.TemporaryDirectory() as tmpdir:
        info = _make_info(amount="1234.56", tax_amount="74.08", tax_rate="0.06")
        moved_files = {"测试项目": [{"file_path": "fake.pdf", "invoice_info": info}]}

        gen = ExcelGenerator(tmpdir, config)
        ledger_paths = gen.generate_project_ledger(moved_files)

        assert ledger_paths
        for path in ledger_paths.values():
            assert os.path.exists(path)

        wb = load_workbook(list(ledger_paths.values())[0])
        ws = wb.active

        # 第2行是第一条数据行，column 3=金额, column 4=税额
        amount_cell = ws.cell(row=2, column=3)
        tax_cell = ws.cell(row=2, column=4)
        assert amount_cell.number_format == AMOUNT_NUMBER_FORMAT
        assert tax_cell.number_format == AMOUNT_NUMBER_FORMAT


# ---------- 文件操作模式可配置 ----------

def test_file_operation_mode_copy_default():
    """默认模式应为 copy（保留原件）。"""
    config = ConfigManager()
    assert config.get('file_operation.mode', 'copy') == 'copy'


def test_file_operation_mode_move():
    """move 模式应直接移走原件，不保留副本。"""
    config = ConfigManager()

    with tempfile.TemporaryDirectory() as tmpdir:
        original = os.path.join(tmpdir, "original.pdf")
        with Path(original).open("wb") as f:
            f.write(b"%PDF-1.4 fake")

        info = _make_info()
        handler = FileHandler(tmpdir, config)

        # 默认 copy 模式：原件应保留
        renamed = handler.rename_invoice_file(original, info)
        assert os.path.exists(original), "copy 模式下原件应保留"
        assert os.path.exists(renamed), "副本应存在"
        assert len(handler._temp_files) == 1, "copy 模式应登记临时文件"


def test_file_operation_mode_move_removes_original():
    """move 模式应移走原件且不登记临时文件。"""
    import yaml

    # 构造一个 move 模式的 config
    config = ConfigManager()
    config._config['file_operation'] = {'mode': 'move'}

    with tempfile.TemporaryDirectory() as tmpdir:
        original = os.path.join(tmpdir, "original.pdf")
        with Path(original).open("wb") as f:
            f.write(b"%PDF-1.4 fake content")

        info = _make_info()
        handler = FileHandler(tmpdir, config)

        renamed = handler.rename_invoice_file(original, info)

        # move 模式下原件应不存在（被移走）
        assert not os.path.exists(original), "move 模式下原件应被移走"
        assert os.path.exists(renamed), "目标文件应存在"
        # move 模式不登记临时文件
        assert len(handler._temp_files) == 0, "move 模式不应登记临时文件"


def test_file_operation_mode_in_config_yaml():
    """config.yaml 中应包含 file_operation.mode 配置项。"""
    import yaml
    import os

    config_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "config.yaml"
    )
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            yaml_config = yaml.safe_load(f)
        assert 'file_operation' in yaml_config, "config.yaml 应包含 file_operation 配置段"
        assert 'mode' in yaml_config['file_operation'], "file_operation 应包含 mode 字段"
        assert yaml_config['file_operation']['mode'] in ('copy', 'move')

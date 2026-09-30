#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
from typing import Dict, List, Optional

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

from .config_manager import ConfigManager
from .models import InvoiceInfo
from .utils import AMOUNT_NUMBER_FORMAT, auto_fit_column_width, parse_amount


class ExcelGenerator:
    def __init__(self, output_dir: str, config: ConfigManager, logger: Optional[logging.Logger] = None):
        self.output_dir = output_dir
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def generate_invoice_list(self, moved_files: Dict[str, List[Dict]]) -> str:
        try:
            wb = Workbook()
            if wb.active:
                wb.remove(wb.active)

            for project_name, files in moved_files.items():
                clean_name = project_name[:31]
                clean_name = "".join(c for c in clean_name if c not in r'[\\/*?:"<>|]')
                if not clean_name:
                    clean_name = "项目清单"

                ws = wb.create_sheet(title=clean_name)

                headers = ['序号', '票号', '购方名称', '发票金额', '发票类型', '备注']
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=1, column=col, value=header)
                    cell.font = Font(bold=True)
                    cell.alignment = Alignment(horizontal='center')

                for col in range(1, len(headers) + 1):
                    ws.cell(row=1, column=col).fill = PatternFill(
                        start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"
                    )

                total_amount = 0.0
                special_count = 0
                general_count = 0

                for row, file_info in enumerate(files, 2):
                    info = file_info['invoice_info']
                    ws.cell(row=row, column=1, value=row - 1)
                    ws.cell(row=row, column=2, value=info.invoice_number if info else "")
                    ws.cell(row=row, column=3, value=info.buyer_name if info else "")

                    amount = parse_amount(info.amount if info else None)
                    amount_cell = ws.cell(row=row, column=4, value=amount)
                    amount_cell.number_format = AMOUNT_NUMBER_FORMAT
                    total_amount += amount

                    inv_type = info.invoice_type if info else ""
                    ws.cell(row=row, column=5, value=inv_type)
                    if inv_type == "专票":
                        special_count += 1
                    elif inv_type == "普票":
                        general_count += 1

                    ws.cell(row=row, column=6, value=info.remarks if info else "")

                stat_row = len(files) + 3
                ws.cell(row=stat_row, column=1, value="统计信息")
                ws.cell(row=stat_row, column=2, value="发票总额")
                ws.cell(row=stat_row, column=3, value=total_amount)
                ws.cell(row=stat_row + 1, column=2, value="发票张数")
                ws.cell(row=stat_row + 1, column=3, value=len(files))
                ws.cell(row=stat_row + 2, column=2, value="专票张数")
                ws.cell(row=stat_row + 2, column=3, value=special_count)
                ws.cell(row=stat_row + 3, column=2, value="普票张数")
                ws.cell(row=stat_row + 3, column=3, value=general_count)

                for i in range(4):
                    ws.cell(row=stat_row + i, column=1).font = Font(bold=True)
                    ws.cell(row=stat_row + i, column=2).font = Font(bold=True)
                    ws.cell(row=stat_row + i, column=3).font = Font(bold=True)

                auto_fit_column_width(ws)

            excel_filepath = os.path.join(self.output_dir, "发票清单.xlsx")
            wb.save(excel_filepath)
            return excel_filepath
        except (IOError, OSError, ValueError) as e:
            self.logger.error(f"保存Excel文件时出错: {e}")
            return ""

    def generate_summary_list(self, moved_files: Dict[str, List[Dict]]) -> str:
        try:
            wb = Workbook()
            ws = wb.active
            if ws:
                ws.title = "汇总清单"
            else:
                ws = wb.create_sheet(title="汇总清单")

            headers = ['序号', '项目名称', '发票张数', '发票总额', '专票张数', '普票张数']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center')

            for col in range(1, len(headers) + 1):
                ws.cell(row=1, column=col).fill = PatternFill(
                    start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"
                )

            total_invoices = 0
            total_amount = 0.0
            total_special = 0
            total_general = 0

            row = 2
            for project_name, files in moved_files.items():
                project_amount = 0.0
                project_special = 0
                project_general = 0

                for file_info in files:
                    info = file_info['invoice_info']
                    amount = parse_amount(info.amount if info else None)
                    project_amount += amount

                    inv_type = info.invoice_type if info else ""
                    if inv_type == "专票":
                        project_special += 1
                    elif inv_type == "普票":
                        project_general += 1

                ws.cell(row=row, column=1, value=row - 1)
                ws.cell(row=row, column=2, value=project_name)
                ws.cell(row=row, column=3, value=len(files))
                amount_cell = ws.cell(row=row, column=4, value=project_amount)
                amount_cell.number_format = AMOUNT_NUMBER_FORMAT
                ws.cell(row=row, column=5, value=project_special)
                ws.cell(row=row, column=6, value=project_general)

                total_invoices += len(files)
                total_amount += project_amount
                total_special += project_special
                total_general += project_general
                row += 1

            ws.cell(row=row, column=1, value="总计")
            ws.cell(row=row, column=2, value="")
            ws.cell(row=row, column=3, value=total_invoices)
            total_amount_cell = ws.cell(row=row, column=4, value=total_amount)
            total_amount_cell.number_format = AMOUNT_NUMBER_FORMAT
            ws.cell(row=row, column=5, value=total_special)
            ws.cell(row=row, column=6, value=total_general)

            for col in range(1, 7):
                ws.cell(row=row, column=col).font = Font(bold=True)
                ws.cell(row=row, column=col).fill = PatternFill(
                    start_color="EEEEEE", end_color="EEEEEE", fill_type="solid"
                )

            auto_fit_column_width(ws)

            excel_filepath = os.path.join(self.output_dir, "发票汇总清单.xlsx")
            wb.save(excel_filepath)
            return excel_filepath
        except (IOError, OSError, ValueError) as e:
            self.logger.error(f"保存Excel文件时出错: {e}")
            return ""

    def generate_project_ledger(self, moved_files: Dict[str, List[Dict]]) -> Dict[str, str]:
        result_paths = {}
        for project_name, files in moved_files.items():
            try:
                wb = Workbook()
                if wb.active:
                    wb.remove(wb.active)

                clean_name = project_name[:31]
                clean_name = "".join(c for c in clean_name if c not in r'[\\/*?:"<>|]')
                if not clean_name:
                    clean_name = "项目台账"

                ws = wb.create_sheet(title=clean_name)

                detail_headers = ['购方名称', '项目归属', '发票含税金额', '税额', '税率', '发票号码', '发票类型', '发票方向']
                for col, header in enumerate(detail_headers, 1):
                    cell = ws.cell(row=1, column=col, value=header)
                    cell.font = Font(bold=True)
                    cell.alignment = Alignment(horizontal='center')
                for col in range(1, len(detail_headers) + 1):
                    ws.cell(row=1, column=col).fill = PatternFill(
                        start_color="4472C4", end_color="4472C4", fill_type="solid"
                    )
                    ws.cell(row=1, column=col).font = Font(bold=True, color="FFFFFF")

                total_amount = 0.0
                total_tax = 0.0
                red_count = 0
                positive_count = 0

                for row, file_info in enumerate(files, 2):
                    info = file_info.get('invoice_info')
                    if not info:
                        continue

                    ws.cell(row=row, column=1, value=info.buyer_name or "")
                    ws.cell(row=row, column=2, value=info.project_name or project_name)

                    amount = parse_amount(info.amount)
                    amount_cell = ws.cell(row=row, column=3, value=amount)
                    amount_cell.number_format = AMOUNT_NUMBER_FORMAT
                    total_amount += amount

                    tax = parse_amount(info.tax_amount)
                    tax_cell = ws.cell(row=row, column=4, value=tax)
                    tax_cell.number_format = AMOUNT_NUMBER_FORMAT
                    total_tax += tax

                    try:
                        rate_str = info.tax_rate if info.tax_rate else ""
                        if rate_str:
                            rate_display = f"{float(rate_str) * 100:.0f}%"
                        else:
                            rate_display = ""
                        ws.cell(row=row, column=5, value=rate_display)
                    except (ValueError, TypeError):
                        ws.cell(row=row, column=5, value="")

                    ws.cell(row=row, column=6, value=info.invoice_number or "")
                    ws.cell(row=row, column=7, value=info.invoice_type or "")
                    direction = info.invoice_direction or "正数发票"
                    ws.cell(row=row, column=8, value=direction)

                    if direction == "冲红发票":
                        red_count += 1
                    else:
                        positive_count += 1

                stat_row = len(files) + 3
                ws.cell(row=stat_row, column=1, value="项目汇总统计")
                ws.cell(row=stat_row, column=1).font = Font(bold=True, size=12)

                summary_items = [
                    ("当月冲红发票数", red_count),
                    ("当月正数发票数", positive_count),
                    ("合同发票数", len(files)),
                    ("合计含税销项发票总额", total_amount),
                    ("合计税额", total_tax),
                ]
                for i, (label, value) in enumerate(summary_items):
                    r = stat_row + 1 + i
                    ws.cell(row=r, column=1, value=label)
                    ws.cell(row=r, column=1).font = Font(bold=True)
                    val_cell = ws.cell(row=r, column=2, value=value)
                    val_cell.font = Font(bold=True)
                    # 金额类统计项设置数字格式
                    if label in ("合计含税销项发票总额", "合计税额"):
                        val_cell.number_format = AMOUNT_NUMBER_FORMAT

                auto_fit_column_width(ws)

                safe_name = "".join(c for c in project_name if c not in r'[<>:"/\\|?*]').strip()
                if not safe_name:
                    safe_name = "未命名项目"
                excel_filename = f"{safe_name}_台账.xlsx"
                excel_filepath = os.path.join(self.output_dir, excel_filename)
                wb.save(excel_filepath)
                result_paths[project_name] = excel_filepath
            except (IOError, OSError, ValueError) as e:
                self.logger.error(f"保存项目 {project_name} 台账Excel时出错: {e}")

        return result_paths

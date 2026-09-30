#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
import posixpath
import re
import shutil
import tempfile
import zipfile
from typing import Callable, Dict, List, Optional

from .config_manager import ConfigManager
from .exceptions import FileOperationError, ZipSecurityError
from .models import InvoiceInfo
from .utils import (
    ensure_unique_filepath,
    parse_amount,
    parse_date_to_year_month,
    sanitize_filename,
    validate_zip_path,
)


class FileHandler:
    def __init__(self, output_dir: str, config: ConfigManager, logger: Optional[logging.Logger] = None):
        self.output_dir = output_dir
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self._temp_files: List[str] = []

    def rename_invoice_file(self, original_path: str, invoice_info: InvoiceInfo) -> str:
        filename_config = self.config.get_section('filename')
        buyer_max = filename_config.get('buyer_name_max_length', 15)
        brand_max = filename_config.get('brand_name_max_length', 10)
        file_max = filename_config.get('filename_max_length', 100)
        buyer_trunc = filename_config.get('buyer_name_truncate_length', 8)
        brand_trunc = filename_config.get('brand_name_truncate_length', 8)
        buyer_fallback_trunc = filename_config.get('buyer_name_fallback_truncate', 10)

        buyer_name = sanitize_filename(invoice_info.buyer_name[:buyer_max] if invoice_info.buyer_name else "")
        amount = invoice_info.amount.replace(',', '') if invoice_info.amount else "0"
        invoice_type = invoice_info.invoice_type or ""

        brand_name = ""
        if invoice_info.brand_name:
            brand_name = sanitize_filename(invoice_info.brand_name)
            brand_name = brand_name[:brand_max] if len(brand_name) > brand_max else brand_name

        buyer_name = re.sub(r'[^\w\u4e00-\u9fff\-_]', '', buyer_name)
        amount = re.sub(r'[^\d.]', '', amount)

        if brand_name:
            new_filename = f"{buyer_name}{brand_name}{amount}{invoice_type}.pdf"
        else:
            new_filename = f"{buyer_name}{amount}{invoice_type}.pdf"

        new_filepath = os.path.join(os.path.dirname(original_path), new_filename)

        if len(new_filename) > file_max:
            if brand_name:
                new_filename = f"{buyer_name[:buyer_trunc]}{brand_name[:brand_trunc]}{amount}{invoice_type}.pdf"
            else:
                new_filename = f"{buyer_name[:buyer_fallback_trunc]}{amount}{invoice_type}.pdf"
            new_filepath = os.path.join(os.path.dirname(original_path), new_filename)

        new_filepath = ensure_unique_filepath(new_filepath)

        # 文件操作模式：copy=复制保留原件（默认），move=直接移走原件
        op_mode = self.config.get('file_operation.mode', 'copy')

        try:
            if original_path != new_filepath:
                if op_mode == 'move':
                    shutil.move(original_path, new_filepath)
                else:
                    shutil.copy2(original_path, new_filepath)
                    self._temp_files.append(new_filepath)
            return new_filepath
        except (IOError, OSError) as e:
            self.logger.error(f"重命名文件时出错: {e}")
            raise FileOperationError(f"重命名文件失败: {original_path}", original_exception=e)

    def classify_invoices(self, pdf_files: List[str], invoice_infos: List[Optional[InvoiceInfo]]) -> dict:
        classified = {}
        defaults = self.config.get_section('defaults')
        unknown_project = defaults.get('unknown_project', '未知项目')
        project_max = self.config.get('filename.project_name_max_length', 30)

        for pdf_file, info in zip(pdf_files, invoice_infos):
            if info is None:
                project_name = unknown_project
            elif info.project_name and info.project_name != unknown_project:
                project_name = sanitize_filename(info.project_name)
            else:
                project_name = sanitize_filename(info.buyer_name or unknown_project)

            project_name = re.sub(r'[^\w\u4e00-\u9fff\-_]', '', project_name)
            if len(project_name) > project_max:
                project_name = project_name[:project_max]
            if not project_name:
                project_name = unknown_project

            if project_name not in classified:
                classified[project_name] = []
            classified[project_name].append({
                'file_path': pdf_file,
                'invoice_info': info,
            })
        return classified

    def move_files_to_project_dirs(self, classified_files: dict,
                                   progress_callback: Optional[Callable[[float, str], None]] = None) -> dict:
        moved_files = {}
        total = sum(len(files) for files in classified_files.values())
        processed = 0

        for project_name, files in classified_files.items():
            moved_files[project_name] = []
            date_groups = {}
            for file_info in files:
                invoice_info = file_info['invoice_info']
                date_key = ""
                if invoice_info and invoice_info.invoice_date:
                    date_key = parse_date_to_year_month(invoice_info.invoice_date)
                if date_key not in date_groups:
                    date_groups[date_key] = []
                date_groups[date_key].append(file_info)

            for date_key, date_files in date_groups.items():
                if date_key:
                    dir_name = f"{date_key}{project_name}"
                else:
                    dir_name = project_name

                project_dir = os.path.join(self.output_dir, dir_name)
                os.makedirs(project_dir, exist_ok=True)

                for file_info in date_files:
                    original_path = file_info['file_path']
                    invoice_info = file_info['invoice_info']

                    if invoice_info is not None:
                        renamed_path = self.rename_invoice_file(original_path, invoice_info)
                    else:
                        renamed_path = original_path

                    filename = os.path.basename(renamed_path)
                    new_path = os.path.join(project_dir, filename)
                    new_path = ensure_unique_filepath(new_path)

                    try:
                        if renamed_path != new_path:
                            shutil.move(renamed_path, new_path)
                        moved_files[project_name].append({
                            'file_path': new_path,
                            'invoice_info': invoice_info,
                        })
                    except (IOError, OSError) as e:
                        self.logger.error(f"移动文件时出错: {e}", exc_info=True)
                        moved_files[project_name].append({
                            'file_path': renamed_path,
                            'invoice_info': invoice_info,
                        })

                    processed += 1
                    if progress_callback and total > 0:
                        pct = processed / total
                        progress_callback(pct, f"移动文件 {processed}/{total}")
        return moved_files

    def create_zip_packages(self, moved_files: dict, ledger_paths: Optional[Dict] = None) -> List[str]:
        zip_files = []
        for project_name, files in moved_files.items():
            pdf_files_in_project = [f['file_path'] for f in files if f['file_path'].endswith('.pdf')]
            if not pdf_files_in_project:
                continue

            safe_project = sanitize_filename(project_name)
            zip_filename = f"{safe_project}.zip"
            zip_filepath = os.path.join(self.output_dir, zip_filename)
            zip_filepath = ensure_unique_filepath(zip_filepath)

            try:
                with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    project_dir_in_zip = safe_project

                    for file_path in pdf_files_in_project:
                        if not validate_zip_path(file_path, self.output_dir):
                            self.logger.warning(f"ZIP路径穿越风险，跳过文件: {file_path}")
                            continue
                        if os.path.exists(file_path):
                            # ZIP 规范要求使用 / 作为路径分隔符，不能用 os.path.join（Windows 下是 \）
                            arcname = posixpath.join(project_dir_in_zip, os.path.basename(file_path))
                            zipf.write(file_path, arcname)
                        else:
                            self.logger.warning(f"文件不存在: {file_path}")

                    xlsx_files_in_project = [f['file_path'] for f in files if f['file_path'].endswith('.xlsx')]
                    for xlsx_path in xlsx_files_in_project:
                        if os.path.exists(xlsx_path):
                            arcname = posixpath.join(project_dir_in_zip, os.path.basename(xlsx_path))
                            zipf.write(xlsx_path, arcname)

                    if ledger_paths and project_name in ledger_paths:
                        ledger_file = ledger_paths[project_name]
                        if os.path.exists(ledger_file) and validate_zip_path(ledger_file, self.output_dir):
                            arcname = posixpath.join(project_dir_in_zip, os.path.basename(ledger_file))
                            zipf.write(ledger_file, arcname)

                zip_files.append(zip_filepath)
            except zipfile.BadZipFile as e:
                self.logger.error(f"ZIP文件损坏: {e}", exc_info=True)
            except (IOError, OSError) as e:
                self.logger.error(f"创建ZIP文件时出错: {e}", exc_info=True)

        return zip_files

    @staticmethod
    def match_red_invoices(invoice_infos: List[Optional[InvoiceInfo]]) -> Dict[str, List[int]]:
        """冲红发票与原票自动配对。

        匹配规则（来自 README）：
        - 购方名称相同
        - 金额绝对值相等（冲红为负，原票为正）
        - 一对一精确匹配（每张冲红只匹配一张原票）

        返回字典：
        {
            "matched": [(red_idx, positive_idx), ...],   # 已配对的 (冲红索引, 原票索引)
            "unmatched_red": [red_idx, ...],              # 未找到原票的冲红发票索引
        }
        """
        red_indices: List[int] = []
        positive_indices: List[int] = []

        for i, info in enumerate(invoice_infos):
            if info is None or not info.buyer_name:
                continue
            if info.invoice_direction == "冲红发票":
                red_indices.append(i)
            elif info.invoice_direction == "正数发票":
                positive_indices.append(i)

        matched: List[tuple] = []
        used_positive: set = set()

        for red_idx in red_indices:
            red_info = invoice_infos[red_idx]
            try:
                red_amount = abs(float(red_info.amount.replace(',', '')))
            except (ValueError, TypeError, AttributeError):
                continue

            best_match = None
            for pos_idx in positive_indices:
                if pos_idx in used_positive:
                    continue
                pos_info = invoice_infos[pos_idx]
                if pos_info.buyer_name != red_info.buyer_name:
                    continue
                try:
                    pos_amount = float(pos_info.amount.replace(',', ''))
                except (ValueError, TypeError, AttributeError):
                    continue
                if abs(pos_amount) == red_amount:
                    best_match = pos_idx
                    break

            if best_match is not None:
                matched.append((red_idx, best_match))
                used_positive.add(best_match)

        unmatched_red = [idx for idx in red_indices if idx not in {r for r, _ in matched}]

        return {"matched": matched, "unmatched_red": unmatched_red}

    @staticmethod
    def deduplicate_invoices(invoice_infos: List[Optional[InvoiceInfo]]) -> List[int]:
        """重复发票去重。

        幂等键：发票号码 + 校验码（两者均非空时才参与去重）。
        仅保留首次出现的发票，返回被标记为重复的索引列表。

        返回：[duplicate_idx, ...]  — 调用方可据此跳过后续重复文件
        """
        seen_keys: set = set()
        duplicate_indices: List[int] = []

        for i, info in enumerate(invoice_infos):
            if info is None:
                continue
            # 仅当发票号码和校验码均有值时才做去重判断
            number = (info.invoice_number or "").strip()
            check_code = (info.check_code or "").strip()
            if not number or number == "未知":
                continue
            # 幂等键：发票号码 + 校验码（校验码为空时仅用号码）
            dedup_key = f"{number}|{check_code}" if check_code else f"{number}|"
            if dedup_key in seen_keys:
                duplicate_indices.append(i)
            else:
                seen_keys.add(dedup_key)

        return duplicate_indices

    def cleanup_temp_files(self) -> None:
        for temp_file in self._temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except (IOError, OSError) as e:
                self.logger.warning(f"清理临时文件失败: {temp_file}, {e}")
        self._temp_files.clear()

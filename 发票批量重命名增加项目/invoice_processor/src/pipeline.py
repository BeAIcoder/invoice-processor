#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""发票处理管线服务层。

将 GUI 中 100+ 行的处理逻辑提取为独立服务，使其：
1. 可脱离 Tkinter 在测试中直接调用
2. 处理步骤清晰可追踪
3. 进度回调通过统一接口暴露
"""

import logging
import os
from typing import Callable, Dict, List, Optional, Tuple

from .config_manager import ConfigManager
from .excel_generator import ExcelGenerator
from .file_handler import FileHandler
from .models import InvoiceInfo, ProcessingResult
from .pdf_processor import PDFInvoiceProcessor

ProgressCallback = Callable[[float, str], None]
LogCallback = Callable[[str], None]


class ProcessingPipeline:
    """发票处理管线，封装从扫描到打包的完整流程。

    用法：
        pipeline = ProcessingPipeline(config, logger)
        result = pipeline.run(input_path, output_dir, on_progress, on_log)
    """

    def __init__(self, config: ConfigManager, logger: Optional[logging.Logger] = None):
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def run(
        self,
        input_path: str,
        output_dir: str,
        on_progress: Optional[ProgressCallback] = None,
        on_log: Optional[LogCallback] = None,
    ) -> ProcessingResult:
        """执行完整处理流程，返回 ProcessingResult。

        参数：
            input_path: 待处理的文件或文件夹路径
            output_dir: 输出目录
            on_progress: 进度回调 (percentage: float, description: str)
            on_log: 日志回调 (message: str)
        """
        result = ProcessingResult()
        file_handler = None

        try:
            self._log(on_log, "开始处理发票...")
            self._log(on_log, f"输入路径: {input_path}")
            self._log(on_log, f"输出路径: {output_dir}")

            pdf_processor = PDFInvoiceProcessor(self.config, self.logger)
            file_handler = FileHandler(output_dir, self.config, self.logger)

            # 1. 扫描 PDF（排除输出目录，避免重复处理已生成的文件）
            self._log(on_log, "正在扫描PDF文件...")
            pdf_files = pdf_processor.get_all_pdfs(input_path, on_progress, exclude_dir=output_dir)
            result.total_count = len(pdf_files)
            self._log(on_log, f"找到 {len(pdf_files)} 个PDF文件")

            if not pdf_files:
                self._log(on_log, "未找到PDF文件，处理结束")
                return result

            # 2. 提取发票信息
            self._log(on_log, "正在提取发票信息...")
            invoice_infos, failure_count, incomplete_count = self._extract_infos(
                pdf_processor, pdf_files, on_progress, on_log
            )
            result.success_count = len(pdf_files) - failure_count
            result.failure_count = failure_count
            result.incomplete_count = incomplete_count
            summary_msg = f"信息提取完成: 成功 {result.success_count} 个, 失败 {failure_count} 个"
            if incomplete_count > 0:
                summary_msg += f", 其中 {incomplete_count} 个提取不完整（部分字段为默认值）"
            self._log(on_log, summary_msg)

            for i, info in enumerate(invoice_infos):
                if info is None:
                    result.failed_files.append(pdf_files[i])

            # 2.5 重复发票去重（发票号码+校验码幂等）
            duplicate_indices = file_handler.deduplicate_invoices(invoice_infos)
            result.duplicate_count = len(duplicate_indices)
            if duplicate_indices:
                self._log(on_log, f"发现 {len(duplicate_indices)} 个重复发票，将跳过处理")
                for idx in duplicate_indices:
                    dup_file = pdf_files[idx] if idx < len(pdf_files) else "未知文件"
                    self._log(on_log, f"  重复: {os.path.basename(dup_file)}")
                    invoice_infos[idx] = None
                    pdf_files[idx] = ""
                clean_pairs = [(f, i) for f, i in zip(pdf_files, invoice_infos) if f]
                pdf_files = [p[0] for p in clean_pairs]
                invoice_infos = [p[1] for p in clean_pairs]

            # 2.6 冲红发票与原票自动配对
            red_match = file_handler.match_red_invoices(invoice_infos)
            result.red_matched_count = len(red_match["matched"])
            result.red_unmatched_count = len(red_match["unmatched_red"])
            if red_match["matched"]:
                self._log(on_log, f"冲红发票配对完成: {len(red_match['matched'])} 对")
                for red_idx, pos_idx in red_match["matched"]:
                    red_info = invoice_infos[red_idx]
                    pos_info = invoice_infos[pos_idx]
                    self._log(on_log, f"  配对: 冲红[{red_info.invoice_number}] ↔ 原票[{pos_info.invoice_number}]"
                              f" (购方: {red_info.buyer_name})")
            if red_match["unmatched_red"]:
                self._log(on_log, f"  未找到原票的冲红发票: {len(red_match['unmatched_red'])} 张")

            # 3. 分类发票
            self._log(on_log, "正在分类发票...")
            classified_files = file_handler.classify_invoices(pdf_files, invoice_infos)
            result.classified_projects = len(classified_files)
            self._log(on_log, f"分类完成，共 {len(classified_files)} 个项目")
            for project_name, files in classified_files.items():
                self._log(on_log, f"  项目: {project_name} ({len(files)} 个文件)")

            # 4. 移动和重命名文件
            self._log(on_log, "正在移动和重命名文件（按开票日期分类生成目录）...")
            moved_files = file_handler.move_files_to_project_dirs(classified_files, on_progress)

            # 5. 生成 Excel 清单（每个项目目录内）
            self._log(on_log, "正在生成Excel清单...")
            self._generate_project_lists(moved_files, output_dir, on_log)

            global_excel = ExcelGenerator(output_dir, self.config, self.logger)
            summary_path = global_excel.generate_summary_list(moved_files)
            if summary_path:
                self._log(on_log, f"全局汇总清单已生成: {summary_path}")

            # 6. 生成项目台账
            self._log(on_log, "正在生成项目台账...")
            ledger_paths = self._generate_ledgers(moved_files, output_dir, on_log)

            # 7. 创建 ZIP 包
            self._log(on_log, "正在创建ZIP压缩包...")
            zip_files = file_handler.create_zip_packages(moved_files, ledger_paths=ledger_paths)
            result.zip_packages = zip_files
            for zip_file in zip_files:
                self._log(on_log, f"ZIP包已创建: {zip_file}")

            self._log(on_log, "所有处理完成！")
            return result

        except Exception as e:
            self.logger.error(f"处理出错: {e}", exc_info=True)
            self._log(on_log, f"处理出错: {str(e)}")
            return result
        finally:
            if file_handler:
                file_handler.cleanup_temp_files()

    def _extract_infos(
        self,
        pdf_processor: PDFInvoiceProcessor,
        pdf_files: List[str],
        on_progress: Optional[ProgressCallback],
        on_log: Optional[LogCallback],
    ) -> Tuple[List[Optional[InvoiceInfo]], int, int]:
        """提取所有 PDF 的发票信息，返回 (infos, failure_count, incomplete_count)。"""
        invoice_infos: List[Optional[InvoiceInfo]] = []
        failure_count = 0
        incomplete_count = 0

        for i, pdf_file in enumerate(pdf_files):
            pct = (i + 1) / len(pdf_files)
            self._progress(on_progress, pct, f"提取信息 {i + 1}/{len(pdf_files)}")
            self._log(on_log, f"处理文件 {i + 1}/{len(pdf_files)}: {os.path.basename(pdf_file)}")

            info = None
            try:
                info = pdf_processor.extract_info_from_pdf(pdf_file)
            except Exception as e:
                self.logger.error(f"提取PDF信息异常: {pdf_file}: {e}", exc_info=True)
                info = None

            if info is None:
                failure_count += 1
            else:
                if not info.extraction_success:
                    incomplete_count += 1
                    self._log(on_log, f"  ⚠ 提取不完整: {os.path.basename(pdf_file)}（部分字段使用默认值）")
                self._log(
                    on_log,
                    f"  提取信息 - 发票号码: {info.invoice_number}, "
                    f"购方名称: {info.buyer_name}, 金额: {info.amount}, 日期: {info.invoice_date}",
                )
            invoice_infos.append(info)

        return invoice_infos, failure_count, incomplete_count

    def _generate_project_lists(
        self,
        moved_files: Dict[str, List[Dict]],
        output_dir: str,
        on_log: Optional[LogCallback],
    ) -> None:
        """为每个项目目录生成详细清单 Excel。

        目录命名格式为 "{年月}{项目名}" 或 "{项目名}"，
        因此用后缀精确匹配（dir_name 以 project_name 结尾）而非前缀包含匹配，
        避免"广场"误匹配到"XX广场"等不同项目。
        """
        project_dirs: Dict[str, str] = {}
        for root_dir, _dirs, files in os.walk(output_dir):
            pdfs = [f for f in files if f.endswith(".pdf")]
            if pdfs:
                project_dirs[os.path.basename(root_dir)] = root_dir

        for project_name, files in moved_files.items():
            project_dir = None
            for dir_name, dir_path in project_dirs.items():
                # 后缀精确匹配：目录名以项目名结尾
                if dir_name == project_name or dir_name.endswith(project_name):
                    project_dir = dir_path
                    break
            if project_dir:
                project_excel = ExcelGenerator(project_dir, self.config, self.logger)
                project_moved = {project_name: files}
                detail_path = project_excel.generate_invoice_list(project_moved)
                if detail_path:
                    self._log(on_log, f"项目 {project_name} 的详细清单已生成: {detail_path}")

    def _generate_ledgers(
        self,
        moved_files: Dict[str, List[Dict]],
        output_dir: str,
        on_log: Optional[LogCallback],
    ) -> Dict[str, str]:
        """生成项目台账 Excel，返回 {project_name: ledger_path}。"""
        try:
            ledger_excel = ExcelGenerator(output_dir, self.config, self.logger)
            ledger_paths = ledger_excel.generate_project_ledger(moved_files)
            if ledger_paths:
                for pname, lpath in ledger_paths.items():
                    self._log(on_log, f"项目 {pname} 台账已生成: {lpath}")
            else:
                self._log(on_log, "项目台账生成失败")
            return ledger_paths or {}
        except Exception as e:
            self.logger.error(f"生成项目台账时出错: {e}", exc_info=True)
            self._log(on_log, f"生成项目台账时出错: {e}")
            return {}

    @staticmethod
    def _progress(cb: Optional[ProgressCallback], pct: float, desc: str) -> None:
        if cb:
            try:
                cb(pct, desc)
            except Exception:
                pass

    @staticmethod
    def _log(cb: Optional[LogCallback], message: str) -> None:
        if cb:
            try:
                cb(message)
            except Exception:
                pass

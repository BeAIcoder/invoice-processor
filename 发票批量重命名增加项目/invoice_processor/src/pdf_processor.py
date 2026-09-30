#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
import re
from functools import lru_cache
from typing import Callable, List, Optional

import pdfplumber

from .config_manager import ConfigManager
from .exceptions import PDFExtractionError
from .models import InvoiceInfo


@lru_cache(maxsize=512)
def _compile_pattern(pattern: str) -> re.Pattern:
    """编译并缓存正则表达式，避免对同一模式重复编译。"""
    return re.compile(pattern)


def _search_first(pattern: str, text: str) -> Optional[str]:
    """用缓存的正则模式搜索第一个匹配，返回 group(1) 或 None。"""
    match = _compile_pattern(pattern).search(text)
    return match.group(1) if match else None


class PDFInvoiceProcessor:
    def __init__(self, config: ConfigManager, logger: Optional[logging.Logger] = None):
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def extract_info_from_pdf(self, pdf_path: str) -> Optional[InvoiceInfo]:
        try:
            text = self._extract_text_once(pdf_path)
            if not text.strip():
                self.logger.warning(f"PDF文件文本为空: {pdf_path}")
                return None
            text = self._clean_text(text)
            invoice_info = self._parse_invoice_info(text)
            return invoice_info
        except pdfplumber.utils.exceptions.PdfminerException as e:
            # PDF 损坏、格式不支持等：记录日志并返回 None（用户视角是"提取失败"）
            self.logger.error(f"PDF文件损坏或格式不支持 {pdf_path}: {e}")
            return None
        except (IOError, OSError) as e:
            self.logger.error(f"无法读取PDF文件 {pdf_path}: {e}")
            raise PDFExtractionError(f"读取PDF文件失败: {pdf_path}", original_exception=e)
        except PDFExtractionError:
            raise
        except Exception as e:
            self.logger.error(f"提取PDF信息时出错 {pdf_path}: {e}", exc_info=True)
            raise PDFExtractionError(f"提取PDF信息时出错: {pdf_path}", original_exception=e)

    def _extract_text_once(self, pdf_path: str) -> str:
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            if not text.strip():
                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables:
                        for row in table:
                            text += " ".join([str(cell) if cell else "" for cell in row]) + "\n"
        return text

    def _clean_text(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s\u4e00-\u9fff:：，,。\.￥%;；（）\(\)\-]+', '', text)
        return text.strip()

    def _parse_invoice_info(self, text: str) -> InvoiceInfo:
        info = InvoiceInfo()
        defaults = self.config.get_section('defaults')

        info.invoice_date = self._extract_date(text)
        info.invoice_number = self._extract_invoice_number(text)
        info.check_code = self._extract_check_code(text)
        info.buyer_name = self._extract_buyer_name(text)
        info.amount = self._extract_amount(text)
        info.invoice_type = self._extract_invoice_type(text)
        info.remarks = self._extract_remarks(text)
        info.brand_name = self._extract_brand_from_text(text)

        project_name = self._extract_project_from_text(text, info.brand_name, info.remarks, info.buyer_name)
        info.project_name = project_name

        info.tax_rate = self._extract_tax_rate(text)
        info.tax_amount = self._extract_tax_amount(text, info.amount, info.tax_rate)
        info.invoice_direction = self._determine_invoice_direction(text, info.amount)

        # 跟踪提取完整性：核心字段任一回退到默认值即标记为不完整
        extraction_complete = True
        if not info.invoice_number:
            info.invoice_number = defaults.get('unknown_number', '未知')
            extraction_complete = False
        if not info.buyer_name:
            info.buyer_name = defaults.get('unknown_company', '未知公司')
            extraction_complete = False
        if not info.amount:
            info.amount = defaults.get('unknown_amount', '0.00')
            extraction_complete = False
        if not info.invoice_type:
            info.invoice_type = defaults.get('unknown_type', '未知')
            extraction_complete = False
        info.extraction_success = extraction_complete

        return info

    def _extract_date(self, text: str) -> str:
        patterns = self.config.get('extraction.date_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                return result
        fallback = _search_first(r'(\d{4}年\d{1,2}月\d{1,2}日)', text)
        if fallback:
            return fallback
        return ""

    def _extract_invoice_number(self, text: str) -> str:
        patterns = self.config.get('extraction.invoice_number_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                return result
        return ""

    def _extract_check_code(self, text: str) -> str:
        patterns = self.config.get('extraction.check_code_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                return result
        return ""

    def _extract_buyer_name(self, text: str) -> str:
        defaults = self.config.get_section('defaults')
        unknown = defaults.get('unknown_company', '未知公司')
        patterns = self.config.get('extraction.buyer_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                potential_name = result.strip()
                potential_name = re.sub(r'\s+', '', potential_name)
                potential_name = potential_name.strip(' :：')
                if potential_name and 1 < len(potential_name) < 20:
                    return potential_name

        special_result = _search_first(r'名称[：:]\s*([^\s]{2,10})\s+销', text)
        if special_result:
            potential_name = special_result.strip()
            if potential_name and 1 < len(potential_name) < 20:
                return potential_name

        fallback_patterns = self.config.get('extraction.buyer_fallback_patterns', [])
        for pattern in fallback_patterns:
            result = _search_first(pattern, text)
            if result and len(result.strip()) > 1:
                potential_name = result.strip()
                if not any(kw in potential_name for kw in ['发票', '代码', '号码', '校验', '金额', '合计', '人民币']):
                    if 2 <= len(potential_name) <= 10:
                        return potential_name
        return unknown

    def _extract_amount(self, text: str) -> str:
        patterns = self.config.get('extraction.amount_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                return result
        return ""

    def _extract_invoice_type(self, text: str) -> str:
        if "专用发票" in text or "增值税专用发票" in text:
            return "专票"
        elif "普通发票" in text or "增值税普通发票" in text:
            return "普票"
        elif "电子发票" in text and "专用" in text:
            return "专票"
        elif "电子发票" in text and "普通" in text:
            return "普票"
        return ""

    def _extract_remarks(self, text: str) -> str:
        patterns = self.config.get('extraction.remarks_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                return result.strip()
        return ""

    def _extract_brand_from_text(self, text: str) -> Optional[str]:
        patterns = self.config.get('extraction.brand_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                return result.strip()
        return None

    def _extract_tax_rate(self, text: str) -> Optional[str]:
        patterns = self.config.get('extraction.tax_rate_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                rate_str = result.strip()
                try:
                    rate = float(rate_str.replace(',', ''))
                    if rate > 1:
                        rate = rate / 100
                    return str(rate)
                except (ValueError, TypeError):
                    pass
        return None

    def _extract_tax_amount(self, text: str, amount: Optional[str], tax_rate: Optional[str]) -> Optional[str]:
        patterns = self.config.get('extraction.tax_amount_patterns', [])
        for pattern in patterns:
            result = _search_first(pattern, text)
            if result:
                return result.strip()
        return self._calculate_tax_amount(amount, tax_rate)

    def _calculate_tax_amount(self, amount: Optional[str], tax_rate: Optional[str]) -> Optional[str]:
        if not amount or not tax_rate:
            default_rate = self.config.get('extraction.default_tax_rate', '0.06')
            if amount and default_rate:
                tax_rate = default_rate
            else:
                return None
        try:
            amt = float(amount.replace(',', ''))
            rate = float(tax_rate)
            tax = amt / (1 + rate) * rate
            return f"{tax:.2f}"
        except (ValueError, TypeError, ZeroDivisionError):
            return None

    def _determine_invoice_direction(self, text: str, amount: Optional[str]) -> str:
        red_keywords = self.config.get('extraction.red_invoice_keywords', ['冲红', '红字', '负数'])
        for keyword in red_keywords:
            if keyword in text:
                return "冲红发票"
        if amount:
            try:
                amt = float(amount.replace(',', ''))
                if amt < 0:
                    return "冲红发票"
            except (ValueError, TypeError):
                pass
        return "正数发票"

    def _extract_project_from_text(self, text: str, brand_name: Optional[str],
                                   remarks: str, buyer_name: str) -> str:
        defaults = self.config.get_section('defaults')
        unknown_project = defaults.get('unknown_project', '未知项目')
        keywords = self.config.get('extraction.address_keywords', [])
        address_patterns = self.config.get('extraction.address_patterns', [])
        meaningless = self.config.get('extraction.meaningless_words', [])
        remarks_rules = self.config.get('extraction.remarks_category_rules', [])
        force_mapping = self.config.get('extraction.address_force_mapping', {})

        remarks_text = (remarks or "") + " " + text
        for rule in remarks_rules:
            rule_keywords = rule.get('keywords', [])
            category = rule.get('category', '')
            if any(kw in remarks_text for kw in rule_keywords):
                return category

        address_text = ""
        for pattern in address_patterns:
            result = _search_first(pattern, text)
            if result:
                address_text = result
                break

        if address_text:
            for keyword in keywords:
                if keyword in address_text:
                    if keyword in force_mapping:
                        return force_mapping[keyword]
                    return keyword
            chinese_words = re.findall(r'[\u4e00-\u9fff]+', address_text)
            if chinese_words:
                meaningful_words = [w for w in chinese_words if len(w) > 1 and w not in meaningless]
                if meaningful_words:
                    if brand_name:
                        return brand_name
                    return meaningful_words[-1]
                else:
                    if brand_name:
                        return brand_name
                    return chinese_words[-1]

        if brand_name:
            return brand_name

        stall_result = _search_first(r'铺位[：:]\s*([^\s;]+)', text)
        if stall_result:
            return stall_result

        if remarks:
            return remarks[:10]

        return buyer_name if buyer_name and buyer_name != defaults.get('unknown_company', '未知公司') else unknown_project

    def get_all_pdfs(
        self,
        path: str,
        progress_callback: Optional[Callable[[float, str], None]] = None,
        exclude_dir: Optional[str] = None,
    ) -> List[str]:
        """扫描路径下所有 PDF 文件。

        参数：
            path: 输入文件或文件夹路径
            progress_callback: 进度回调
            exclude_dir: 需要排除的目录（如输出目录），避免重复处理已生成的文件
        """
        pdf_files: List[str] = []
        exclude_abs = os.path.abspath(exclude_dir) if exclude_dir else None

        if os.path.isfile(path) and path.lower().endswith('.pdf'):
            pdf_files.append(path)
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                # 排除输出目录，避免把已处理/重命名的文件重复扫描进来
                if exclude_abs:
                    root_abs = os.path.abspath(root)
                    if root_abs == exclude_abs or root_abs.startswith(exclude_abs + os.sep):
                        continue
                for file in files:
                    if file.lower().endswith('.pdf'):
                        pdf_files.append(os.path.join(root, file))
        if progress_callback:
            progress_callback(1.0, f"找到 {len(pdf_files)} 个PDF文件")
        return pdf_files

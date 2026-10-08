#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
from typing import Any, Dict, Optional

import yaml

from .exceptions import ConfigError

logger = logging.getLogger(__name__)


class ConfigManager:
    #: 本机真实业务配置文件名（不入库；存在时覆盖内置默认与主配置）
    LOCAL_CONFIG_NAMES = ('config.local.yaml', 'config.local.yml')

    def __init__(self, config_path: Optional[str] = None):
        self._config = self._load_default_config()
        if config_path and os.path.exists(config_path):
            self._load_from_file(config_path)
        # 本机真实业务配置（config.local.yaml，.gitignore 排除）：覆盖内置示例默认。
        # 单元测试设 INVOICE_CONFIG_EXAMPLE=1 强制示例值，避免依赖本机文件。
        if os.getenv('INVOICE_CONFIG_EXAMPLE', '').strip().lower() not in ('1', 'true', 'yes'):
            for p in self._local_config_candidates(config_path):
                if os.path.exists(p):
                    self._load_from_file(p)
                    break
        self._validate_config(self._config)

    @classmethod
    def _local_config_candidates(cls, config_path: Optional[str]) -> list:
        """config.local.yaml 候选位置（主配置同目录 / 项目根 / 当前目录）。"""
        cands = []
        if config_path:
            d = os.path.dirname(os.path.abspath(config_path))
            cands += [os.path.join(d, n) for n in cls.LOCAL_CONFIG_NAMES]
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # invoice_processor/
        cands += [os.path.join(root, n) for n in cls.LOCAL_CONFIG_NAMES]
        cands += [os.path.join(os.getcwd(), n) for n in cls.LOCAL_CONFIG_NAMES]
        return cands

    def _load_default_config(self) -> Dict:
        return {
            'extraction': {
                'address_keywords': [
                    '茶溪', '商业街', '购物中心', '广场',
                    '大厦', '园区', '金湾', '示例北路', '示例路',
                ],
                'remarks_category_rules': [
                    {'keywords': ['活动'], 'category': '场地服务费'},
                    {'keywords': ['场地'], 'category': '场地服务费'},
                ],
                'address_force_mapping': {
                    '示例路': '金湾',
                },
                'province_abbreviations': '云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳',
                'address_patterns': [
                    r'不动产地址[：:](.*?)[;；]',
                    r'(云南省昆明市西山区西山风景名胜区茶溪[^\n\r;；]*)',
                    r'(云南省昆明市五华区示例北路600号[^\n\r;；]*)',
                    r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?街[^\n\r;；]*)',
                    r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?路[^\n\r;；]*)',
                    r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?大道[^\n\r;；]*)',
                    r'([云贵川渝桂琼粤赣闽浙沪苏皖鄂湘豫冀鲁晋陕甘宁蒙辽吉黑新藏青台港澳][^\n\r]*?[市州][^\n\r]*?[区县][^\n\r]*?花街[^\n\r;；]*)',
                ],
                'date_patterns': [
                    r'开票日期[：:]\s*(\d{4}年\d{1,2}月\d{1,2}日)',
                    r'开票日期[：:]\s*(\d{4}-\d{1,2}-\d{1,2})',
                    r'开票日期[：:]\s*(\d{4}\.\d{1,2}\.\d{1,2})',
                    r'开票日期[：:]\s*(\d{4}/\d{1,2}/\d{1,2})',
                    r'(\d{4}年\d{1,2}月\d{1,2}日)[^\n\r]*开票',
                    r'(\d{4}-\d{1,2}-\d{1,2})[^\n\r]*开票',
                ],
                'invoice_number_patterns': [
                    r'发票号码[：:]\s*(\d+)',
                    r'No[.．]\s*(\d+)',
                    r'发票号码.*?(\d{8,})',
                    r'号码[：:]\s*(\d{8,})',
                ],
                'check_code_patterns': [
                    r'校验码[：:]\s*(\d+)',
                    r'校验码.*?(\d{20})',
                    r'Check Code[：:]\s*(\d+)',
                    r'校验码[：:]\s*(\d{20})',
                ],
                'buyer_patterns': [
                    r'购\s+名称[：:]\s*([^\s]{2,10})\s+销',
                    r'购.*?名称[：:]\s*([^\s]{2,10})\s+销',
                    r'购[^\n\r]*?名称[：:]\s*([^\s]{2,10})',
                    r'买[^\n\r]*?名称[：:]\s*([^\s]{2,10})',
                ],
                'buyer_fallback_patterns': [
                    r'购方[:：]\s*([^\n\r]+)',
                    r'买方[:：]\s*([^\n\r]+)',
                    r'单位名称[:：]\s*([^\n\r]+)',
                ],
                # 金额模式必须支持负号开头（冲红发票金额为负数），否则负号会被吞掉
                'amount_patterns': [
                    r'金额[：:]\s*(-?\s*[0-9,]+\.?\d*)',
                    r'Amount[：:]\s*(-?\s*[0-9,]+\.?\d*)',
                    r'价税合计.*?￥?\s*(-?\s*[0-9,]+\.?\d*)',
                    r'价税合计.*?(-?\d+\.\d{2})',
                    r'价税合计[：:]\s*￥?\s*(-?\s*[0-9,]+\.?\d*)',
                    r'合计[：:]\s*￥?\s*(-?\s*[0-9,]+\.?\d*)',
                    r'价税合计大写.*?小写\s*(-?\s*[0-9,]+\.?\d*)',
                    r'价税合计（大写）.*?（小写）\s*¥(-?\s*[0-9,]+\.?\d*)',
                ],
                'remarks_patterns': [
                    r'备[^\n\r]*注[^\n\r]*(.*)',
                    r'备注[：:]\s*([^\n\r]+)',
                    r'备[^\n\r]*注[^\n\r]*\n\s*([^\n\r]+)',
                ],
                'brand_patterns': [
                    r'品牌[：:]\s*([^\s;；]+)',
                    r'品牌[:：]\s*([^;；\n\r]+)',
                ],
                'meaningless_words': ['备', '注', '开票', '下载', '次数', '不动产', '地址'],
                'tax_amount_patterns': [
                    r'税额[：:]\s*￥?¥?(-?\s*[0-9,]+\.?\d*)',
                    r'合计.*?税额[：:]\s*￥?¥?(-?\s*[0-9,]+\.?\d*)',
                ],
                'tax_rate_patterns': [
                    r'税率[：:]\s*([0-9]+\.?\d*)%?',
                    r'税率[：:]\s*(\d+)%',
                ],
                'default_tax_rate': '0.06',
                'red_invoice_keywords': ['冲红', '红字', '负数'],
            },
            'filename': {
                'buyer_name_max_length': 15,
                'brand_name_max_length': 10,
                'filename_max_length': 100,
                'buyer_name_truncate_length': 8,
                'brand_name_truncate_length': 8,
                'buyer_name_fallback_truncate': 10,
                'project_name_max_length': 30,
            },
            'file_operation': {
                # 文件操作模式：copy=复制（保留原件，默认）, move=移动（直接移走原件）
                'mode': 'copy',
            },
            'gui': {
                'window_size': '700x500',
                'window_title': '数电发票PDF处理工具 - 重构版',
            },
            'defaults': {
                'unknown_company': '未知公司',
                'unknown_project': '未知项目',
                'unknown_amount': '0.00',
                'unknown_type': '未知',
                'unknown_number': '未知',
            },
            'logging': {
                'level': 'INFO',
                'log_dir': 'logs',
                'max_bytes': 10485760,
                'backup_count': 5,
                'format': '%(asctime)s [%(levelname)s] [%(name)s] %(message)s',
            },
        }

    def _load_from_file(self, config_path: str) -> None:
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
            if user_config and isinstance(user_config, dict):
                self._config = self._merge_config(self._config, user_config)
        except yaml.YAMLError as e:
            raise ConfigError(f"配置文件格式错误: {e}", original_exception=e)
        except IOError as e:
            logger.warning(f"无法读取配置文件 {config_path}: {e}，使用默认配置")

    def _merge_config(self, default: Dict, user: Dict) -> Dict:
        result = default.copy()
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        return result

    def _validate_config(self, config: Dict) -> None:
        valid_log_levels = {'DEBUG', 'INFO', 'WARNING', 'ERROR'}
        log_level = config.get('logging', {}).get('level', 'INFO')
        if log_level.upper() not in valid_log_levels:
            logger.warning(f"无效的日志级别 '{log_level}'，使用默认值 INFO")
            config.setdefault('logging', {})['level'] = 'INFO'
        window_size = config.get('gui', {}).get('window_size', '700x500')
        try:
            w, h = window_size.split('x')
            if int(w) < 200 or int(h) < 200:
                raise ValueError
        except (ValueError, AttributeError):
            logger.warning(f"无效的窗口尺寸 '{window_size}'，使用默认值 700x500")
            config.setdefault('gui', {})['window_size'] = '700x500'

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def get_section(self, section: str) -> Dict:
        return self._config.get(section, {})

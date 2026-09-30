#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试改进后的购买方名称提取逻辑
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_improved_extraction():
    """测试改进后的提取逻辑"""
    print("测试改进后的购买方名称提取逻辑...")
    
    # 模拟真实发票文本格式
    real_invoice_samples = [
        {
            "name": "样本1",
            "text": "甲某 销 名称：示例商业管理有限公司 买 售 方 方 信 统一社会信用代码纳税人识别号： 信 统一社会信用代码纳税人识别号：91330100MA0000000X 息 息 项目名称 规格型号 单 位 数 量 单 价 金 额 税率征收率 税 额 企业管理服务综合管理 0.68 6 0.04 费 合 计 0.68 0.04 价税合计大写 柒角贰分 小写 0.72 销方开户银行:示例银行示例支行 银行账号:53050194500000000001 云南省昆明市西山区西山风景名胜区茶溪铺位:F02002品牌:唐菓子 备 注 开票人：开票人甲 下载次数：1",
            "expected_buyer": "示例商业管理有限公司"
        },
        {
            "name": "样本2",
            "text": "乙某 销 名称：示例商业管理有限公司 买 售 方 方 信 统一社会信用代码纳税人识别号： 信 统一社会信用代码纳税人识别号：91330100MA0000000X 息 息 项目名称 规格型号 单 位 数 量 单 价 金 额 税率征收率 税 额 企业管理服务综合管理 944.03 6 56.64 费 合 计 944.03 56.64 价税合计大写 壹仟圆陆角柒分 小写 1000.67 销方开户银行:示例银行示例支行 银行账号:53050194500000000001 云南省昆明市西山区西山风景名胜区茶溪铺位:DZM04品牌:老巷子粑粑卷 备 注 开票人 ：开票人甲 下载次数：1",
            "expected_buyer": "示例商业管理有限公司"
        },
        {
            "name": "样本3",
            "text": "丙某 销 名称：示例商业管理有限公司 买 售 方 方 信 统一社会信用代码纳税人识别号： 信 统一社会信用代码纳税人识别号：91330100MA0000000X 息 息 项目名称 产权证书不动产权证号 面积单位 数 量 单 价 金 额 税率征收率 税 额 经营租 赁固定租金 云2021西山区不动产权 平方米 1 9174.31 9174.31 9 825.69 第0352993号 合 计 9174.31 825.69 价税合计大写 壹万圆整 小写 10000.00 不动产地址:云南省昆明市西山区西山风景名胜区茶溪铺位:C01006品牌:寻甸清真牛肉面 租赁期起止:20250401 2026033 1 跨地市标志:否 备 销方开户银行:示例银行示例支行 银行账号:53050194500000000001 注 开票人 ：开票人甲 下载次数：1",
            "expected_buyer": "示例商业管理有限公司"
        }
    ]
    
    processor = PDFInvoiceProcessor()
    
    print(f"测试 {len(real_invoice_samples)} 个真实发票样本...")
    
    success_count = 0
    for i, sample in enumerate(real_invoice_samples, 1):
        print(f"\n{'='*60}")
        print(f"测试样本 {i}/{len(real_invoice_samples)}: {sample['name']}")
        print('='*60)
        
        # 提取信息
        info = processor._parse_invoice_info(sample["text"])
        
        print(f"提取结果:")
        print(f"  发票号码: {info.invoice_number}")
        print(f"  校验码: {info.check_code}")
        print(f"  购方名称: {info.buyer_name}")
        print(f"  金额: {info.amount}")
        print(f"  发票类型: {info.invoice_type}")
        
        # 验证结果
        expected = sample["expected_buyer"]
        if info.buyer_name == expected:
            print(f"  ✓ 购方名称提取正确: {expected}")
            success_count += 1
        else:
            print(f"  ✗ 购方名称提取错误:")
            print(f"    期望: {expected}")
            print(f"    实际: {info.buyer_name}")
    
    print(f"\n{'='*60}")
    print(f"测试总结: {success_count}/{len(real_invoice_samples)} 个样本提取正确")
    if success_count == len(real_invoice_samples):
        print("🎉 所有测试通过！改进后的提取逻辑工作正常。")
    else:
        print("❌ 部分测试失败！需要进一步优化提取逻辑。")
    print('='*60)


def main():
    """主函数"""
    print("改进后的购买方名称提取逻辑测试")
    print("=" * 50)
    
    test_improved_extraction()


if __name__ == "__main__":
    main()
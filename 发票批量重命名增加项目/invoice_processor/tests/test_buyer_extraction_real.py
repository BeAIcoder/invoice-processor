#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试真实发票中的购方名称提取
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor


def test_buyer_extraction_real():
    """测试真实发票中的购方名称提取"""
    print("测试真实发票中的购方名称提取...")
    
    # 模拟真实发票文本
    real_invoice_samples = [
        {
            "name": "样本1 - 甲某",
            "text": """电子发票（普通发票）
发票号码：25537000000000000001
开票日期：2025年08月06日
共1页 第1页
购 名称：甲某 销 名称：示例商业管理有限公司
买 售
方 方
信 统一社会信用代码/纳税人识别号： 信 统一社会信用代码/纳税人识别号：91330100MA0000000X
息 息
项目名称 规格型号 单 位 数 量 单 价 金 额 税率/征收率 税 额
*企业管理服务*综合管理 0.68 6% 0.04
费
合 计 ¥0.68 ¥0.04
价税合计（大写） 柒角贰分 （小写） ¥0.72
销方开户银行:示例银行示例支行; 银行账号:53050194500000000001;
云南省昆明市西山区西山风景名胜区茶溪;铺位:F02002;品牌:唐菓子
备
注
开票人：开票人甲
下载次数：1""",
            "expected_buyer": "甲某"
        },
        {
            "name": "样本2 - 乙某",
            "text": """电子发票（普通发票）
发票号码：25537000000000000002
开票日期：2025年08月21日
共1页 第1页
购 名称：乙某 销 名称：示例商业管理有限公司
买 售
方 方
信 统一社会信用代码/纳税人识别号： 信 统一社会信用代码/纳税人识别号：91330100MA0000000X
息 息
项目名称 规格型号 单 位 数 量 单 价 金 额 税率/征收率 税 额
*企业管理服务*综合管理 944.03 6% 56.64
费
合 计 ¥944.03 ¥56.64
价税合计（大写） 壹仟圆陆角柒分 （小写） ¥1000.67
销方开户银行:示例银行示例支行; 银行账号:53050194500000000001;
云南省昆明市西山区西山风景名胜区茶溪;铺位:DZ-M04;品牌:老巷子粑粑卷
备
注
开票人：开票人甲
下载次数：1""",
            "expected_buyer": "乙某"
        },
        {
            "name": "样本3 - 丙某",
            "text": """电子发票（普通发票）
发票号码：25537000000000000003
不动产经营租赁服务
开票日期：2025年08月25日
购 名称：丙某 销 名称：示例商业管理有限公司
买 售
方 方
信 统一社会信用代码/纳税人识别号： 信 统一社会信用代码/纳税人识别号：91330100MA0000000X
息 息
项目名称 产权证书/不动产权证号 面积单位 数 量 单 价 金 额 税率/征收率 税 额
*经营租赁*固定租金 云（2021）西山区不动产权 平方米 1 9174.31 9174.31 9% 825.69
第0352993号
合 计 ¥9174.31 ¥825.69
价税合计（大写） 壹万圆整 （小写） ¥10000.00
不动产地址:云南省昆明市西山区西山风景名胜区茶溪;铺位:C01006;品牌:寻甸清真牛肉面; 租赁期起止:2025-04-01 2026-03-3  
1; 跨地（市）标志:否
备
销方开户银行:示例银行示例支行; 银行账号:53050194500000000001;
注
开票人：开票人甲
下载次数：1""",
            "expected_buyer": "丙某"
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
        print("🎉 所有测试通过！改进后的购方名称提取逻辑工作正常。")
    else:
        print("❌ 部分测试失败！需要进一步优化提取逻辑。")
    print('='*60)


def main():
    """主函数"""
    print("真实发票购方名称提取测试")
    print("=" * 50)
    
    test_buyer_extraction_real()


if __name__ == "__main__":
    main()
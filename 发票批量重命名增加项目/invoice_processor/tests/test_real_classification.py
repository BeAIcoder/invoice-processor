#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用真实文本测试金湾和示例北路的分类功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import PDFInvoiceProcessor
from file_handler import FileHandler

def test_real_classification():
    """测试真实的分类功能"""
    print("测试真实的金湾和示例北路分类功能...")
    
    # 创建更真实的测试数据
    test_data = [
        {
            "name": "金湾真实发票",
            "text": """
            增值税电子普通发票
            发票代码：01234567890123456789
            发票号码：239898
            开票日期：2023年05月20日
            校验码：98765432109876543210
            购方信息：
            名称：甲某
            税号：无
            地址、电话：无
            开户行及账号：无
            销方信息：
            名称：示例商业管理有限公司
            税号：913800000001543210
            地址、电话：云南省昆明市西山区西山风景名胜区茶溪
            开户行及账号：中国建设银行昆明官渡支行 53050194500000000002
            商品或服务名称：不动产租赁
            规格型号：半年
            单位：平方米
            数量：100
            单价：300
            金额：30000.00
            税率：0%
            税额：0.00
            价税合计（小写）：30000.00
            价税合计（大写）：叁万元整
            备注：不动产地址:云南省昆明市西山区金湾;铺位:DZ-M15;品牌:烤里脊肉;
            收款人：张三
            复核：李四
            开票人：王五
            销售方：（章）
            """
        },
        {
            "name": "示例北路真实发票",
            "text": """
            增值税电子普通发票
            发票代码：98765432109876543210
            发票号码：239896
            开票日期：2023年05月18日
            校验码：12345678901234567890
            购方信息：
            名称：丁某
            税号：无
            地址、电话：无
            开户行及账号：无
            销方信息：
            名称：示例商业管理有限公司
            税号：913800000001543210
            地址、电话：云南省昆明市五华区示例北路600号
            开户行及账号：中国建设银行昆明官渡支行 53050194500000000002
            商品或服务名称：不动产租赁
            规格型号：一年
            单位：平方米
            数量：50
            单价：500
            金额：25000.00
            税率：0%
            税额：0.00
            价税合计（小写）：25000.00
            价税合计（大写）：贰万伍仟元整
            备注：不动产地址:云南省昆明市五华区示例北路600号;铺位:A3201001;品牌:普洱茶专卖店
            收款人：张三
            复核：李四
            开票人：王五
            销售方：（章）
            """
        }
    ]
    
    # 初始化处理器
    pdf_processor = PDFInvoiceProcessor()
    
    # 创建测试输出目录
    output_dir = "real_test_output"
    os.makedirs(output_dir, exist_ok=True)
    file_handler = FileHandler(output_dir)
    
    classified_results = {}
    
    for data in test_data:
        print(f"\n测试: {data['name']}")
        print("-" * 50)
        
        # 使用PDF处理器解析文本
        info = pdf_processor._parse_invoice_info(data["text"])
        
        print(f"发票号码: {info.invoice_number}")
        print(f"购方名称: {info.buyer_name}")
        print(f"金额: {info.amount}")
        print(f"发票类型: {info.invoice_type}")
        print(f"项目名称: {info.remarks}")
        
        # 按项目分类
        project_name = info.remarks if info.remarks else "未知项目"
        
        if project_name not in classified_results:
            classified_results[project_name] = []
            
        classified_results[project_name].append({
            'file_path': f"test_{data['name']}.pdf",
            'invoice_info': info
        })
    
    print("\n分类结果:")
    print("=" * 60)
    for project_name, files in classified_results.items():
        print(f"项目: {project_name}")
        print(f"  文件数量: {len(files)}")
        for file_info in files:
            info = file_info['invoice_info']
            print(f"    - {info.buyer_name}_{info.amount}_{info.invoice_type}_{info.invoice_number}.pdf")
    
    # 测试创建项目目录和ZIP包
    print("\n创建项目目录和ZIP包:")
    print("=" * 60)
    
    moved_files = {}
    zip_files = []
    
    for project_name, files in classified_results.items():
        # 创建项目文件夹
        project_dir = os.path.join(output_dir, project_name)
        os.makedirs(project_dir, exist_ok=True)
        print(f"创建项目目录: {project_dir}")
        
        moved_files[project_name] = files
        
        # 模拟创建ZIP包
        zip_filename = f"{project_name}.zip"
        zip_filepath = os.path.join(output_dir, zip_filename)
        print(f"创建ZIP包: {zip_filepath}")
        zip_files.append(zip_filepath)
    
    print("\n测试完成!")
    print(f"创建了 {len(classified_results)} 个项目分类")
    print(f"创建了 {len(zip_files)} 个ZIP包")

def main():
    """主函数"""
    print("真实发票的金湾和示例北路分类功能测试")
    print("=" * 60)
    
    test_real_classification()


if __name__ == "__main__":
    main()
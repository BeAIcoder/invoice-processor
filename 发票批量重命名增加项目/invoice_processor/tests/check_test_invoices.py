#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查测试发票中是否包含特定地址
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_test_invoices():
    """检查测试发票"""
    print("检查测试发票中是否包含特定地址...")
    
    # 设置测试目录
    test_dir = r"test_invoices"
    
    # 检查目录是否存在
    if not os.path.exists(test_dir):
        print(f"错误: 目录 {test_dir} 不存在")
        return
    
    # 获取所有PDF文件
    pdf_files = [f for f in os.listdir(test_dir) if f.endswith(".pdf")]
    
    if not pdf_files:
        print("未找到PDF文件")
        return
    
    print(f"将检查 {len(pdf_files)} 个PDF文件...")
    
    rongcheng_found = False
    changyuan_found = False
    
    for i, pdf_file in enumerate(pdf_files[:20], 1):  # 只检查前20个文件
        print(f"检查文件 {i}/{len(pdf_files[:20])}: {pdf_file}")
        
        pdf_path = os.path.join(test_dir, pdf_file)
        
        # 提取PDF文本
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # 检查是否包含特定地址
            if "金湾" in text:
                print(f"  -> 找到包含'金湾'的文件: {pdf_file}")
                rongcheng_found = True
            
            if "示例北路" in text:
                print(f"  -> 找到包含'示例北路'的文件: {pdf_file}")
                changyuan_found = True
                
        except Exception as e:
            print(f"  读取PDF文件时出错: {e}")
    
    print(f"\n检查结果:")
    print(f"包含'金湾'的文件: {'是' if rongcheng_found else '否'}")
    print(f"包含'示例北路'的文件: {'是' if changyuan_found else '否'}")


def main():
    """主函数"""
    print("测试发票地址检查工具")
    print("=" * 50)
    
    check_test_invoices()


if __name__ == "__main__":
    main()
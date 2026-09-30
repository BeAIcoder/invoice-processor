#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试PDF文件
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

def create_test_invoice(filename, invoice_data):
    """
    创建测试发票PDF文件
    
    Args:
        filename: PDF文件名
        invoice_data: 发票数据字典
    """
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # 注册中文字体（如果可用）
    try:
        # 尝试使用系统中文字体
        pdfmetrics.registerFont(TTFont('SimSun', 'SimSun.ttf'))
        c.setFont("SimSun", 12)
    except:
        # 如果无法加载中文字体，使用默认字体
        c.setFont("Helvetica", 12)
    
    # 添加标题
    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, height - 50, "增值税电子发票")
    
    # 添加发票信息
    c.setFont("Helvetica", 12)
    y_position = height - 100
    
    # 发票代码和号码
    c.drawString(50, y_position, f"发票代码：{invoice_data.get('invoice_code', '12345678901234567890')}")
    y_position -= 20
    c.drawString(50, y_position, f"发票号码：{invoice_data.get('invoice_number', '12345678')}")
    y_position -= 20
    c.drawString(50, y_position, f"校验码：{invoice_data.get('check_code', '98765432109876543210')}")
    y_position -= 30
    
    # 购方信息
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, "购方信息：")
    y_position -= 20
    c.setFont("Helvetica", 12)
    c.drawString(70, y_position, f"名称：{invoice_data.get('buyer_name', '测试公司')}")
    y_position -= 20
    c.drawString(70, y_position, f"税号：{invoice_data.get('buyer_tax_id', '912345678901234567')}")
    y_position -= 30
    
    # 销方信息
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, "销方信息：")
    y_position -= 20
    c.setFont("Helvetica", 12)
    c.drawString(70, y_position, f"名称：{invoice_data.get('seller_name', '销售公司')}")
    y_position -= 20
    c.drawString(70, y_position, f"税号：{invoice_data.get('seller_tax_id', '987654321098765432')}")
    y_position -= 30
    
    # 金额信息
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, "金额信息：")
    y_position -= 20
    c.setFont("Helvetica", 12)
    c.drawString(70, y_position, f"金额：{invoice_data.get('amount', '1000.00')}")
    y_position -= 20
    c.drawString(70, y_position, f"税额：{invoice_data.get('tax_amount', '60.00')}")
    y_position -= 20
    c.drawString(70, y_position, f"价税合计：{invoice_data.get('total_amount', '1060.00')}")
    y_position -= 30
    
    # 发票类型
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, f"发票类型：{invoice_data.get('invoice_type', '增值税电子普通发票')}")
    y_position -= 30
    
    # 地址和品牌信息（用于测试分类）
    c.setFont("Helvetica", 12)
    c.drawString(50, y_position, f"销方开户银行:中国建设银行昆明官渡支行; 银行账号:53050194500000000002;")
    y_position -= 20
    c.drawString(50, y_position, f"{invoice_data.get('address_info', '云南省昆明市西山区金湾;铺位:A001;品牌:测试品牌')}")
    y_position -= 20
    c.drawString(50, y_position, "备注")
    y_position -= 20
    c.drawString(50, y_position, "开票人：测试员")
    
    # 保存PDF
    c.save()

def main():
    """主函数"""
    # 创建测试目录
    test_dir = "test_invoices"
    os.makedirs(test_dir, exist_ok=True)
    
    # 测试发票数据1（示例北路）
    invoice1 = {
        "invoice_code": "12345678901234567890",
        "invoice_number": "12345678",
        "check_code": "98765432109876543210",
        "buyer_name": "北京科技有限公司",
        "buyer_tax_id": "912345678901234567",
        "seller_name": "上海电子有限公司",
        "seller_tax_id": "987654321098765432",
        "amount": "5000.00",
        "tax_amount": "300.00",
        "total_amount": "5300.00",
        "invoice_type": "增值税电子普通发票",
        "address_info": "不动产地址:云南省昆明市五华区示例北路600号;铺位:A3201001;品牌:示例品牌公司"
    }
    
    # 测试发票数据2（金湾）
    invoice2 = {
        "invoice_code": "09876543210987654321",
        "invoice_number": "87654321",
        "check_code": "12345678901234567890",
        "buyer_name": "广州贸易有限公司",
        "buyer_tax_id": "123456789012345678",
        "seller_name": "深圳制造有限公司",
        "seller_tax_id": "876543210987654321",
        "amount": "3000.00",
        "tax_amount": "180.00",
        "total_amount": "3180.00",
        "invoice_type": "增值税电子专用发票",
        "address_info": "不动产地址:云南省昆明市西山区金湾;铺位:B001;品牌:金湾品牌店"
    }
    
    # 创建测试发票PDF文件
    create_test_invoice(os.path.join(test_dir, "invoice_changyuan.pdf"), invoice1)
    create_test_invoice(os.path.join(test_dir, "invoice_rongcheng.pdf"), invoice2)
    
    print(f"测试发票已创建在 {test_dir} 目录中")

if __name__ == "__main__":
    main()
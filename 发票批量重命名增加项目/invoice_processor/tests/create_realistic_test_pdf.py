#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建更真实的测试PDF文件，确保文本可被正确提取
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

def create_realistic_test_invoice(filename, invoice_data):
    """
    创建更真实的测试发票PDF文件
    
    Args:
        filename: PDF文件名
        invoice_data: 发票数据字典
    """
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # 设置字体为支持中文的字体
    try:
        # 尝试注册中文字体（需要系统中有相应字体文件）
        # 这里使用默认字体，但在实际应用中可能需要注册中文字体
        c.setFont("Helvetica", 12)
    except:
        # 如果无法注册中文字体，使用默认字体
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
    c.drawString(50, y_position, f"开票日期：{invoice_data.get('invoice_date', '2023年01月01日')}")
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
    c.drawString(70, y_position, f"纳税人识别号：{invoice_data.get('buyer_tax_id', '912345678901234567')}")
    y_position -= 20
    c.drawString(70, y_position, f"地址、电话：{invoice_data.get('buyer_address', '北京市朝阳区xxx')}")
    y_position -= 20
    c.drawString(70, y_position, f"开户行及账号：{invoice_data.get('buyer_bank', '中国银行北京分行 1234567890123456789')}")
    y_position -= 30
    
    # 销方信息
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, "销方信息：")
    y_position -= 20
    c.setFont("Helvetica", 12)
    c.drawString(70, y_position, f"名称：{invoice_data.get('seller_name', '销售公司')}")
    y_position -= 20
    c.drawString(70, y_position, f"纳税人识别号：{invoice_data.get('seller_tax_id', '987654321098765432')}")
    y_position -= 20
    c.drawString(70, y_position, f"地址、电话：{invoice_data.get('seller_address', '上海市浦东新区xxx')}")
    y_position -= 20
    c.drawString(70, y_position, f"开户行及账号：{invoice_data.get('seller_bank', '工商银行上海分行 9876543210987654321')}")
    y_position -= 30
    
    # 商品信息
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, "商品或服务名称")
    c.drawString(300, y_position, "金额")
    y_position -= 20
    c.setFont("Helvetica", 12)
    c.drawString(50, y_position, f"{invoice_data.get('item_name', '软件服务费')}")
    c.drawString(300, y_position, f"{invoice_data.get('amount', '1000.00')}")
    y_position -= 30
    
    # 金额信息
    c.drawString(50, y_position, f"价税合计：{invoice_data.get('total_amount', '1060.00')}")
    y_position -= 20
    c.drawString(50, y_position, f"价税合计（大写）：{invoice_data.get('total_amount_cn', '壹仟零陆拾元整')}")
    y_position -= 30
    
    # 发票类型
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, f"发票类型：{invoice_data.get('invoice_type', '增值税电子普通发票')}")
    y_position -= 30
    
    # 保存PDF
    c.save()

def main():
    """主函数"""
    # 创建测试目录
    test_dir = "test_invoices"
    os.makedirs(test_dir, exist_ok=True)
    
    # 测试发票数据1
    invoice1 = {
        "invoice_code": "12345678901234567890",
        "invoice_number": "12345678",
        "invoice_date": "2023年01月01日",
        "check_code": "98765432109876543210",
        "buyer_name": "北京科技有限公司",
        "buyer_tax_id": "912345678901234567",
        "buyer_address": "北京市朝阳区xxx",
        "buyer_bank": "中国银行北京分行 1234567890123456789",
        "seller_name": "上海电子有限公司",
        "seller_tax_id": "987654321098765432",
        "seller_address": "上海市浦东新区xxx",
        "seller_bank": "工商银行上海分行 9876543210987654321",
        "item_name": "软件服务费",
        "amount": "1000.00",
        "total_amount": "1060.00",
        "total_amount_cn": "壹仟零陆拾元整",
        "invoice_type": "增值税电子普通发票"
    }
    
    # 测试发票数据2
    invoice2 = {
        "invoice_code": "09876543210987654321",
        "invoice_number": "87654321",
        "invoice_date": "2023年05月15日",
        "check_code": "12345678901234567890",
        "buyer_name": "广州贸易有限公司",
        "buyer_tax_id": "123456789012345678",
        "buyer_address": "广州市天河区xxx",
        "buyer_bank": "建设银行广州分行 1111111111111111111",
        "seller_name": "深圳制造有限公司",
        "seller_tax_id": "876543210987654321",
        "seller_address": "深圳市南山区xxx",
        "seller_bank": "农业银行深圳分行 2222222222222222222",
        "item_name": "设备款",
        "amount": "5000.00",
        "total_amount": "5300.00",
        "total_amount_cn": "伍仟叁佰元整",
        "invoice_type": "增值税电子专用发票"
    }
    
    # 创建测试发票PDF文件
    create_realistic_test_invoice(os.path.join(test_dir, "invoice1_realistic.pdf"), invoice1)
    create_realistic_test_invoice(os.path.join(test_dir, "invoice2_realistic.pdf"), invoice2)
    
    print(f"更真实的测试发票已创建在 {test_dir} 目录中")

if __name__ == "__main__":
    # 首先安装reportlab
    try:
        import reportlab
    except ImportError:
        print("请先安装reportlab库：pip install reportlab")
        exit(1)
    
    main()
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI集成测试脚本
测试完整的发票处理流程，包括GUI界面功能
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading


class TestInvoiceProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("数电发票PDF处理工具 - 测试版")
        self.root.geometry("600x400")
        
        # 添加项目路径到Python路径
        project_path = os.path.dirname(os.path.abspath(__file__))
        if project_path not in sys.path:
            sys.path.append(project_path)
        
        # 导入处理模块
        try:
            from pdf_processor import PDFInvoiceProcessor
            from file_handler import FileHandler
            from excel_generator import ExcelGenerator
            self.PDFInvoiceProcessor = PDFInvoiceProcessor
            self.FileHandler = FileHandler
            self.ExcelGenerator = ExcelGenerator
            self.modules_available = True
        except ImportError as e:
            print(f"导入模块失败: {e}")
            self.modules_available = False
        
        # 创建菜单栏
        self.create_menu()
        
        # 创建主界面
        self.create_widgets()
        
        # 存储选择的路径
        self.input_path = ""
        self.output_path = ""

    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="选择待处理文件/文件夹", command=self.select_input)
        file_menu.add_command(label="选择导出目录", command=self.select_output)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 处理菜单
        process_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="处理", menu=process_menu)
        process_menu.add_command(label="开始归类处理", command=self.start_processing)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)

    def create_widgets(self):
        """创建主界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 输入路径选择
        ttk.Label(main_frame, text="待处理文件/文件夹:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_entry = ttk.Entry(main_frame, width=50)
        self.input_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(main_frame, text="浏览", command=self.select_input).grid(row=0, column=2, padx=5, pady=5)
        
        # 输出路径选择
        ttk.Label(main_frame, text="导出目录:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_entry = ttk.Entry(main_frame, width=50)
        self.output_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(main_frame, text="浏览", command=self.select_output).grid(row=1, column=2, padx=5, pady=5)
        
        # 处理按钮
        self.process_button = ttk.Button(main_frame, text="开始处理", command=self.start_processing)
        self.process_button.grid(row=2, column=1, pady=20)
        
        # 进度条
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # 状态标签
        self.status_label = ttk.Label(main_frame, text="就绪")
        self.status_label.grid(row=4, column=0, columnspan=3, pady=5)
        
        # 日志文本框
        self.log_text = tk.Text(main_frame, height=10, width=70)
        self.log_text.grid(row=5, column=0, columnspan=3, pady=10)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.log_text.yview)
        scrollbar.grid(row=5, column=3, sticky=(tk.N, tk.S))
        self.log_text.configure(yscrollcommand=scrollbar.set)

    def select_input(self):
        """选择待处理的文件或文件夹"""
        # 创建一个选择对话框，可以选择文件或文件夹
        choice = messagebox.askquestion("选择类型", "选择文件还是文件夹？\n'是'选择文件，'否'选择文件夹")
        
        if choice == 'yes':
            # 选择文件
            file_path = filedialog.askopenfilename(
                title="选择PDF文件",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
            )
            if file_path:
                self.input_path = file_path
                self.input_entry.delete(0, tk.END)
                self.input_entry.insert(0, file_path)
                self.log_message(f"已选择文件: {file_path}")
        else:
            # 选择文件夹
            folder_path = filedialog.askdirectory(title="选择包含PDF文件的文件夹")
            if folder_path:
                self.input_path = folder_path
                self.input_entry.delete(0, tk.END)
                self.input_entry.insert(0, folder_path)
                self.log_message(f"已选择文件夹: {folder_path}")

    def select_output(self):
        """选择导出目录"""
        folder_path = filedialog.askdirectory(title="选择导出目录")
        if folder_path:
            self.output_path = folder_path
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder_path)
            self.log_message(f"已选择导出目录: {folder_path}")

    def start_processing(self):
        """开始处理"""
        if not self.input_path or not self.output_path:
            messagebox.showwarning("警告", "请先选择待处理文件/文件夹和导出目录！")
            return
            
        if not self.modules_available:
            messagebox.showerror("错误", "缺少必要的处理模块，请检查程序完整性！")
            return
            
        # 在新线程中执行处理，避免界面冻结
        self.process_button.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="处理中...")
        
        process_thread = threading.Thread(target=self.process_invoices)
        process_thread.start()

    def process_invoices(self):
        """处理发票的核心逻辑"""
        try:
            self.log_message("开始处理发票...")
            self.log_message(f"输入路径: {self.input_path}")
            self.log_message(f"输出路径: {self.output_path}")
            
            # 初始化处理模块
            pdf_processor = self.PDFInvoiceProcessor()
            file_handler = self.FileHandler(self.output_path)
            excel_generator = self.ExcelGenerator(self.output_path)
            
            # 1. 获取所有PDF文件
            self.log_message("正在扫描PDF文件...")
            pdf_files = pdf_processor.get_all_pdfs(self.input_path)
            self.log_message(f"找到 {len(pdf_files)} 个PDF文件")
            
            if not pdf_files:
                self.log_message("未找到PDF文件，处理结束")
                self.root.after(0, self.process_complete)
                return
            
            # 2. 提取发票信息
            self.log_message("正在提取发票信息...")
            invoice_infos = []
            success_count = 0
            failure_count = 0
            
            for i, pdf_file in enumerate(pdf_files):
                self.log_message(f"处理文件 {i+1}/{len(pdf_files)}: {os.path.basename(pdf_file)}")
                info = pdf_processor.extract_info_from_pdf(pdf_file)
                if info is None:
                    # 创建默认信息
                    from pdf_processor import InvoiceInfo
                    info = InvoiceInfo()
                    info.invoice_number = "未知"
                    info.buyer_name = "未知公司"
                    info.amount = "0.00"
                    info.invoice_type = "未知"
                    info.invoice_date = ""
                    failure_count += 1
                else:
                    success_count += 1
                # 记录提取的信息
                self.log_message(f"  提取信息 - 发票号码: {info.invoice_number}, 购方名称: {info.buyer_name}, 金额: {info.amount}, 日期: {info.invoice_date}")
                invoice_infos.append(info)
            
            self.log_message(f"信息提取完成: 成功 {success_count} 个, 失败 {failure_count} 个")
            
            # 3. 分类发票
            self.log_message("正在分类发票...")
            classified_files = file_handler.classify_invoices(pdf_files, invoice_infos)
            self.log_message(f"分类完成，共 {len(classified_files)} 个项目")
            
            # 显示分类结果
            for project_name, files in classified_files.items():
                self.log_message(f"  项目: {project_name} ({len(files)} 个文件)")
            
            # 4. 移动文件到项目目录并重命名
            self.log_message("正在移动和重命名文件...")
            moved_files = file_handler.move_files_to_project_dirs(classified_files)
            
            # 5. 生成Excel清单
            self.log_message("正在生成Excel清单...")
            detail_list_path = excel_generator.generate_invoice_list(moved_files)
            summary_list_path = excel_generator.generate_summary_list(moved_files)
            
            if detail_list_path:
                self.log_message(f"详细清单已生成: {detail_list_path}")
            if summary_list_path:
                self.log_message(f"汇总清单已生成: {summary_list_path}")
            
            # 6. 创建ZIP包
            self.log_message("正在创建ZIP压缩包...")
            zip_files = file_handler.create_zip_packages(moved_files)
            for zip_file in zip_files:
                self.log_message(f"ZIP包已创建: {zip_file}")
            
            self.log_message("所有处理完成！")
            self.log_message(f"处理结果: 成功转换 {success_count} 个文件, 失败 {failure_count} 个文件")
            
            # 更新UI
            self.root.after(0, self.process_complete)
        except Exception as e:
            self.log_message(f"处理出错: {str(e)}")
            import traceback
            traceback.print_exc()
            self.root.after(0, self.process_complete)

    def process_complete(self):
        """处理完成后的回调"""
        self.progress.stop()
        self.process_button.config(state='normal')
        self.status_label.config(text="就绪")
        messagebox.showinfo("完成", "发票处理完成！")

    def log_message(self, message):
        """添加日志消息"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()

    def show_about(self):
        """显示关于信息"""
        messagebox.showinfo("关于", "数电发票PDF处理工具 v1.0\n\n功能：\n1. 自动提取发票信息\n2. 重命名文件\n3. 按项目分类\n4. 生成清单\n5. 打包为ZIP")


def main():
    root = tk.Tk()
    app = TestInvoiceProcessorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
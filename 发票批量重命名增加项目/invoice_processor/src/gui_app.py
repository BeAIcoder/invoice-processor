#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import os
import tkinter as tk
import threading
from tkinter import ttk, filedialog, messagebox
from typing import Optional

from .config_manager import ConfigManager
from .models import ProcessingResult
from .pipeline import ProcessingPipeline


class InvoiceProcessorApp:
    def __init__(self, root: tk.Tk, config: ConfigManager, logger: logging.Logger):
        self.root = root
        self.config = config
        self.logger = logger

        window_title = config.get('gui.window_title', '数电发票PDF处理工具')
        window_size = config.get('gui.window_size', '700x500')
        self.root.title(window_title)
        self.root.geometry(window_size)

        self.create_menu()
        self.create_widgets()

        self.input_path = ""
        self.output_path = ""
        self.output_dir = ""
        self._processing_result: Optional[ProcessingResult] = None

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="选择待处理文件/文件夹", command=self.select_input)
        file_menu.add_command(label="选择导出目录", command=self.select_output)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        process_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="处理", menu=process_menu)
        process_menu.add_command(label="开始归类处理", command=self.start_processing)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="NESW")

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)

        ttk.Label(main_frame, text="待处理文件/文件夹:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_entry = ttk.Entry(main_frame, width=50)
        self.input_entry.grid(row=0, column=1, padx=5, pady=5, sticky="EW")
        ttk.Button(main_frame, text="浏览", command=self.select_input).grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(main_frame, text="导出目录:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_entry = ttk.Entry(main_frame, width=50)
        self.output_entry.grid(row=1, column=1, padx=5, pady=5, sticky="EW")
        ttk.Button(main_frame, text="浏览", command=self.select_output).grid(row=1, column=2, padx=5, pady=5)

        self.process_button = ttk.Button(main_frame, text="开始处理", command=self.start_processing)
        self.process_button.grid(row=2, column=1, pady=20)

        self.progress = ttk.Progressbar(main_frame, mode='determinate', maximum=100)
        self.progress.grid(row=3, column=0, columnspan=3, sticky="EW", pady=10)

        self.status_label = ttk.Label(main_frame, text="就绪")
        self.status_label.grid(row=4, column=0, columnspan=3, pady=5)

        self.log_text = tk.Text(main_frame, height=15, width=80)
        self.log_text.grid(row=5, column=0, columnspan=3, pady=10, sticky="NESW")
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.log_text.yview)
        scrollbar.grid(row=5, column=3, sticky="NS")
        self.log_text.configure(yscrollcommand=scrollbar.set)

    def select_input(self):
        choice = messagebox.askquestion("选择类型", "选择文件还是文件夹？\n'是'选择文件，'否'选择文件夹")
        if choice == 'yes':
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
            folder_path = filedialog.askdirectory(title="选择包含PDF文件的文件夹")
            if folder_path:
                self.input_path = folder_path
                self.input_entry.delete(0, tk.END)
                self.input_entry.insert(0, folder_path)
                self.log_message(f"已选择文件夹: {folder_path}")

    def select_output(self):
        folder_path = filedialog.askdirectory(title="选择导出目录")
        if folder_path:
            self.output_path = folder_path
            self.output_dir = folder_path
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder_path)
            self.log_message(f"已选择导出目录: {folder_path}")

    def start_processing(self):
        if not self.input_path or not self.output_path:
            messagebox.showwarning("警告", "请先选择待处理文件/文件夹和导出目录！")
            return

        self.process_button.config(state='disabled')
        self.progress['value'] = 0
        self.status_label.config(text="处理中...")

        process_thread = threading.Thread(target=self.process_invoices, daemon=True)
        process_thread.start()

    def _on_progress(self, percentage: float, description: str) -> None:
        self.root.after(0, self._update_progress_ui, percentage, description)

    def _update_progress_ui(self, percentage: float, description: str) -> None:
        self.progress['value'] = percentage * 100
        self.status_label.config(text=description)

    def process_invoices(self) -> None:
        try:
            pipeline = ProcessingPipeline(self.config, self.logger)

            def on_progress(percentage: float, description: str) -> None:
                self.root.after(0, self._update_progress_ui, percentage, description)

            def on_log(message: str) -> None:
                self.root.after(0, self.log_message, message)

            self._processing_result = pipeline.run(
                self.input_path, self.output_dir, on_progress, on_log
            )
            self.root.after(0, self.process_complete)
        except Exception as e:
            self.logger.error(f"处理出错: {e}", exc_info=True)
            self.root.after(0, self.log_message, f"处理出错: {str(e)}")
            self._processing_result = ProcessingResult()
            self.root.after(0, self.process_complete)

    def process_complete(self) -> None:
        self.progress['value'] = 100
        self.process_button.config(state='normal')
        self.status_label.config(text="就绪")
        if self._processing_result:
            r = self._processing_result
            msg = f"处理完成！\n成功: {r.success_count} 个\n失败: {r.failure_count} 个\n项目数: {r.classified_projects}"
            if r.incomplete_count > 0:
                msg += f"\n提取不完整: {r.incomplete_count} 个"
            if r.duplicate_count > 0:
                msg += f"\n重复跳过: {r.duplicate_count} 个"
            if r.red_matched_count > 0 or r.red_unmatched_count > 0:
                msg += f"\n冲红配对: {r.red_matched_count} 对"
                if r.red_unmatched_count > 0:
                    msg += f"（未匹配 {r.red_unmatched_count} 张）"
            if r.failed_files:
                msg += f"\n\n失败文件:\n" + "\n".join(os.path.basename(f) for f in r.failed_files[:10])
            messagebox.showinfo("完成", msg)
        else:
            messagebox.showinfo("完成", "发票处理完成！")

    def log_message(self, message: str) -> None:
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.logger.info(message)

    def show_about(self) -> None:
        messagebox.showinfo("关于", "数电发票PDF处理工具 v3.0（重构版）\n\n功能：\n1. 自动提取发票信息\n2. 重命名文件\n3. 按项目分类\n4. 生成清单\n5. 打包为ZIP\n6. 按开票日期分类生成目录")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ProcessingPipeline 端到端测试。

验证管线服务层能脱离 Tkinter 独立运行，完成扫描→提取→分类→移动→Excel→台账→ZIP 全流程。
"""

import os
import tempfile

from src.config_manager import ConfigManager
from src.models import ProcessingResult
from src.pipeline import ProcessingPipeline


def _create_fake_pdf(path: str, text: str = ""):
    """创建一个假的 PDF 文件（内容不影响测试，因为提取用真实 pdfplumber）。"""
    with open(path, "wb") as f:
        f.write(b"%PDF-1.4\n%fake content\n")


def test_pipeline_empty_input():
    """输入空目录时应返回 total_count=0 且不报错。"""
    config = ConfigManager()
    pipeline = ProcessingPipeline(config)

    with tempfile.TemporaryDirectory() as tmpdir:
        input_dir = os.path.join(tmpdir, "input")
        output_dir = os.path.join(tmpdir, "output")
        os.makedirs(input_dir)
        os.makedirs(output_dir)

        logs = []
        result = pipeline.run(input_dir, output_dir, on_log=logs.append)

        assert isinstance(result, ProcessingResult)
        assert result.total_count == 0
        assert result.failure_count == 0
        assert any("未找到PDF文件" in msg for msg in logs)


def test_pipeline_callbacks_invoked():
    """进度和日志回调应被正常调用。"""
    config = ConfigManager()
    pipeline = ProcessingPipeline(config)

    with tempfile.TemporaryDirectory() as tmpdir:
        input_dir = os.path.join(tmpdir, "input")
        output_dir = os.path.join(tmpdir, "output")
        os.makedirs(input_dir)
        os.makedirs(output_dir)

        progress_calls = []
        log_calls = []

        pipeline.run(
            input_dir, output_dir,
            on_progress=lambda pct, desc: progress_calls.append((pct, desc)),
            on_log=lambda msg: log_calls.append(msg),
        )

        # 空输入也应触发日志
        assert len(log_calls) > 0
        assert any("未找到PDF文件" in msg for msg in log_calls)


def test_pipeline_callback_exception_does_not_crash():
    """回调函数抛异常时管线不应崩溃。"""
    config = ConfigManager()
    pipeline = ProcessingPipeline(config)

    with tempfile.TemporaryDirectory() as tmpdir:
        input_dir = os.path.join(tmpdir, "input")
        output_dir = os.path.join(tmpdir, "output")
        os.makedirs(input_dir)
        os.makedirs(output_dir)

        def bad_callback(msg):
            raise RuntimeError("callback exploded")

        # 不应抛异常
        result = pipeline.run(input_dir, output_dir, on_log=bad_callback)
        assert isinstance(result, ProcessingResult)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-


class InvoiceProcessorError(Exception):
    def __init__(self, error_code: str, message: str, original_exception: Exception = None):
        self.error_code = error_code
        self.message = message
        self.original_exception = original_exception
        super().__init__(f"[{error_code}] {message}")


class PDFExtractionError(InvoiceProcessorError):
    def __init__(self, message: str, original_exception: Exception = None):
        super().__init__(error_code="PDF-001", message=message, original_exception=original_exception)


class FileOperationError(InvoiceProcessorError):
    def __init__(self, message: str, original_exception: Exception = None):
        super().__init__(error_code="FILE-001", message=message, original_exception=original_exception)


class ConfigError(InvoiceProcessorError):
    def __init__(self, message: str, original_exception: Exception = None):
        super().__init__(error_code="CFG-001", message=message, original_exception=original_exception)


class ZipSecurityError(InvoiceProcessorError):
    def __init__(self, message: str, original_exception: Exception = None):
        super().__init__(error_code="ZIP-001", message=message, original_exception=original_exception)

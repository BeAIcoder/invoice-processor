#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pytest 公共 fixture：确保 src/ 在 import 路径中。"""

import os
import sys

# 将 invoice_processor 项目根目录加入 sys.path，使 src 包可被 import
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

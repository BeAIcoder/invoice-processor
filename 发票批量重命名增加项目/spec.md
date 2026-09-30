# SPEC: 数电发票PDF处理工具 v3.1

> 版本: 3.1 | 更新: 2026-08-15（文档体系重建） | 入口: invoice_processor/
> 说明: 项目根目录 README.md / 使用说明.txt 为 v3.0 旧版（无冲红），**以本文档为准**

## 1. 概述

数电发票 PDF 全链路处理工具：从 PDF 提取发票信息 → 按"购方+品牌+金额+类型"重命名 → 按项目+开票日期分类归档 → 生成 Excel 清单/台账 → 按项目打包 ZIP；支持冲红发票识别与配票、重复发票去重、提取完整性标记。

## 2. 模块结构（invoice_processor/src/）

| 模块 | 职责 |
|------|------|
| `pdf_processor.py` | PDF 文本提取（pdfplumber）+ 正则字段解析 |
| `invoice_processor.py` | 主流程编排：重命名/分类/清单/打包/冲红/去重 |
| `config_manager.py` | config.yaml 加载与默认值合并 |
| `main.py` | GUI 入口（tkinter） |
| `build_exe.py` | PyInstaller 打包脚本 |

## 3. 处理流程

```
1. 选择输入目录（PDF）与导出目录
2. 逐 PDF：提取字段 → 完整性标记 → 去重键检查 → 冲红识别
3. 重命名: {购方}{品牌}{金额去逗号}{专票|普票}.pdf（重名自动加 _1/_2）
4. 分类: 按项目（备注/地址/品牌/购方推导）→ 输出目录\{年月+项目名}\
5. 冲红: 进 冲红发票\，配对成功的原票移入 被冲红发票\
6. 清单: 每项目 发票清单.xlsx + 根目录 发票汇总清单.xlsx + 每项目 {项目}_台账.xlsx
7. 打包: 每项目 {项目}.zip（PDF+清单+台账，POSIX 分隔符，路径穿越校验）
```

## 4. 运行方式

| 方式 | 命令 |
|------|------|
| exe | 双击 `invoice_processor/dist/发票处理工具-重构版.exe`（免 Python） |
| 源码 GUI | `python invoice_processor/main.py` |
| 打包 | `python build_exe.py`（onefile+windowed，含 config.yaml/README 打包） |

## 5. 配置（config.yaml，exe 同目录可改）

- `address_keywords`（茶溪/商业街/广场等 9 个）、`address_force_mapping`（示例路→金湾）
- `remarks_category_rules`（活动/场地→场地服务费）
- `file_operation.mode`（copy 复制保留原件 / move 移动）
- `filename` 长度上限（购方15/品牌10/总长100，超长截断到8）
- `defaults`（未知公司/未知项目/0.00/未知）、`logging`
- 配置缺失自动合并内置默认值

## 6. 依赖

`pdfplumber>=0.7.0`、`openpyxl>=3.0.0`、`PyYAML>=6.0`（开发：pytest、pyinstaller；测试 55+ 用例）

## 7. 限制

- 仅支持**文本型**数电发票 PDF（扫描件无法提取）
- 字段提取依赖正则与版式（购方名称依赖"购…名称…销"上下文）
- 冲红配对要求购方完全相同 + 金额绝对值精确相等

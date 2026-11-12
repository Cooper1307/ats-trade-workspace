# 工具链环境说明

> 换台机器怎么把这套脚本跑起来。2026-11-12 实测，不猜。

## 现在这台机器

- Windows + PowerShell 5.1
- Python **3.13.5**（`python --version` 可复验）
- Git CLI，中文路径命令一律加 `-c core.quotepath=false`
- 第三方库装在全局 site-packages，`python -m pip list` 能查到版本

**注意**：现有的全局 Python 在 C 盘，是历史遗留。按工作区规矩，**今后新建项目、虚拟环境、依赖缓存一律放 `D:\MyData\installations\`**，不往 C 盘写大文件。若某个安装器强制装 C 盘，提前说明，并把数据目录用目录联接（`mklink /J`）挪到 D 盘。

## 换台机器的步骤

```powershell
cd d:\MyData\projects\01-活跃项目\07_外贸业务
python -m pip install -r tools/requirements.txt
python -m pip check
python -X utf8 tools/ux_verify.py
```

三条都过就算装好了。最后一条是十项自检，会告诉你还差什么。

## 命令怎么敲

一律从工作区根目录跑，加 `-X utf8`（Windows 默认编码不是 UTF-8，中文路径会乱）：

```powershell
python -X utf8 tools/ux_verify.py
python -X utf8 tools/folder_budget.py --check
python -X utf8 -m unittest discover tools/tests
```

两个老坑：

1. **别把带引号的 Python 代码直接塞进 PowerShell 命令行**，引号会被吃掉。写成脚本文件再跑。
2. **别把 `--json` 的输出跨管道喂给 `json.load`**，PowerShell 管道会带 BOM。改成 `import` 工具函数，或先写到临时文件。

## 依赖分组（不用一次全装）

| 组 | 装哪些 | 什么时候需要 |
|---|---|---|
| 只跑检查 | 不用装，标准库就够 | 日常自检、查引用、查漏存、记账、件数快照 |
| 图片线 | Pillow / numpy / opencv-python-headless | 生成主图、详情图、抠图、尺寸标注 |
| 表格单据线 | openpyxl / xlrd / xlwt / xlutils / olefile | PI、报价表、发票审计、xlsx 改写 |
| 文档 PDF 线 | reportlab / PyMuPDF / python-docx | 手册、说明书、规格页、PDF 抽字 |
| 图纸线 | ezdxf | DXF/DWG 提取与渲染 |
| 抓取线 | requests | 网页素材与后台草稿抓取 |

只想跑检查的话，`requirements.txt` 可以完全不装。

## 已知缺口

- `scrapling`：`tools/05_图片视频/source_1106_dir12.py` 等 6 处引用，**本机没装**。这几个抓取脚本现在跑不起来，要用时单独装，清单里已注释说明。
- `opencv-python-headless` 提供 `cv2`。别写成 `opencv-python`，两个包同时装会抢命名空间。
- `PyMuPDF` 同时提供 `fitz` 和 `pymupdf` 两种 import 写法，装一个就够。

## 测试

```powershell
python -X utf8 -m unittest discover tools/tests -v
```

标准库 `unittest`，不需要 pytest。测试只做只读检查和内存模拟，不改任何业务文件。

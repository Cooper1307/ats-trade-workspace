---
name: ATS_Service_Scope_Manual_英文外发手册
overview: 将 `09_阿里后台AI知识库/外传版本/` 下的两份英文外传文档（Product Catalog EN + Company Profile EN）合并为一份对外英文《ATS Service Scope Manual》，加入 ATS Logo、公司介绍章节、页眉页脚与署名底层信息；输出受控 docx 并用可复用工具转 PDF，PDF 以 owner 密码 atstrading8888 锁死编辑/复制/注解权限（可自由打开阅读），防客户篡改与绕过我方。
todos:
  - id: inspect-and-logo
    content: 读取两份源 docx 结构并提取 ATS Logo，确认 python-docx/pypdf/LibreOffice 可用性
    status: completed
  - id: build-merge-script
    content: 新建 build_service_scope_manual.py：合并两 docx、加封面/公司介绍/页眉页脚署名/只读保护
    status: completed
    dependencies:
      - inspect-and-logo
  - id: build-converter
    content: 新建 tools/docx_to_pdf.py 可复用转换工具（LibreOffice 优先，含 --lock 权限锁 atstrading8888）
    status: completed
    dependencies:
      - inspect-and-logo
  - id: run-pipeline
    content: 运行流水线，输出 docx+PDF 至 10_对外交付/ATS_Service_Scope_Manual_20261109/
    status: completed
    dependencies:
      - build-merge-script
      - build-converter
  - id: qa-gates
    content: 用 [skill:supplier-anonymity-guard][skill:enterprise-entity-guard][skill:bilingual-delivery-guard] 做外发前门禁与中文审校
    status: completed
    dependencies:
      - run-pipeline
---

## 用户需求

将 `09_阿里后台AI知识库/外传版本/` 下两份英文外传文档合并为一份面向外部客户的英文《ATS Service Scope Manual》，并做受控外发处理。

## 产品概述

产出一份可直接对外发布的英文服务范围手册（docx + 受控 PDF），含 ATS Logo 封面、公司介绍章节、统一页眉页脚与署名底层信息；PDF 不设置打开密码但用 owner 密码 `atstrading8888` 锁死修改/复制/注解权限（保留打印），确保客户无法篡改、需求回流我方。

## 核心功能

- 合并 `ATS_Product_Catalog_EN` 与 `ATS_Company_Profile_EN`（v2 20261104）两份英文 docx 为单一文档。
- 新增封面页（ATS Logo）+「Company Introduction」章节；Logo 优先从现有 ATS 外传 docx 的 media/页眉提取。
- 统一页眉页脚与署名底层信息：公司法定名 `ATS INTERNATIONAL TRADING`、唯一对外联系人 Cooper Chen / `cooper.c@atstrading.cn` / `+86 152 8265 1307`，严禁出现 Max/连董等其他人员信息，严禁出现任何上游供应商/工厂信息。
- 视觉风格：浅底 + 单一品牌蓝 #132442，Logo 原色不抢眼，禁用渐变/斜纹/彩色图标/emoji。
- 通过可复用工具转 PDF，并施加权限控制（owner 密码 atstrading8888，拒绝 modify/copy/annotate，允许 print）。
- 成品落盘 `10_对外交付/ATS_Service_Scope_Manual_20261109/`，旧版不删。

## 技术栈

- 语言/运行：Python 3（工作区既有），依赖 `python-docx`（docx 读写合并）、`pypdf`（PDF 权限锁定）；转换引擎优先 LibreOffice headless（`soffice --headless --convert-to pdf`），回退 Windows Word COM（docx2pdf）。
- 若依赖缺失：用 `pip` 安装到本机 Python 环境（不落 C 盘大文件，遵守安装路径守卫）。

## 实现方案

1. **合并策略**：用 `python-docx` 以 docx A（Company Profile EN）为骨架，将 docx B（Product Catalog EN）的正文块（paragraph / table）连同其图片关系和样式逐段 copy 追加；因两份同源模板，样式名冲突风险低，需处理重复样式名（复制时重命名 style 或复用同名 style）。
2. **结构编排**：封面页（Logo 图片 + 标题 ATS Service Scope Manual + 公司名）→ Company Introduction 章节（取 Profile 的公司介绍部分）→ Product Catalog 章节（取 Catalog 主体）→ 统一页眉（Logo 小图 + 公司名）、页脚（Cooper 联系方式 + 页码 + 文档密级/版权声明）。
3. **权限与防篡改**：

- docx 侧：写 `w:settings/documentProtection` 设 `enforcement=1`、`edit="readOnly"` 限制编辑（不堵打开，符合“可自由打开”）。
- PDF 侧：转换后用 `pypdf` 设 `owner_password="atstrading8888"`、`user_password=""`、`permissions` 拒绝 modify/copy/annotate、允许 print，写回 PDF。

4. **可复用工具**：新建 `tools/docx_to_pdf.py`，CLI 形如 `python docx_to_pdf.py <in.docx> <out.pdf> [--lock]`，`--lock` 时自动跑 pypdf 权限锁；转换引擎自动探测 LibreOffice，缺失则回退 Word COM。该工具对后续任意 ATS 外发件通用。

## 实现要点

- **Logo 提取**：先用脚本解包源 docx（`zipfile` 读 `word/media/*`），优先取 Company Profile 封面页眉的 logo 图；若两份均无合适图，向用户索取 Logo 文件路径（执行时落地），不臆造。
- **性能**：docx 合并为线性 O(块数) 复制；PDF 权限锁为整文档一次性重写，开销极小；LibreOffice 转换单次进程调用。
- **防回归/隔离**：页眉页脚与署名严格只用 ATS 自有信息，复用 `supplier-anonymity-guard` 与 `enterprise-entity-guard` 门禁逐字段核对，杜绝上游厂名/厂址/联系方式外泄。

## 架构设计

```mermaid
flowchart LR
    A[Profile EN docx] --> M[build_service_scope_manual.py]
    B[Catalog EN docx] --> M
    L[ATS Logo 图] --> M
    M --> D[ATS_Service_Scope_Manual.docx 受控源]
    D --> T[tools/docx_to_pdf.py LibreOffice]
    T --> P[ATS_Service_Scope_Manual.pdf]
    P --> K[pypdf --lock owner=atstrading8888 锁权限]
    K --> O[10_对外交付/ATS_Service_Scope_Manual_20261109/]
```

## 目录结构

```
09_阿里后台AI知识库/外传版本/
├── ATS_Company_Profile_EN_外传版本_v2_20261104.docx   # [READ] 源2：公司简介，含 Logo 候选与介绍文案
└── ATS_Product_Catalog_EN_外传版本_v2_20261104.docx   # [READ] 源1：产品目录主体
tools/
├── docx_to_pdf.py                                     # [NEW] 可复用 docx→PDF 工具（LibreOffice+回退COM），含 --lock 权限锁
└── build_service_scope_manual.py                      # [NEW] 合并/排版/加 Logo/页眉页脚/设 docx 保护，并调用 docx_to_pdf
10_对外交付/
└── ATS_Service_Scope_Manual_20261109/                 # [NEW] 交付目录
    ├── ATS_Service_Scope_Manual.docx                  # [NEW] 受控 docx 源
    ├── ATS_Service_Scope_Manual.pdf                   # [NEW] 受控 PDF（owner 密码锁编辑/复制/注解）
    └── _assets/ats_logo.png                           # [NEW] 提取/指定的 ATS Logo
```

## 关键代码结构

- `docx_to_pdf.py` 接口（CLI）：
`python docx_to_pdf.py <input.docx> <output.pdf> [--lock] [--owner-pwd atstrading8888]`
内部：`convert_via_libreoffice()` → 探测 `soffice`；失败 `convert_via_word_com()`；`lock_pdf()` 用 pypdf 设 permissions。
- `build_service_scope_manual.py` 关键函数：
`extract_logo(src_docx, out_png)`、`merge_docs(profile, catalog, logo)`、`add_cover_and_header_footer(doc, logo)`、`set_readonly_protection(doc)`、`main()` 串联并调用 `docx_to_pdf.py --lock`。

## Agent Extensions

### Skill

- **file-first-deliverable-guard**
- Purpose: 确保手册 docx/PDF 物理落盘到 `10_对外交付/` 指定目录并以文件交付，而非仅聊天输出。
- Expected outcome: 两份成品文件与 Logo 资产均落盘，交付可核验。
- **supplier-anonymity-guard**
- Purpose: 交付前逐字段核对页眉页脚/署名/正文，确保不出现任何上游供应商厂名、厂址、联系方式或“our supplier/factory”类措辞。
- Expected outcome: 外发件零上游信息泄漏，满足隔离红线。
- **enterprise-entity-guard**
- Purpose: 核验文档抬头、署名与公司法定主体为 `ATS INTERNATIONAL TRADING`，联系方式仅 Cooper 对外信息。
- Expected outcome: 主体与联系方式 100% 正确，无残留拼音实体名或其他人员信息。
- **bilingual-delivery-guard**
- Purpose: 对合并后英文手册的关键章节与页眉页脚提供内部中文对照译文，便于团队审核边界与承诺。
- Expected outcome: 英文交付物附精确中文译文，内部可审。
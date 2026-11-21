# -*- coding: utf-8 -*-
r"""按 ai-studio-handoff 规范，为每个商品目录各打 1 个 Google AI Studio 审校优化 zip 包。

格式约束（用户点名）：只放 AI Studio 支持的 md/txt/csv/png/jpg/jpeg/webp/pdf；
排除 xlsx/docx/html/json/avif/py/js/zip 嵌套。
外发脱敏：投喂 Google 属外发，md 内容先做 REDACT（手机/邮箱/底价/美元价/上游厂名），
         含「定价/底价/报价/工厂」的内部底牌文档整份排除。
注入上下文：每包写 00_审校上下文.txt + 01_共用规范.txt。
DRY=1 只打印清单；DRY=0 落盘并打 zip。用完不需要删脚本（留作可复跑）。
"""
import os
import re
import glob
import shutil
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
ROOT = r'd:\MyData\projects\01-活跃项目\07_外贸业务'
OUT = os.path.join(BASE, '_AIStudio审校包_20261110')
LOGO = os.path.join(ROOT, '11_单据', '_assets', 'ATS_logo.png')
DRY = os.environ.get('DRY', '1') == '1'

TARGETS = [
    ('01_控制板_ATS-EC500', '01_控制板_FSZ_EC500'),
    ('02_滑板车胎_9.5-250', '02_滑板车胎_9.5x250'),
    ('03_PU承载轮_80x75-6204', '03_PU承载轮_80x75_6204'),
    ('04_塞尔多瓦客户询盘', '04_剪叉升降台_塞尔多瓦'),
    ('05_叉车轮辋_10寸OTR_13247139', '05_叉车轮辋_10寸OTR'),
    ('06_pepsen供应商商品_1062634423847', '06_PU穿梭车轮'),
    ('07_6204RS轴承_1602005862006', '07_6204RS轴承'),
    ('08_pepsen供应商商品_1040636532392', '08_金刚石切割导轮'),
    ('09_pepsen供应商商品_1040084399376', '09_导轮_品A品B'),
    ('10_pepsen供应商商品_1092282096319', '10_洗涤龙PU轮'),
    ('202611061106', '202611061106_草稿批次1-8'),
    ('99_共用', '99_共用规范'),
    ('90_参考快照', '90_参考快照_仅上下文'),
]
MAX_MD, MAX_IMG = 6, 20

ALLOW_EXT = {'.md', '.txt', '.csv', '.png', '.jpg', '.jpeg', '.webp', '.pdf'}
SKIP_DIR = ('_work', '_历史', '_1000派生', '版式模板', '01_快照', '03_成图',
            '_from_gemini_json', '外采_20261109', '实拍_20261110', 'AI重绘',
            '原图取回_20261103', '主图_现有5张_参考', '参考图_网络',
            '_AIStudio审校包_20261110', '_临时')
SKIP_PREFIX = ('_对比', '_tpl', '_dim_footer', 'T-', 'T_', 'D1_spec_2000',
               'SRC-', 'dbg_', 'grid_', 'qc_', 'final_', 'V1_', 'V2_', 'V3_',
               'g1_', 'g2_', 'g3_', 'm1_')
SKIP_NAME_KW = ('客户合影', '公司介绍', 'AboutUs', 'about_us', 'Customer',
                'customer', '服务海报', '竞品', '定价', '底价', '报价', '工厂', '价格',
                '供应商归档', '底牌')

REDACT = [
    (r'1[3-9]\d{9}', '[PHONE REDACTED]'),
    (r'\+\d{2,3}[\s-]?\d[\d\s-]{6,}\d', '[PHONE REDACTED]'),
    (r'[\w.+-]+@[\w-]+\.[\w.-]+', '[EMAIL REDACTED]'),
    (r'¥\s?\d[\d,.]*|\d[\d,.]*\s?RMB', '[COST REDACTED]'),
    (r'US\s?\$\s?\d[\d,.]*|\$\s?\d[\d,.]*', '[PRICE REDACTED]'),
    (r'上海博盛聚氨酯制品有限公司|上海鹏博盛|博盛|PEPSEN|Pepson|LANDCROWN|'
     r'LandCrown|AstraRoll|润德|Running World|NOBLELIFT|SAXLIFT|泰兴|宁波',
     '[SUPPLIER REDACTED]'),
]

CONTEXT = '''# ATS 阿里国际站商品审校 · 注入上下文（v1.0 · 2026-11-10）

你是 ATS INTERNATIONAL TRADING 的资深 B2B 外贸发品审校幕僚，服务于业务 Cooper。
本包是【审校优化包】，不是改图包：请只输出审校结论与优化后的完整文案，不要生成或重绘产品图。

## 一、主体与法律口径（锁死，不得改写）
- 英文唯一抬头：ATS INTERNATIONAL TRADING（全大写，无后缀，无逗号变体）
- 注册地址：中国湖北省武汉市东湖新技术开发区左岭大道27号世茂十里星河商住项目B地块5号楼9层2室
- 品牌 ATS；省份 Hubei；角色为工业设备出口贸易与供应链整合服务商，与经审计的合作制造基地协作
- 严禁自称工厂/自有产线；严禁出现上游厂名、厂址、联系人、电话、微信、源表行号及 "our supplier"/"factory price" 措辞
- 包内文档已外发脱敏：手机号/邮箱/底价/美元价/上游厂名替换为 [REDACTED]，不要试图还原

## 二、平台与合规红线（违反即停止）
1. 不动后台、不提交发布；本包产物只作草稿级建议，禁止输出「已上架/可提交」结论
2. 底牌未锁绝不报价：无工厂书面含税实价前，不输出任何价格、阶梯价、国别价、利润率
3. 不替用户承诺：质保、交期、认证（CE/UL/ROHS）、装载量、免赔、零破损一律不写
4. 去绝对化：禁 100% / fully compatible / zero damage / strict accordance / best / perfect / High precision / Long lifespan / guarantee / warranty / lifetime；改用 designed to fit、approx.、subject to nameplate cross-check、estimated、carrier-dependent
5. 供应商隔离：文件名、正文、图片、页眉页脚均不得暴露上游工厂信息；图片中的第三方 logo/水印/刻字须标注待裁定，不得抹除后当作自有
6. 不臆造：每个参数挂来源与置信度（A 实测 / B 对标 / C 推演 / D 待核）；未确认项一律标 [to be confirmed]，不渲染成具体数字
7. 只增不减：优化稿须含全部既有有效信息，禁「此处省略/其余同上」，版本号递增并附变更摘要
8. 免责声明兜底而非删除：承重与土建、海运绑扎、供应链角色、HS 归类四类高敏点用定性表述 + 专设免责条款，不物理删除
9. 汇率与时效：正式报价的汇率须取中国货币网 CFETS 中间价并注明日期时刻；本包不输出价格

## 三、字段硬指标（以本地实测为准，不要照抄任何文档自报值）
- 标题 ≤128 字符，核心品类词前置 ≤40 字符，无竞品词/小语种混排
- 卖点 5 条，每条 ≤110 字符，Title: Content 结构，禁 % & / " 及项目符号
- FAQ 8 条：Q ≤150、A ≤500 字符
- 主图 1000×1000 纯白底、单主体、无中文、无营销贴纸、≤2 图元；文字仅数字+单位且 ≤8 词；平台主图 ≥4 张硬门槛
- 详情图宽 750px（避免移动端 37.5% 截断）、正文 ≥16px 等效、无中文字符
- 18 语种：型号与数字原样不译；非拉丁语系须母语审校后才可填报，不批量直出

## 四、双语交付
凡输出 >2 句或 ≥50 词的英文，必须附精确中文翻译或逐段中英对照，供内部审核法律边界、商务承诺与技术参数。

## 五、审校输出格式（必须全量，不得省略）
1. 逐项审校表：位置 | 现状 | 问题 | 优化方向 | 预期效果
2. 优化后的完整文案：标题（附实测字符数）、5 卖点（附实测）、FAQ 8 条（附实测）、属性表（未确认项标 TBC）
3. 图位清单：已有成图逐一评价；缺图位列出并说明「需实拍」还是「可外采同款」
4. 待核清单：逐条写明「缺什么 + 找谁 + 放哪」
5. 变更摘要：版本、日期、变更
6. 免责声明专区（四类）
禁止输出：价格、质保承诺、交期、认证宣称、AI 生图指令、「已上架/可提交」结论。

## 六、本批次已知共性风险（实测，逐一复核是否仍存在）
- 第三方品牌 logo / 胎侧刻字残留（LANDCROWN、CST）
- 绝对化性能宣称写在图片或标题（Wear Resistant / High Precision / Long lifespan）
- 图文不符（04 标题 3 m vs 实测 1.04 m；06 标题 Red vs 多色图；剪叉台图标 1050MM LIFT 与 DOM 轴距冲突）
- 材质虚标（07「不锈钢」与核验存疑冲突）
- 去标图残留版式色块、钳白误伤产品、AI 场景图含人物肖像或幻觉乱码文字
- 参数表大量 [to be confirmed]；类目 catId 全批次为空
- 方案文档内部章节自相矛盾（10 号 §一 占位 vs §九 真值）
- 含人脸未脱敏的客户合影/公司介绍页、竞品快照一律不进包、不投喂（本包已排除）
'''

SHARED_NOTE = '''# 共用规范节选（来自 99_共用，已转为 AI Studio 支持格式）

- 主图 6 位、详情 5 位为平台硬门槛；主图 ≥4 张方可提交
- 质检 9 条断言：Q1 宽 1000/750、Q2 ≤5MB、Q3 四角白、Q4 边缘无残影、
  Q5 EXIF 清零、Q6 无中文、Q7 无第三方 logo、Q8 图文数字一致、Q9 来源登记
- 图片基准：纯白底 RGB 255,255,255、单主体居中、产品占比约 78%
- 外发件禁止出现上游工厂信息与「our supplier」类措辞
- 未确认参数一律标 [to be confirmed]，不得渲染成具体数字
'''


def ok_dir(p):
    parts = p.replace('/', '\\').split('\\')
    return not any(any(m in seg for m in SKIP_DIR) or seg.startswith('_') for seg in parts)


def ok_file(name):
    b = os.path.basename(name)
    if b.startswith(SKIP_PREFIX) or any(k in b for k in SKIP_NAME_KW):
        return False
    return os.path.splitext(b)[1].lower() in ALLOW_EXT


def redact_text(t):
    for pat, rep in REDACT:
        t = re.sub(pat, rep, t)
    return t


def collect(target):
    root = os.path.join(BASE, target)
    if not os.path.isdir(root):
        return None, None
    mds, imgs = [], []
    for pat in ('03_产出/**/*.md', '*.md', '03_产出/*.md', '方案*.md',
                '台账*.md', '核验*.md', '清单*.md'):
        for p in glob.glob(os.path.join(root, pat), recursive=True):
            if os.path.isfile(p) and ok_dir(p) and ok_file(p):
                mds.append(os.path.normpath(p))
    for ext in ('*.png', '*.jpg', '*.jpeg', '*.webp'):
        for pat in ('03_产出/图位/' + ext, '03_产出/*/图位/' + ext,
                    '03_产出/图位/*/' + ext, '03_产出/*/*/图位/' + ext,
                    '03_产出/搬运车_CBY25/图位/' + ext,
                    '*/03_产出/图位/' + ext, '*/03_产出/*/图位/' + ext):
            for p in glob.glob(os.path.join(root, pat), recursive=True):
                if os.path.isfile(p) and ok_dir(p) and ok_file(p):
                    imgs.append(os.path.normpath(p))
    mds = sorted(set(mds), key=lambda p: os.path.getmtime(p), reverse=True)[:MAX_MD]
    imgs = sorted(set(imgs))[:MAX_IMG]
    return mds, imgs


def write_readme(pkg, label, rows, excluded, note):
    lines = ['# %s · AI Studio 审校优化包（2026-11-10）\n' % label,
             '> 一次投喂一个包；先读 `00_审校上下文.txt` 与 `01_共用规范.txt`，再按本索引逐项审校。\n']
    if note:
        lines += ['> ⚠ %s\n' % note]
    lines += ['## 一、包内配对索引\n',
              '| 包内文件 | 审校编号 | 输出文件名 | 规格 |',
              '| :--- | :-: | :--- | :--- |']
    for r in rows:
        lines.append('| %s | %s | %s | %s |' % r)
    lines += ['\n## 二、三条硬要求\n',
              '1. **本包是审校包**：只输出审校结论与优化后文案，**不生成/重绘产品图**。',
              '2. **logo 真源后期贴附**：`ATS_logo.png` 为官方透明底真源，禁 AI 绘制或改写。',
              '3. **未证实数字先不出图**：参数一律 `[to be confirmed]`，不得渲染成具体数值。\n',
              '## 三、外发脱敏已执行\n',
              '包内 md 文档已把手机号、邮箱、人民币底价、美元挂牌价、上游厂名替换为 `[REDACTED]`；'
              '含「定价/底价/报价/工厂/价格」的内部底牌文档整份不进包。请**不要尝试还原**被脱敏内容。\n']
    if excluded:
        lines += ['\n本包排除的敏感文档：\n']
        for e in excluded:
            lines.append('- `%s`' % e)
    lines += ['\n## 四、未进包说明（禁投喂项，有意为之）\n',
              '| 排除项 | 原因 |',
              '| :--- | :--- |',
              '| `90_参考快照/`、后台长截图、竞品产品册页 | 防竞品构图/文案混入我方成品（技能铁律 4） |',
              '| `99_共用/` 原件 | 共用规范已抽成 `01_共用规范.txt` 注入，不重复投喂 |',
              '| `.xlsx` / `.docx` / `.html` / `.json` / `.py` / `.js` / `.avif` | **AI Studio 不支持的格式**，已排除 |',
              '| `_对比_*`、`_work/`、`_历史_*`、版式模板、归档派生件 | 质检留痕/中间件，非成图 |',
              '| 含人脸未脱敏的客户合影、公司介绍页、服务海报 | 禁投喂；且多为不同品（同品判定 N） |',
              '| 外采源图/实拍原图（未经去标） | 含第三方品牌或供应商暗码，脱敏前不投喂 |\n',
              '## 五、已知风险（审校时优先复核）\n',
              '- 图片内是否仍有第三方 logo、中文、绝对化宣称、AI 幻觉文字、人物肖像',
              '- 标题/卖点/FAQ 字符数须本地实测，不采信任何文档自报值',
              '- 参数表与图片标注是否互相冲突；`catId` 仍为空；主图是否达 ≥4 张',
              '- 源图分辨率不足 1000px 的，放大 2–2.5× 会软化，须在结论里标注',
              '- 参数表类图若数值仍属待核实，只出无争议列或延后出图，避免返工\n',
              '## 六、输出要求\n',
              '按 `00_审校上下文.txt` §五 的 6 段全量输出；大段英文附中文对照；不输出价格/质保/交期/认证承诺。\n']
    open(os.path.join(pkg, 'README.md'), 'w', encoding='utf-8').write('\n'.join(lines))


def main():
    print('DRY =', DRY, '| OUT =', OUT)
    if not DRY:
        os.makedirs(OUT, exist_ok=True)
    summary = []
    for target, label in TARGETS:
        mds, imgs = collect(target)
        if mds is None:
            print('\n=== %-28s SKIP（目录不存在）' % label[:28])
            continue
        print('\n=== %-28s md=%d img=%d' % (label[:28], len(mds), len(imgs)))
        if not DRY:
            pkg = os.path.join(OUT, label + '_AIStudio审校包_20261110')
            os.makedirs(pkg, exist_ok=True)
            open(os.path.join(pkg, '00_审校上下文.txt'), 'w', encoding='utf-8').write(CONTEXT)
            open(os.path.join(pkg, '01_共用规范.txt'), 'w', encoding='utf-8').write(SHARED_NOTE)
            rows, excluded = [], []
            for i, p in enumerate(mds, 1):
                b = os.path.basename(p)
                txt = open(p, encoding='utf-8', errors='ignore').read()
                if any(k in b for k in ('定价', '底价', '报价', '工厂', '价格', '底牌')):
                    excluded.append(b + '（内部底牌）')
                    continue
                # 文档文件名也是外发信息：抹掉供应商/第三方品牌词
                fb = b
                for pat in (r'PEPSEN#?\d*', r'[Pp]epsen', r'LANDCROWN', r'AstraRoll',
                            r'NOBLELIFT', r'SAXLIFT', r'博盛', r'润德', r'塞尔多瓦'):
                    fb = re.sub(pat, '', fb)
                fb = fb.replace('__', '_').strip('_')
                dst = os.path.join(pkg, '%02d_%s' % (i, fb))
                open(dst, 'w', encoding='utf-8').write(redact_text(txt))
                rows.append((os.path.basename(dst), '审校输入', '按 §五 全量输出', '脱敏 md'))
            for i, p in enumerate(imgs, 1):
                b = os.path.basename(p)
                slot = 'main' if '主图' in b else ('detail' if '详情' in b else 'ref')
                # 文件名也是外发信息：抹掉第三方品牌/供应商货号，只留 ATS 前缀 + 槽位 + 位号 + 后缀
                stem, ext = os.path.splitext(b)
                stem = re.sub(r'ASTRA-PU_[A-Z_0-9]+?_(?=主图|详情)', '', stem)
                stem = re.sub(r'ASTRA-PU_?', '', stem)
                stem = re.sub(r'(BEIGE|GREEN|ORANGE|RED|YELLOW|BEARING|BOLT|BORE|BACK|FRONT)_?', '', stem)
                nn = '成图_%s-%02d_%s%s' % (slot, i, stem.strip('_')[:60], ext)
                shutil.copy2(p, os.path.join(pkg, nn))
                try:
                    with Image.open(p) as im:
                        dim = '%dx%d' % im.size
                except Exception:
                    dim = '?'
                rows.append((nn, 'S%02d' % i, '按索引输出同名优化稿', dim))
            if os.path.isfile(LOGO):
                shutil.copy2(LOGO, os.path.join(pkg, 'ATS_logo.png'))
            note = ''
            if label.startswith('90_'):
                note = ('本目录为参考快照，按技能铁律 4 竞品/后台快照一律不投喂；'
                        '本包仅提供上下文与规范供人工核对，包内不含该目录图片或 HTML。')
            elif label.startswith('99_'):
                note = '本包为共用规范，可随任一商品包一起投喂，不必单独审校。'
            write_readme(pkg, label, rows, excluded, note)
            bad = [f for f in os.listdir(pkg)
                   if os.path.splitext(f)[1].lower() not in ALLOW_EXT]
            for f in bad:
                os.remove(os.path.join(pkg, f))
            zp = shutil.make_archive(pkg, 'zip', root_dir=pkg)
            size = os.path.getsize(zp) // 1024
            print('   ZIP ->', os.path.basename(zp), size, 'KB | 排除敏感文档', len(excluded))
            summary.append((label, len(mds), len(imgs), size))
        else:
            for p in mds:
                print('   MD  ', os.path.relpath(p, BASE)[:92])
            for p in imgs[:8]:
                print('   IMG ', os.path.relpath(p, BASE)[:92])
            if len(imgs) > 8:
                print('   ... 还有', len(imgs) - 8, '张')
    print('\n=== SUMMARY ===')
    for s in summary:
        print('  ', s)
    print('DONE')


if __name__ == '__main__':
    main()

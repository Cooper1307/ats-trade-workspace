# -*- coding: utf-8 -*-
"""
图片命名规范化 · 映射生成器（只产出 CSV，不直接改名；执行交给 tools/media_rename.py）。

目标约定（沿用 2026-09 既有规范）:
    ats-<产品>-<用途>[-<限定>][-<NN>].<ext>
    小写英文 / 连字符分隔 / 无空格无中文无特殊字符 / 扩展名保持不变

用法:
    python -X utf8 img_name_map.py --dir "<素材目录>" --out map.csv
    python -X utf8 media_rename.py  --dir "<素材目录>" --map map.csv        # 干跑
    python -X utf8 media_rename.py  --dir "<素材目录>" --map map.csv --go   # 执行

默认只生成"必改"文件的映射（中文/空格/时间戳/哈希/冗余后缀）。
已是小写连字符规范名的文件跳过（避免为改名而改名），可用 --include-clean 一并加 ats- 前缀。
"""
import argparse
import csv
import os
import re
import sys

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".bmp", ".gif", ".tif", ".tiff"}

# 跳过：网页另存为整包（改文件名会打断 HTML 引用）/ 对照表目录自身
SKIP_DIR = ("_files", "\u6539\u540d\u5bf9\u7167\u8868", ".git")

# 结构性子目录：不提供产品语义，取名时向上查找
STRUCTURAL = {
    "_原始图备份", "_重复待删", "_replaced", "_source_png", "原始AVIF",
    "处理后", "处理前", "处理好了", "已处理好", "核心主图", "二次编辑20260917101330",
    "New folder", "废图", "不能上传", "jpg", "待处理素材",
    "主图_1x1_输出", "标准图", "标准主图", "详情图", "1", "2",
}

# 一级目录 -> 产品 slug（None 表示继续向下找）
LEVEL1_SLUG = {
    "01_\u8d44\u8d28\u8bc1\u4e66": "company-certificate",
    "02_\u4ea4\u4ed8\u65b9\u5f0f": "delivery-method",
    "03_\u4ea7\u54c1\u518c": "catalog",
    "06_\u901a\u7528\u56fe": "common-asset",
    "07_\u516c\u53f8\u4ecb\u7ecd": "company-profile",
    "14P17": "unsorted-p17",
    "202609111724\u5e73\u53f0\u7814\u7a76": "platform-research",
    "2026\u5e749\u670821\u65e5\u5e02\u573a\u70ed\u5356": "market-hot-sale",
    "2026\u5e749\u670822\u65e5\u4f18\u54c1\u7206\u54c1\u901f\u6210\u8ba1\u5212": "selection-program",
    "AGV\u7cfb\u5217P95-100": "agv-p95-100",
    "Gaston Santermans": "customer-gaston",
    "Roll Cage Container": "roll-cage-container",
    "New folder": "unsorted",
    "New folder (2)": "unsorted",
    "New folder (3)": "unsorted",
    "\u6df7\u4e71-BDD10\u548c\u534a\u7535\u52a8\u63d2\u7535\u5f0f-\u540e\u8005\u6df7\u6dc6P13": "semi-electric-stacker-bdd10",
    "\u6df7\u4e71-BDD10\u548c\u534a\u7535\u52a8\u63d2\u7535\u5f0f-\u540e\u8005\u6df7\u6dc6-EdgedownloadP13": "semi-electric-stacker-bdd10",
    "\u6df7\u4e71\u50cf11\u7684": "unsorted-similar-p14",
    "\u552e\u4e2d": "after-sales",
    "\u5e97\u94fa\u4e3b\u9875202609151227": "store-homepage",
    "\u672a\u6574\u7406-11\u5168\u7535\u52a8\u6b65\u884c\u5f0f\u5806\u9ad8\u8f66 Walking electric stackerP14": "walkie-electric-stacker",
    "\u672a\u6574\u740612-12\u5168\u7535\u52a8\u6b65\u884c\u5f0f\u5806\u9ad8\u8f66\uff08\u91cd\u578b\u6b3e\uff09 Walking electric stacker(Heavy duty)": "walkie-electric-stacker-heavy-duty",
    "\u672a\u6574\u740613-13\u6b65\u884c\u5f0f\u8de8\u817f\u5168\u7535\u52a8\u5806\u9ad8\u8f66 Electric Walkie Straddle StackerP16": "straddle-leg-stacker",
    "\u8d8b\u52bf\u70ed\u54c1\u7535\u846b\u82a620260916095028foryesterday": "electric-hoist",
    "\u5ba2\u6237\u56de\u8bbf202609161532": "customer-followup",
    "\u5b9a\u5411\u5f81\u54c1202609141626SLAM AGV": "slam-agv",
    "\u5b9a\u5411\u5f81\u54c1202609141709-2500KG\u4ed3\u5e93\u7528\u6db2\u538b\u6258\u76d8\u8f66": "hydraulic-pallet-truck-2500kg",
    "\u5b9a\u5411\u5f81\u54c1202609141730\u7535\u52a8\u96f6\u552e\u5347\u964d\u68af": "retail-lift-table",
    "\u5b9a\u5411\u5f81\u54c1202609161731\u7535\u6c60": "battery",
    "\u5b9a\u5411\u5f81\u54c1FIFO\u5e03\u5c40\u94a2\u52362500kg\u627f\u91cd\u7a7f\u68ad\u8f66\u8d27\u67b6202609161636": "fifo-shuttle-racking",
    "\u5b9a\u5411\u5f81\u54c1excel202609151027-9485808-\u6c22\u71c3\u6599\u7535\u52a8\u53c9\u8f66": "hydrogen-forklift",
    "\u5b9a\u5411\u5f81\u54c1excel202609151139\u53cc\u5939": "double-clamp",
    "\u5b9a\u5411\u5f81\u54c1excel07\u5168\u5411\u91d1\u5c5e\u6846\u67b6\u6a61\u80f6\u6eda\u8f6e\u9ea6\u514b\u7eb3\u59c6\u8f6e20260915151121": "mecanum-wheel",
    "\u5b9a\u5411\u5f81\u54c1\u5e02\u573a\u70ed\u5356\u91d1\u5c5e\u6597\u5145\u6c14\u8f6e\u4eba\u529b\u624b\u63a8\u8f66 \u72ec\u8f6e\u624b\u63a8\u8f66202609161538": "wheelbarrow",
    "\u5b9a\u5411\u5f81\u54c1\u6311\u70ed\u95e8\u54c1202609171114": "hot-product-picks",
    "\u5b9a\u5411\u5f81\u54c1\u632f\u52a8\u5f0f\u91d1\u5c5e\u7f51\u5e26\u5bb6\u7528\u632f\u52a8\u8f93\u9001\u673a\u5e02\u573a\u70ed\u5356202609161623": "vibrating-conveyor",
    "\u5b9a\u5411\u5f81\u54c120260914141091443-00700 Universal Joint Propeller Shaft Assembly": "propeller-shaft-assembly",
    "2026\u5e749\u670826\u65e5": None, "2026\u5e749\u670825\u65e5": None,
    "2026\u5e749\u670824\u65e5": None, "2026\u5e749\u670823\u65e5": None,
    "2026\u5e749\u670822\u65e5": None, "\u56fe\u7247\u6e05\u6670\u5316": None,
}

# 更具体的子目录 -> slug（优先于一级）
PATH_SLUG = {
    "\u56fe\u7247\u6e05\u6670\u5316/500kg Tilting Slab Table Cart": "tilting-slab-cart",
    "\u56fe\u7247\u6e05\u6670\u5316/CDD10R": "stacker-cdd10r",
    "\u56fe\u7247\u6e05\u6670\u5316/CDD15N": "stacker-cdd15n",
    "\u56fe\u7247\u6e05\u6670\u5316/CDD15RN": "stacker-cdd15rn",
    "\u56fe\u7247\u6e05\u6670\u5316/Heavy Duty Pallet Rack": "heavy-duty-pallet-rack",
    "\u56fe\u7247\u6e05\u6670\u5316/fifo\u8d27\u67b6": "fifo-racking",
    "\u56fe\u7247\u6e05\u6670\u5316/self loading truck": "self-loading-truck",
    "\u56fe\u7247\u6e05\u6670\u5316/universial propeller": "propeller-shaft",
    "\u56fe\u7247\u6e05\u6670\u5316/\u53cc\u5939": "double-clamp",
    "\u56fe\u7247\u6e05\u6670\u5316/\u6c22\u71c3\u6599\u7535\u52a8\u53c9\u8f66": "hydrogen-forklift",
    "\u56fe\u7247\u6e05\u6670\u5316/\u6db2\u538b\u526a\u5f0f\u5806\u9ad8": "hydraulic-scissor-stacker",
    "\u56fe\u7247\u6e05\u6670\u5316/\u79fb\u52a8\u5f0f\u7535\u846b\u82a6": "mobile-electric-hoist",
    "\u56fe\u7247\u6e05\u6670\u5316/\u8f74\u627f\u8fd8\u662f\u8f66\u8f6e": "bearing-or-wheel",
    "\u56fe\u7247\u6e05\u6670\u5316/\u9ea6\u514b\u7eb3\u59c6\u8f6e": "mecanum-wheel",
    "\u56fe\u7247\u6e05\u6670\u5316/\u516c\u53f8\u58c1\u7eb8": "company-wallpaper",
    "\u56fe\u7247\u6e05\u6670\u5316/2 Ton Stationary Electric Hydraulic Scissor Lift Table": "2ton-stationary-scissor-lift",
    "2026\u5e749\u670823\u65e5/\u6dd8\u5b9d\u6cb3\u5317\u8d3a\u5b89\u5347\u964d\u8d27\u68af\u5382\u5bb6\u5e97": "hean-cargo-lift",
    "2026\u5e749\u670823\u65e5/\u7535\u52a8\u6eda\u7b52": "motorized-roller",
    "2026\u5e749\u670823\u65e5/\u8d27\u68af": "cargo-lift",
    "2026\u5e749\u670824\u65e5/\u811a\u8f6e": "caster-wheel",
    "2026\u5e749\u670824\u65e5/\u628a\u624b2": "handle-variant-2",
    "2026\u5e749\u670824\u65e5/\u624b\u67c4\u53bb\u6c34\u5370\u7248": "handle-no-watermark",
    "2026\u5e749\u670824\u65e5/nylon": "nylon-caster",
    "2026\u5e749\u670825\u65e5/\u6258\u76d8": "plastic-pallet",
    "2026\u5e749\u670826\u65e5/fifo\u4f18\u5316": "fifo-racking",
    "2026\u5e749\u670826\u65e5/\u9ea6\u514b\u7eb3\u59c6\u8f6e": "mecanum-wheel",
    "2026\u5e749\u670822\u65e5/\u91cd\u578b\u4e00\u4f53\u6ce8\u5165\u5851\u6599\u6258\u76d8": "heavy-duty-injection-pallet",
    "03_\u4ea7\u54c1\u518c/04_\u6b65\u884c\u5f0f\u5168\u7535\u52a8\u642c\u8fd0\u8f66": "walkie-pallet-truck",
    "06_\u901a\u7528\u56fe/\u53ef\u4e0a\u4f20\u56fe\u7247\u94f6\u884c": "common-asset",
    "\u5ba2\u6237\u56de\u8bbf202609161532/Martino": "customer-martino",
    "\u5ba2\u6237\u56de\u8bbf202609161532/Vic Dy": "customer-vic-dy",
    "\u5ba2\u6237\u56de\u8bbf202609161532/Jocelyn Chua \u5927\u9a6c \u4e09\u5149\u5149\u5b66 \u534e\u4eba\u9ad8\u7ba1": "customer-jocelyn-chua",
    "\u672a\u6574\u7406-11\u5168\u7535\u52a8\u6b65\u884c\u5f0f\u5806\u9ad8\u8f66 Walking electric stackerP14/\u6765\u81ea\u56fd\u9645\u7ad9": "walkie-electric-stacker",
    "\u5b9a\u5411\u5f81\u54c1\u6311\u70ed\u95e8\u54c1202609171114/\u5939\u6301\u5f0f": "clamp-attachment",
    "\u5b9a\u5411\u5f81\u54c1\u6311\u70ed\u95e8\u54c1202609171114/\u7535\u52a8\u94a2\u7f06\u5f0f\u5149\u4f0f\u5b89\u88c5\u7528\u7535\u52a8\u846b\u82a6": "wire-rope-hoist",
}

# 阿里后台页面截图 -> 页面类型
PAGE_TYPE = [
    ("product-detail", "alibaba-product-detail"),
    ("search-page", "alibaba-search-page"),
    ("product-publish", "publish-page"),
    ("product-collect-product", "collect-product-page"),
    ("company-profile", "company-profile-page"),
    ("alicrm", "crm-backend-page"),
    ("traffic-keyword", "traffic-keyword-page"),
    ("ta-detail", "ta-detail-page"),
    ("imageQuality", "image-quality-page"),
    ("taobao-search", "taobao-search-page"),
    ("videobank-upload", "videobank-upload-page"),
    ("propeller-shaft", "supplier-page"),
    ("motofork", "supplier-page"),
]

# 中文语义词 -> 英文 slug（长词优先）
TOKENS = [
    # 产品名词（长词优先，避免被短词先替换）
    ("\u6b65\u884c\u5f0f\u5168\u7535\u52a8\u642c\u8fd0\u8f66", "walkie-electric-pallet-truck"),
    ("\u5168\u7535\u52a8\u6b65\u884c\u5f0f\u5806\u9ad8\u8f66", "walkie-electric-stacker"),
    ("\u6b65\u884c\u5f0f\u8de8\u817f\u5168\u7535\u52a8\u5806\u9ad8\u8f66", "straddle-stacker"),
    ("\u534a\u7535\u52a8\u5806\u9ad8\u8f66", "semi-electric-stacker"),
    ("\u534a\u7535\u52a8\u63d2\u7535\u5f0f", "semi-electric-stacker"),
    ("\u7535\u52a8\u5806\u9ad8\u8f66", "electric-stacker"),
    ("\u5806\u9ad8\u8f66", "stacker"),
    ("\u642c\u8fd0\u8f66", "pallet-truck"),
    ("\u6258\u76d8\u8f66", "pallet-truck"),
    ("\u53c9\u8f66", "forklift"),
    ("\u7535\u52a8\u846b\u82a6", "electric-hoist"),
    ("\u846b\u82a6", "hoist"),
    ("\u72ec\u8f6e\u624b\u63a8\u8f66", "wheelbarrow"),
    ("\u624b\u63a8\u8f66", "wheelbarrow"),
    ("\u4e07\u5411\u8f6e", "caster"),
    ("\u811a\u8f6e", "caster"),
    ("\u6eda\u8f6e", "caster"),
    ("\u6eda\u7b52", "roller"),
    ("\u8f93\u9001\u673a", "conveyor"),
    ("\u7f51\u5e26", "mesh-belt"),
    ("\u8f74\u627f", "bearing"),
    ("\u5347\u964d\u8d27\u68af", "goods-lift"),
    ("\u5347\u964d\u68af", "goods-lift"),
    ("\u8d27\u68af", "goods-lift"),
    ("\u6258\u76d8", "pallet"),
    ("\u8d27\u67b6", "racking"),
    ("\u7535\u6c60", "battery"),
    ("\u4ea7\u54c1\u7279\u70b9", "feature"),
    ("\u62a5\u4ef7\u8868\u914d\u56fe", "quotation-photo"),
    ("\u8d77\u5347\u9ad8\u5ea6\u8f7d\u8377\u66f2\u7ebf\u56fe", "lift-height-load-curve"),
    ("\u64cd\u4f5c\u53f0\u4e0e\u53ef\u8c03\u8d27\u53c9\u7ec6\u8282", "control-panel-adjustable-fork"),
    ("\u4e00\u7ad9\u5f0f\u914d\u4ef6\u670d\u52a1", "one-stop-parts-service"),
    ("\u5168\u5468\u671f\u670d\u52a1\u65b9\u6848", "lifecycle-service"),
    ("\u88c5\u7bb1\u51fa\u8d27\u6d41\u7a0b", "packing-shipment-process"),
    ("\u7535\u6c60\u5305\u88c5\u6d41\u7a0b", "battery-packing-process"),
    ("\u88c5\u67dc\u51fa\u8d27\u5b9e\u62cd", "container-loading-shot"),
    ("\u5de5\u5382\u5b9e\u7269\u6b63\u9762\u7167", "factory-front-view"),
    ("\u5ba2\u6237\u5408\u4f5c\u6848\u4f8b\u5899", "customer-case-wall"),
    ("\u56fe\u7247\u5c3a\u5bf8\u6807\u6ce8\u4e2d\u82f1\u8f6c\u6362", "dimension-label-bilingual"),
    ("\u4ea7\u54c1\u7ebf\u5168\u5bb6\u798f", "product-line-lineup"),
    ("\u751f\u4ea7\u5de5\u827a\u6d41\u7a0b", "production-process"),
    ("\u5e94\u7528\u573a\u666f6\u5bab\u683c", "application-grid-6"),
    ("\u6574\u673a\u767d\u5e95\u6e32\u67d3\u56fe", "machine-rendering-white-bg"),
    ("\u6574\u673a\u5b9e\u7269\u5b9e\u62cd", "machine-real-shot"),
    ("\u6574\u673a\u4fa7\u89c6\u4e0e\u4fffe\u89c6", "side-and-top-view"),
    ("\u4ea7\u54c1\u4ecb\u7ecd\u9875", "intro-page"),
    ("\u4ea7\u54c1\u53c2\u6570\u8868", "spec-sheet"),
    ("\u89c4\u683c\u53c2\u6570\u8868", "spec-sheet"),
    ("\u53c2\u6570\u8868", "spec-sheet"),
    ("\u95e8\u67b6\u5c3a\u5bf8\u56fe", "mast-dimension"),
    ("\u5c3a\u5bf8\u56fe", "dimension"),
    ("\u4ea7\u54c1\u77e9\u9635", "product-matrix"),
    ("\u4ea7\u54c1\u518c", "catalog"),
    ("\u6765\u81ea\u4ea7\u54c1\u518c", "from-catalog"),
    ("\u6765\u81ea\u6dd8\u5b9d", "from-taobao"),
    ("\u622a\u56fe\u7248", "screenshot-version"),
    ("\u53bb\u6c34\u5370", "no-watermark"),
    ("\u6709\u6c34\u5370", "with-watermark"),
    ("\u5e94\u7528\u573a\u666f", "application"),
    ("\u4ed3\u50a8\u7269\u6d41", "warehouse-logistics"),
    ("\u5927\u6838\u5fc3\u5356\u70b9", "selling-point"),
    ("\u5927\u5356\u70b9\u4e2d\u82f1", "selling-point-bilingual"),
    ("\u6838\u5fc3\u5356\u70b9", "selling-point"),
    ("\u5356\u70b9\u56fe", "selling-point"),
    ("\u5de5\u5382\u53c2\u89c2\u5b9e\u62cd", "factory-visit"),
    ("\u5de5\u5382\u4ea7\u7ebf", "factory-line"),
    ("\u5de5\u5382\u5b9e\u62cd", "factory-real-shot"),
    ("\u7269\u6d41\u670d\u52a1\u8bf4\u660e", "logistics-service"),
    ("\u7269\u6d41\u6e20\u9053\u56fe", "logistics-channel"),
    ("\u8bc1\u4e66\u5899", "certificate-wall"),
    ("\u8bc1\u4e66\u6d77\u62a5", "certificate-poster"),
    ("\u8d44\u8d28\u8bc1\u4e66", "certificate"),
    ("\u5f52\u5c5e\u5f85\u786e\u8ba4", "ownership-tbd"),
    ("\u7981\u7528\u4e8e\u4e3b\u56fe", "not-for-main-image"),
    ("\u4e13\u5229\u6570\u91cf\u672a\u6838\u5b9e", "patent-count-unverified"),
    ("\u9500\u91cf\u5ba3\u79f0\u672a\u6838\u5b9e", "sales-claim-unverified"),
    ("\u6d77\u5916\u4ed3\u5c55\u793a", "overseas-warehouse"),
    ("\u914d\u4ef6\u4ed3\u5e93\u5c55\u793a", "parts-warehouse"),
    ("\u516c\u53f8\u4ecb\u7ecd", "company-profile"),
    ("\u4ea4\u4ed8\u65b9\u5f0f\u56fe", "delivery-method"),
    ("\u8239\u671f\u4fe1\u606f", "shipping-schedule"),
    ("\u6253\u5305\u53d1\u8d27\u56fe", "packing-shipment"),
    ("\u88c5\u67dc\u89c4\u8303", "loading-standard"),
    ("\u5361\u8f66\u7c7b\u578b", "truck-type"),
    ("\u89c4\u683c\u56fe", "spec"),
    ("\u53c2\u6570\u56fe", "spec"),
    ("\u56fe\u7eb8", "drawing"),
    ("\u63d0\u5347\u56fe\u7247\u6e05\u6670\u5ea6", "enhanced"),
    ("\u56fe\u50cf\u6e05\u6670\u5316", "enhanced"),
    ("\u53d8\u6e05\u6670", "enhanced"),
    ("\u4fdd\u7559\u771f\u5b9e\u611f", "realistic"),
    ("\u66ff\u6362\u56fe\u7247\u5185\u5bb9", "content-replaced"),
    ("\u6f14\u793a\u6587\u7a3f", "slide"),
    ("\u578b\u53f7\u7ffb\u8bd1", "model-translation"),
    ("\u57fa\u51c6\u56fe", "ground-truth"),
    ("\u8d85\u9650\u5148\u538b\u7f29", "oversize-compressed"),
    ("\u8d85\u9650\u5148\u7f29\u5bbd", "oversize-narrowed"),
    ("\u4ec5\u914d3\u7c73\u94fe\u63a5", "3m-link-only"),
    ("\u5df2\u8865\u8fb9", "padded"),
    ("\u5f85\u8865\u8fb9", "to-be-padded"),
    ("\u9700\u88c1\u526a", "to-crop"),
    ("\u4e0d\u8981\u7528\u8fd9\u4e2a\u56fe", "discard"),
    ("\u8fd9\u4e2a\u4e0d\u6e05\u6670", "blurry-discard"),
    ("\u4e0d\u6e05\u6670", "blurry"),
    ("\u539f\u56fe", "raw"),
    ("\u5907\u9009", "alt"),
    ("\u5019\u9009", "alt"),
    ("\u5907\u7528", "backup"),
    ("\u5e9f\u56fe", "discard"),
    ("\u52ff\u7528", "discard"),
    ("\u7ea2\u8272\u6b3e", "red-model"),
    ("\u9ec4\u8272\u6b3e", "yellow-model"),
    ("\u9ed1\u8272\u6b3e", "black-model"),
    ("\u9ed1\u8272", "black"),
    ("\u9ec4\u7535\u6c60\u7bb1", "yellow-battery-box"),
    ("\u9ed1\u95e8\u67b6", "black-mast"),
    ("\u6237\u5916\u6b63\u9762\u5b9e\u62cd", "outdoor-front-shot"),
    ("\u4fa7\u9762\u5b9e\u62cd", "side-real-shot"),
    ("\u6b63\u9762\u5b9e\u62cd", "front-real-shot"),
    ("\u80cc\u9762\u5b9e\u62cd", "back-real-shot"),
    ("\u659c\u4fa7", "angled-view"),
    ("\u4ed3\u5e93\u5b9e\u62cd", "warehouse-shot"),
    ("\u5b9e\u62cd", "real-shot"),
    ("\u7279\u5199", "closeup"),
    ("\u767d\u5e95", "white-bg"),
    ("\u52a0\u767d\u5e95", "white-bg"),
    ("\u916c", ""),
    ("\u5446", ""),
    ("\u7e9b", ""),
    ("AI\u6d17\u56fe", "ai-enhanced"),
    ("\u6709\u6587\u5b57", "with-text"),
    ("\u6587\u5b57\u7248", "text-version"),
    ("\u9ad8\u6e05", "hq"),
    ("\u4f4e\u8d28", ""),
    ("\u5bab\u683c", "grid"),
    ("\u4f4f", ""),
    ("\u4f30", ""),
    ("\u5de6", ""),
    ("\u53f3", ""),
    ("\u4e2d", ""),
    ("\u5927", ""),
    ("\u5c0f", ""),
    ("\u65b0", ""),
    ("\u65e7", ""),
    ("\u7684", ""),
    ("\u4e86", ""),
    ("\u548c", ""),
    ("\u4e0e", ""),
    ("\u5728", ""),
    ("\u662f", ""),
    ("\u4e3a", ""),
    ("\u4e0d", ""),
    ("\u6709", ""),
    ("\u8fd9\u4e2a", ""),
    ("\u8fd9", ""),
    ("\u90a3", ""),
    ("\u56fe", ""),
    ("\u7247", ""),
    ("\u5f20", ""),
    ("\u4e2a", ""),
]

# AI 工具残留后缀（enes/enesp/gai 等），无语义
JUNK_SUFFIX = re.compile(r"(enes|enesp|gai|lycam|_done|_ok)$", re.I)


def _sluggify(s):
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-{2,}", "-", s).strip("-")


def translit(s):
    """按 TOKENS 逐条替换后 slug 化"""
    out = s
    # 主图位号：主图位1 / 位6 / 位6备2 -> main-slot-1 / slot-6 / slot-6-alt
    out = re.sub(r"\u4e3b\u56fe\u4f4d(\d)", r"main-slot-\1", out)
    out = re.sub(r"\u4f4d(\d)", r"slot-\1", out)
    out = re.sub(r"slot-(\d)\u5907(\d*)", r"slot-\1-alt\2", out)
    out = re.sub(r"slot-(\d)\u5907(?!\d)", r"slot-\1-alt", out)
    for cn, en in TOKENS:
        if cn:
            out = out.replace(cn, " " + en + " ")
    out = JUNK_SUFFIX.sub("", out.strip())
    out = RE_HEXCHUNK.sub(" ", out)          # 去掉混在名字里的平台哈希碎片
    return _sluggify(out)


def pick_slug(parts):
    """从相对目录路径推断产品 slug"""
    rel = "/".join(parts)
    best = ""
    for k in PATH_SLUG:
        if (rel + "/").startswith(k + "/") and len(k) > len(best):
            best = k
    if best:
        return PATH_SLUG[best]
    lvl1 = parts[0] if parts else ""
    if lvl1 in LEVEL1_SLUG:
        v = LEVEL1_SLUG[lvl1]
        if v:
            return v
    # 定向征品 + 日期批次：定向征品202609141104 -> sourcing-0914-1104
    m = re.match(r"^\u5b9a\u5411\u5f81\u54c1(?:excel\d*)?(\d{8})(\d{4})?", lvl1.replace(" ", ""))
    if m:
        return "sourcing-" + m.group(1)[4:] + (("-" + m.group(2)) if m.group(2) else "")
    # 向上查找最后一个非结构性目录
    for part in reversed(parts):
        if part in STRUCTURAL or part in LEVEL1_SLUG:
            continue
        s = translit(part)
        if s and not re.match(r"^\d+$", s):
            return s[:36]
    return "asset"


RE_HASH = re.compile(r"^[A-Za-z]?[0-9a-f]{16,}$", re.I)
RE_PLATFORM_ID = re.compile(r"^[A-Za-z]{1,4}[0-9A-Za-z]{24,}$")   # H/S/HTB1 + 32 位平台资源 ID
RE_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
RE_HEXCHUNK = re.compile(r"[0-9a-fA-F]{16,}")                      # 名字里内嵌的哈希碎片
RE_REDUNDANT = re.compile(r"-(final|dup|copy|new|latest|v\d{1,2})(?=-|$)", re.I)
RE_DATE_TIME = re.compile(r"(?P<y>\d{4})-(?P<mo>\d{2})-(?P<d>\d{2})[T ](?P<h>\d{2})-(?P<mi>\d{2})-(?P<s>\d{2})")
RE_DATE_TIME2 = re.compile(r"(?P<y>\d{4})[-_](?P<mo>\d{2})[-_](?P<d>\d{2})[-_](?P<h>\d{2})[-_](?P<mi>\d{2})[-_](?P<s>\d{2})")
RE_DIGITS14 = re.compile(r"(?P<y>\d{4})(?P<mo>\d{2})(?P<d>\d{2})(?P<h>\d{2})(?P<mi>\d{2})(?P<s>\d{2})")


def _stamp(m):
    g = m.groupdict()
    return "%s%s%s-%s%s%s" % (g["y"], g["mo"], g["d"], g["h"], g["mi"], g["s"])


def base_content(stem):
    """返回 (content, hit) —— hit=True 表示命中截图/哈希等判定规则"""
    s = stem
    # 阿里 CDN 素材名（o1cn...-6000000003xxx-2-tps-169-112）
    if re.search(r"o1cn\d", s, re.I) or "-tps-" in s.lower():
        return "source", True
    # Snipaste 截图：Snipaste_2026-09-15_16-56-30
    m = re.search(r"[Ss]nipaste[-_]?(\d{4})-(\d{2})-(\d{2})[-_](\d{2})-(\d{2})-(\d{2})", s)
    if m:
        return "screenshot-%s%s%s-%s%s%s" % m.groups(), True
    # 微信导出（允许前带中文说明）
    m = re.search(r"(?:[Ww]eixin[ _]?[Ii]mage|\u5fae\u4fe1[ _]?\u56fe\u7247)[_-]?(\d{14})", s)
    if m:
        return "wechat-" + _stamp(RE_DIGITS14.match(m.group(1))), True
    # 整页截图：screencapture-xxx-2026-09-10-10_39_43
    if "screencapture-" in s.lower():
        page = "webpage"
        for key, val in PAGE_TYPE:
            if key in s:
                page = val
                break
        m = RE_DATE_TIME2.search(s) or RE_DATE_TIME.search(s)
        return (page + "-" + _stamp(m)) if m else page, True
    # AI 生成图
    m = RE_DATE_TIME.search(s)
    if m:
        return "ai-generated-" + _stamp(m), True
    m = re.match(r"^Chat[GMP]?[Pp][Tt] [Ii]mage [A-Za-z]{3} \d{1,2}, (\d{4}), (\d{2})_(\d{2})_(\d{2})", s)
    if m:
        return "ai-generated-%s-%s%s%s" % m.groups(), True
    if RE_UUID.match(stem):
        return "source", True
    # 去掉冗余尾巴 -> 先判定平台 ID / 哈希 / 随机串（此时不能提前剥离十六进制）
    core = re.sub(r"[ _-]*\([^)]*\)$", "", s)
    core = re.sub(r"[ _-]*-\s*Copy$", "", core, flags=re.I)
    core = re.sub(r"[ _-]?(1x1|1000x1000)_\d{3,4}$", "", core, flags=re.I)
    core = re.sub(r"_\d{3,4}(px)?$", "", core, flags=re.I)
    core = re.sub(r"_\d{3,4}x\d{3,4}$", "", core, flags=re.I)
    core = core.replace(".", " ").strip(" _-")      # 抓取件常把扩展名写进名字（...g.jpg_220x220）
    flat = core.replace("_", "").replace("-", "").replace(" ", "")
    if RE_HASH.match(flat) or RE_PLATFORM_ID.match(flat) or re.match(r"^[A-Za-z0-9]{4,8}$", flat):
        return "source", True
    core2 = re.sub(r"[A-Z][a-z]+[A-Z][a-z]*\d*$", "", core)        # AI 工具随机后缀 FxZxj
    core2 = re.sub(r"^\d+", "", RE_HEXCHUNK.sub(" ", core2)).strip(" _-")
    flat2 = core2.replace("_", "").replace("-", "").replace(" ", "")
    # 数字+字母混合的随机 ID（如 17888676000ab5）
    if re.match(r"^(?=.*\d)(?=.*[A-Za-z])[A-Za-z0-9]{9,}$", flat2):
        return "source", True
    if not flat2 or re.match(r"^\d+$", flat2) or re.match(r"^[A-Za-z0-9]{1,8}$", flat2):
        return "source", True
    content = translit(core2)
    return (content or "source"), bool(content)


def strip_redundant(stem):
    """去掉 final / dup / copy / new / vN 等冗余后缀 -> (新词干, 是否命中)"""
    if RE_REDUNDANT.search(stem):
        s = re.sub(r"-+", "-", RE_REDUNDANT.sub("", stem)).strip("-")
        return s, True
    return stem, False


def _dedupe_slug_words(words, slug_words):
    """删掉与目录 slug 重复的词串（最长优先），避免产品名重复出现"""
    n = len(slug_words)
    for k in range(n, 1, -1):
        for edge in (slug_words[:k], slug_words[-k:]):
            for i in range(len(words) - k + 1):
                if words[i:i + k] == edge:
                    rest = words[:i] + words[i + k:]
                    if rest:
                        return rest
    return [] if words == slug_words else words


# 超长时优先舍弃的低信息词（顺序 = 舍弃优先级）
LOW_INFO = ("image", "source", "catalog", "webpage", "alt", "backup", "1x1", "01")


def _unique(base_getter, taken):
    """在目录已有文件集合上做查重，返回不冲突的文件名"""
    for i in range(1, 200):
        name = base_getter(i)
        if name.lower() not in taken:
            taken.add(name.lower())
            return name
    raise RuntimeError("cannot allocate name")


def _compose(slug, content, qual, used, ext, taken):
    """拼装最终文件名：去重、按目录内序号消歧"""
    words = [w for w in content.split("-") if w]
    words = _dedupe_slug_words(words, slug.split("-"))
    seq = list(dict.fromkeys(words + [q for q in qual if q not in words]))
    # 超长处理：先丢低信息词再截尾部，始终保持完整单词（绝不在词中间截断）
    while seq and len("-".join([slug] + seq)) > 72:
        drop = next((w for w in LOW_INFO if w in seq and len(seq) > 1), None)
        if drop:
            seq.remove(drop)
        else:
            seq.pop()
    if not seq:
        seq = ["image"]
    base = "-".join([slug] + seq)
    n0 = used.get(base, 0)
    used[base] = n0 + 1
    return _unique(lambda i: "ats-%s-%02d%s" % (base, n0 + i, ext), taken)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--include-clean", action="store_true",
                    help="\u628a\u5df2\u662f\u5c0f\u5199\u8fde\u5b57\u7b26\u89c4\u8303\u540d\u7684\u6587\u4ef6\u4e5f\u52a0 ats- \u524d\u7f00")
    ap.add_argument("--preview", type=int, default=30)
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    root = os.path.abspath(args.dir)

    clean_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*(-[0-9]{1,3})?$")
    rows, skipped = [], 0
    for dirpath, _dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root)
        parts = [] if rel_dir == "." else rel_dir.split(os.sep)
        # 注意：网页另存为的整包目录形如 "..._files"，必须按后缀判断而非全等
        if any(p.endswith("_files") or p.endswith(".files") or p.startswith(SKIP_DIR) for p in parts):
            continue
        files = sorted(filenames)
        slug = "misc" if not parts else pick_slug(parts)
        used = {}
        for fn in files:
            taken = set(f.lower() for f in files if f != fn)   # 自身即将让位，不算冲突
        for fn in files:
            stem0, ext = os.path.splitext(fn)
            if ext.lower() not in IMG_EXT:
                skipped += 1
                continue
            rel = "/".join(parts + [fn]) if parts else fn
            if stem0.startswith("ats-"):
                continue
            # 去掉前导目录/页码编号（如 04应用场景 -> 应用场景）
            stem = re.sub(r"^\d+(?=[\u4e00-\u9fff])", "", stem0)
            if clean_re.match(stem):
                # 已是规范名：仅在含 final/dup/copy/new/vN 等冗余后缀时才改
                stripped, hit = strip_redundant(stem)
                if hit:
                    # 已规范，仅去冗余后缀，保持原名结构（最小改动）；目标名冲突则加序号
                    rows.append((rel, _unique(lambda i: (
                        stripped if i == 1 else "%s-%02d" % (stripped, i)) + ext, taken)))
                elif args.include_clean:
                    rows.append((rel, _compose(slug, stem, [], used, ext, taken)))
                continue
            content, _ = base_content(stem)
            qual = []
            if re.search(r"(1x1|1000x1000)(\b|_|$)", stem, re.I):
                qual.append("1x1")
            m = re.search(r"_(\d{3,4})x(\d{3,4})(?!\d)", stem)
            if m:
                qual.append(m.group(1) + "x" + m.group(2))
            if re.search(r"\u538b\u7f29", stem):
                qual.append("compressed")
            m = re.search(r"_(\d{3})(?:px)?$", stem, re.I)
            if m:
                qual.append(m.group(1))
            rows.append((rel, _compose(slug, content, qual, used, ext, taken)))

    with open(args.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["relpath", "newname"])
        w.writerows(rows)
    print("[map]", len(rows), " [non-image skipped]", skipped)
    for r in rows[: args.preview]:
        print("   ", r[0], "->", r[1])


if __name__ == "__main__":
    main()

---
name: pepsen-split-delogo-sourcing-20261107
overview: 继续 2026-11-07 用户三条授权的未竟工作：把 09 目录混装的两款 PU 导轮拆成两个独立商品、用本地 cv2.inpaint 局部重绘去标（替代"做不了就结案"）、06/04/10 缺图由助手自行联网找同款素材。完成后同步 5 个目录文档、跑质检门禁，最后一次性汇报 4 项待授权/存疑事项。全程连续执行、中途不提问，不确定事项留到最后通知。
todos:
  - id: split-09
    content: 用 [skill:evidence-first-no-guess] 与 [skill:alibaba-listing-guard] 按图片分界把 09 拆成品A、品B 两套方案与图位
    status: completed
  - id: delogo-archive
    content: 用 [skill:asset-desensitization-preflight] 将 04/08/09 去标结果登记台账并删除批次根 4 个探针 png
    status: completed
    dependencies:
      - split-09
  - id: source-06
    content: 用 [mcp:fetch] 与 [skill:asset-desensitization-preflight] 筛选 AstraRoll 外采图去标成图补 06 主图缺口并落来源台账
    status: completed
    dependencies:
      - delogo-archive
  - id: docs-sync
    content: 用 [skill:alibaba-listing-guard] 增量升版 04/06/08/09 方案核验，10 号追加阻塞并更新检查清单与批次索引
    status: completed
    dependencies:
      - source-06
  - id: final-gate
    content: 跑 qc_slot_images/skills_sync/ux_verify，列全部路径并最后汇报 4 项待授权事项
    status: completed
    dependencies:
      - docs-sync
---


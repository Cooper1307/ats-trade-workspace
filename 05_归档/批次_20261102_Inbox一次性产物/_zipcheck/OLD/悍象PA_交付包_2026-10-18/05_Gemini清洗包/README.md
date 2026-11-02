# 悍象 PA 电动葫芦 · 清洗投喂包（Gemini 端）

> 用途：把 11 张供应商 1688 原图做「去品牌 / 去水印 / 去工厂敏感 / 去冗余叠加」的图生图清洗。
> 目标模型：**gemini.google.app（Gemini 网页/App，图片编辑）**。逐张执行，一张一次。

## 怎么用（3 步）
1. 打开 gemini.google.app，上传 `NN_xxx.jpg`（编号 NN 的那张底图）。
2. 打开同编号的 `NN_指令_xxx.txt`，把分隔线之间的**整段英文**复制粘贴发送。
3. 生成后按 txt 里的「建议输出名」保存，回填到 `05_清洗投喂包_2026-10-17/` 即可，我来重裁重排。

## 配对索引
| # | 底图 | 指令文件 | 建议输出名 |
| :- | :--- | :--- | :--- |
| 01 | `01_main-01_白底主机PA600.jpg` | `01_指令_main-01_白底主机PA600.txt` | `ats-pa600-main-clean.jpg` |
| 02 | `02_detail-02_场景图.jpg` | `02_指令_detail-02_场景图.txt` | `ats-pa600-detail-scene-clean.jpg` |
| 03 | `03_detail-04_定制图.jpg` | `03_指令_detail-04_定制图.txt` | `ats-pa600-detail-plugs-clean.jpg` |
| 04 | `04_detail-07_多角度细节图.jpg` | `04_指令_detail-07_多角度细节图.txt` | `ats-pa600-detail-multiview-clean.jpg` |
| 05 | `05_detail-09_搭配图.jpg` | `05_指令_detail-09_搭配图.txt` | `ats-pa600-detail-mounts-clean.jpg` |
| 06 | `06_detail-12_选型图.jpg` | `06_指令_detail-12_选型图.txt` | `ats-pa600-detail-select-clean.jpg` |
| 07 | `07_detail-13_试拉细节图.jpg` | `07_指令_detail-13_试拉细节图.txt` | `ats-pa600-detail-test-clean.jpg` |
| 08 | `08_detail-14_齿轮铝壳图.jpg` | `08_指令_detail-14_齿轮铝壳图.txt` | `ats-pa600-detail-gears-clean.jpg` |
| 09 | `09_detail-15_复绕电机图.jpg` | `09_指令_detail-15_复绕电机图.txt` | `ats-pa600-detail-motor-clean.jpg` |
| 10 | `10_partner-08_工厂图.jpg` | `10_指令_partner-08_工厂图.txt` | `ats-pa600-partner-factory-clean.jpg` |
| 11 | `11_partner-10_仓储图.jpg` | `11_指令_partner-10_仓储图.txt` | `ats-pa600-partner-warehouse-clean.jpg` |

## 硬要求
- **图生图编辑，不要纯文生图**（纯文生图会把产品结构画错）。Gemini 里对上传的图直接下编辑指令即可。
- **产品本体铭牌保留**：`PA600` 型号字、参数、按钮文字属产品本身，不删。
- **ATS logo 后期贴**：`ATS公司logo图.png` 只用后期图层贴，禁止让 AI 现场画 logo。
- **无依据不写**：已把 `CE认证` 等无依据声明列为必删。

## 注意
- Gemini 输出**可能不按源尺寸**（实测：方图会升清、竖长图会掉清）。回填后我按实际尺寸缩放裁切框；掉清且区域本无中文的，仍用原图高清裁切。
- 竖长图（04/05/06/07/08/09 号）**别整图重绘**，能局部重绘就只框文字区，防分隔条/构图漂移。
- `_已完成参考/` 是 01、08 两张已跑通的样张，可对照质量。

## 未进包（有意为之）
- 参数图-11：已被英文参数表取代，不投喂。
- CE 证书-05 / 证书墙-06：工厂自有证书，海外关联证书只认 ATS 主体，清洗=篡改，不使用。

## 变更
- v1（2026-10-17）：Gemini 端配对包（编号底图 + 同号指令 txt + 索引 + 参考样张）。

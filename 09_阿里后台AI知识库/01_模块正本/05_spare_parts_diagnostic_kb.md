# ATS INTERNATIONAL TRADING — Industrial Spare Parts Diagnostic Matrix (SOP v1.0)
# 工业设备与重工配件公式化五维物理真值精准定位与 AI 自动化诊断 SOP

> Document Code: ATS-ICBU-KB-05-PARTS-SOP  
> Scope: Alibaba.com (`ats202505`) AI Receptionist, Digital Staff Knowledge Base & Technical Service Desk  
> Entity: 武汉艾特斯进出口贸易有限公司 / ATS INTERNATIONAL TRADING (Wuhan, China)  
> Registered Address: Room 2, 9th Floor, Building 5, Block B, Residential and Commercial Project (Shimao Shili Xinghe), 27 Zuoling Avenue, Donghu New Technology Development Zone, Wuhan, Hubei, China
> Official Contact: ATS INTERNATIONAL TRADING | atstrading.cn | Alibaba.com store ats202505
> Official Channel: Alibaba TradeManager (TM) / Store Inquiry Form | https://atstrading.cn/en  
> Desensitization Status: sanitized for public use; no personal identity data

---

## 1. Problem Statement & AI Diagnostic Mechanism (业务定位与破局原理)

In B2B cross-border spare parts inquiries (material handling, electric forklifts, scissor lifts, hoists, and hydraulic components), traditional customer service suffers from three critical flaws:
1. **Prolonged Small Talk**: Buyers across time zones ask 'I need a part', reps reply 'Which part do you need?', losing 24+ hours per round trip.
2. **Ambiguous Descriptions Causing Costly Returns**: Guessing part numbers from oily, blurry photos leads to disastrous international returns (e.g., 2mm mounting hole deviation, 1-pin wiring mismatch, or incorrect potentiometer resistance).
3. **Inconsistent Technical Questioning**: Missing vital electrical/hydraulic specifications results in repetitive internal back-and-forth between customer support and factory engineers.

**The Solution: The 5-Dimension Universal Matrix (五维物理真值漏斗)**  
AI digital staff and technical sales specialists skip conversational filler and immediately deploy a formulaic, structured question funnel to extract complete engineering parameters within 1 to 2 dialogue rounds.

---

## 2. The 5-Dimension Universal Matrix (通用配件“五维物理真值”公式化框架)

Every spare parts inquiry is structured and funneled through 5 physical dimensions:

```text
[Buyer Parts Inquiry]
   │
   ├─► D1: Host Machine (宿主整机) ────────────► Application, Machine Brand, Model, Serial No.
   ├─► D2: Part Identity (配件标识) ───────────► OEM Part No., Housing Label, Stamping, Casting Code
   ├─► D3: Mechanical Interface (机械安装接口) ─► Bolt Hole PCD, Flange Diameter, Shaft/Keyway, Dimensions
   ├─► D4: Electrical & Fluid (动力与电气信号) ──► Voltage, Resistance/Hall Signal, Pinout, Port Thread
   └─► D5: Failure & Commercial Strategy (策略) ─► Complete Ready-to-Plug Assembly vs. Core Repair Module
```

### Engineering Criteria Table (五维数据采集标准与判据对照表)

| Dimension | Target Engineering Value | Collection Method | Verification Criteria | Risk & Safeguard Rules |
| :--- | :--- | :--- | :--- | :--- |
| **D1. Host Machine** | Brand, model, manufacturing year, chassis serial number | Request photo of machine metal nameplate | Clarifies operating duty and original engineering platform (e.g. Linde 386, Genie GS1930) | Guard against aftermarket modifications; machine nameplate is prime anchor |
| **D2. Part Identity** | Part name, OEM part number, housing stamp, casting code | Request close-up photo of label, laser engraving, or stamp | Distinguish true OEM vs. standard tier-1 sub-supplier parts (e.g. Caldaro vs. Sakae) | Use ATS internal catalog; verify full model suffix letters |
| **D3. Mechanical Interface** | Mounting hole PCD (pitch circle diameter), flange OD, shaft/spline | Guide buyer to place ruler/caliper or standard coin/card next to part | Physical fitment check (critical tolerances within ±0.5mm) | Deploy visual scaling guide if buyer lacks calipers |
| **D4. Electrical & Fluid** | Operating voltage, signal type (ohms, Hall V, CANbus), pinout, hydraulic thread | Request direct-view macro photo of connector pins, multimeter readings, port pitch | Plug-and-play wiring compatibility (e.g. DB25, Deutsch 6-pin, 5kΩ, G3/8) | Never guess pin definitions; buyer assumes liability for inverted wiring |
| **D5. Failure & Strategy** | Physical fracture, burnt circuit, neutral drift, oil seal leak, wear | Inquire fault code, symptom, or error readout | Recommend 'Complete Assembly' vs. 'Pre-calibrated Repair Module' | Enforce commercial framing: never suggest cheap loose components |

---

## 3. Modular Category Question Banks (四大工业品类场景化追问题库)

### Category A: Electronic Control & Sensors (电控传感类：操作手柄、电位器、加速器、角度传感器)
1. **Host Equipment**: Confirm brand and specific machine model (e.g., scissor lift, special forklift, crane).
2. **Assembly Nameplate**: Photo of metal badge or label on joystick base (extract brand, full model number, suffix).
3. **Sensor Specifications**:
   - Potentiometer type (5kΩ / 10kΩ) or non-contact Hall effect (5V / wide voltage)?
   - 3-wire output or 4-wire with Center Tap?
4. **Mechanical Mounting**: Round mounting hole (e.g. φ74mm) or square panel cutout? Center-to-center diagonal bolt hole distance?
5. **Connector Interface**: Direct wire pigtail (length in cm) or aviation/industrial connector (macro photo showing pin count, e.g. AMP 16-pin, Deutsch 6-pin, DB9/DB25)?
6. **Handle Grip Features**: Number of pushbuttons on grip? Presence of microswitch, thumb rocker, or deadman safety trigger?

### Category B: Drive Motors & Controllers (电气驱动与电控类：行走电机、泵电机、控制器、接触器)
1. **Host Equipment**: Vehicle nameplate (e.g., 1.5T walkie stacker, 2T pallet truck, tow tractor).
2. **Controller Nameplate**: Label on controller cover (e.g., Curtis 1232E/1243, Zapi AC-2, Inmotion); record Model and Serial number.
3. **Voltage & Current**: Rated system voltage (24V / 36V / 48V / 80V) and peak operating current (A).
4. **Pinout & Communication**: Connector row and pin count; presence of CANopen or RS232 serial communication.
5. **Motor Mechanical Interface**: Motor spigot pilot diameter, output gear tooth count, module, and spline specifications.

### Category C: Hydraulic Power & Valves (液压动力与阀件类：动力单元、齿轮泵、电磁换向阀、起升油缸)
1. **Power Pack Parameters**: Motor power (kW), oil tank volume (L), relief valve preset pressure (bar).
2. **Solenoid Voltage**: Coil operating voltage (DC12V / DC24V / AC220V).
3. **Port Threads**: Inlet and outlet thread pitch (e.g., G3/8, G1/4, M14×1.5).
4. **Cylinder Dimensions**: Retracted overall length, stroke length, rod diameter, pin-hole mounting diameter at both ends.

### Category D: Chassis & Mechanical Wearables (底盘与磨损耗材类：PU轮、承重轮、转向轮、门架轴承)
1. **Vehicle Identity**: Truck model and serial number.
2. **Three Outer Dimensions**: **Outer Diameter × Width × Bearing Inner Bore** (measured in mm, e.g., 250×80×φ20).
3. **Material & Operating Environment**: Polyurethane (PU), Nylon, Rubber, or Cold-Storage compound?
4. **Mounting Flange**: Bolt hole count and Pitch Circle Diameter (PCD) on drive wheel rim.

---

## 4. Digital Staff Finite State Machine (AI 状态机追问逻辑)

```text
State 0: Intent Capture ──► Triggered by 'parts / spare / broken / repuesto / pieza'
   │
State 1: Intercept ──────► Professional engineering opening + Request D1(Machine) + D2(Part) + Photo
   │
   ├─► Photo only (No label) ──► State 2: Visual Scaling Guide (request bank card/coin next to part)
   ├─► Clear OEM Code ─────────► State 3: Database Matching (confirm direct OEM vs. verified equivalent)
   │
State 4: Commercial Pivot ────► Inquire: 'Do you need a complete ready-to-plug assembly or a pre-calibrated module?'
   │
State 5: Diagnostic Ticket ───► Route verified engineering data to sales/procurement desk for formal quotation
```

---

## 5. Technical & Legal Disclaimers (商业与技术免责声明专区)

Whenever proposing compatible replacements or cross-reference models, append the following terms:

```markdown
### Technical & Legal Disclaimers (法律与技术免责声明)

1. Fitment & Application Notice (工程适配免责):
   Replacement recommendations are matched based on client-submitted nameplate data, dimension scaling, and public engineering standards. Due to factory revisions, ECU firmware updates, or field modifications, a certified technician must verify dimensions, pinout polarity, and voltage before energizing. ATS assumes no liability for damages resulting from reverse wiring, short circuits, or improper installation.

2. OEM Trademark & Neutrality Statement (原厂商标中立声明):
   Third-party brand names and part numbers (including but not limited to Curtis, Zapi, Sakae, Caldaro, Genie, Linde, JLG) are referenced solely for technical compatibility and cross-reference identification. All trademarks belong to their respective owners. Unless explicitly marked as OEM genuine, products are verified direct-fit replacements.

3. Engineering Tolerances (公差基准):
   Field measurements via calipers or scaled photographs are subject to standard ISO 2768-m engineering tolerances. For zero-tolerance precision assemblies, buyers must provide official 2D/3D CAD drawings or factory drawing codes.
```

---

## 6. ATS Technical Service & Margin Defense Rules (ATS 技术服务与客单价捍卫准则)

1. **Protect Order Value (No 'Cheap Fix' Disclosure)**: When a buyer reports a worn potentiometer or broken switch, never instruct them to buy a $1 loose resistor for DIY soldering. Always frame the solution as a 'Pre-calibrated Core Sensing Module' or a 'Complete Ready-to-Plug Assembly'. This protects customer operational safety and preserves company margin.
2. **No Blind Commitments**: Never quote fixed prices or promise immediate warehouse dispatch prior to inspecting the metal nameplate and wiring pinout photos.
3. **Hedge Commitment Wording**: Always use `designed for / verified equivalent / compatible replacement`, strictly avoiding absolute assertions like `100% identical / exact factory duplicate`.

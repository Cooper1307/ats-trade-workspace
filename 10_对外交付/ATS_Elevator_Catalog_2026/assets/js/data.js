/* ============================================================
   data.js — ATS 电梯维保服务与产品册数据源（层级化纯文本版）
   结构：大类 (Major Categories) -> 服务 (Services) + 产品小类与说明 (Subcategories & Descriptions) -> 代表型号与基准价 (Representative Models)
   规范：无任何商品图片，严格保留 E1 定价规则与合规红线，中英西三语全量支持
   版本制定日期：2026-10-22 | 核算基准汇率：1 USD = 6.71 CNY (USD/CNY >= 6.60)
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};

  ELVCAT.Data = {
    meta: {
    "issueDate": "2026-10-22",
    "baselineFx": 6.71,
    "fxCushion": "1.2%-1.5%",
    "floorFx": 6.6,
    "pricingPolicy": "Defensive contingency margin (+30% to +50%) applied across all spare parts"
},
    categories: [
    {
        "id": "all",
        "cn": "全部商品与服务",
        "en": "All Products & Services",
        "es": "Todos los productos y servicios",
        "desc": {
            "cn": "ATS 覆盖电梯与自动扶梯全生命周期维保备件：从电气控制主板、变频驱动专机到扶梯机械易损件、曳引主机与起重设备，提供工厂直采、阿里信保全额担保与灵活的国际物流服务。",
            "en": "ATS provides a comprehensive range of elevator and escalator maintenance components across their full lifecycle: from control boards and inverter drives to escalator mechanical wear parts, traction machines, hoisting tools, and full modernization solutions.",
            "es": "ATS cubre repuestos integrales para ascensores y escaleras mecánicas: desde tarjetas de control y variadores hasta repuestos mecánicos de desgaste, máquinas de tracción, equipos de izaje y paquetes de modernización."
        }
    },
    {
        "id": "board_ctrl",
        "cn": "电气控制与主板系统",
        "en": "Elevator Control Systems & PCB Boards",
        "es": "Sistemas de Control y Tarjetas Electrónicas",
        "desc": {
            "cn": "涵盖货梯、传菜梯、别墅梯与客梯核心控制主板及液压泵站控制模块；采用全插拔防误插端子设计，空运订单强制拔除纽扣电池以符合航空安全；随箱附赠英西双语现场接线图与 pinout 指针指南。",
            "en": "Covers core control boards and hydraulic controller modules for freight lifts, dumbwaiters, villa elevators, and passenger lifts. Features pluggable green terminal blocks, lithium/coin-battery-free design for air express compliance, and printed bilingual wiring/pinout schematics in every box.",
            "es": "Tarjetas de control principal y módulos de comando hidráulico para montacargas, montaplatos y ascensores de pasajeros. Conectores extraíbles, sin baterías de botón para envíos aéreos seguros y diagramas de conexión bilingües en caja."
        },
        "services": [
            {
                "id": "s_pcb_test",
                "icon": "board",
                "name": {
                    "cn": "主板参数预烧录与通电测试服务",
                    "en": "PCB Pre-programming & Power-On Testing",
                    "es": "Preprogramación de Parámetros y Pruebas en Banco"
                },
                "desc": {
                    "cn": "根据买家现场梯型、层站数与平层传感器常开/常闭定义，出厂前完成固件烧录与逻辑验证，提供测试回执视频。",
                    "en": "Factory firmware flashing and logic validation tailored to the buyer shaft stops, floor sensors (NO/NC), and leveling parameters before dispatch, accompanied by test bench video.",
                    "es": "Programación de firmware y validación lógica en fábrica según paradas, sensores de nivelación (NA/NC) y parámetros del comprador antes del despacho con video de prueba."
                }
            },
            {
                "id": "s_pcb_diag",
                "icon": "board",
                "name": {
                    "cn": "接线端子定义转接与远程排障",
                    "en": "Pinout Mapping & Remote Troubleshooting",
                    "es": "Diagramas de Conexión y Diagnóstico Remoto"
                },
                "desc": {
                    "cn": "针对老旧停产控制箱提供端子对照定义转换图，工程师在线指导门联锁、安全回路与超速保护接线调试。",
                    "en": "Provides terminal definition conversion schematics for discontinued legacy controllers, with online engineer guidance for safety loops and door interlocks.",
                    "es": "Entrega diagramas de equivalencia para controladores obsoletos, con asistencia técnica remota para circuitos de seguridad y enclavamientos de puertas."
                }
            }
        ],
        "subcategories": [
            {
                "id": "sub_freight_ctrl",
                "name": {
                    "cn": "货梯与杂物梯通用控制主板",
                    "en": "Universal Freight & Cargo Lift Control Boards",
                    "es": "Tarjetas de Control para Montacargas y Montaplatos"
                },
                "desc": {
                    "cn": "适用于1~6层外控式货梯、导轨式升降平台与传菜梯，支持开门联动、平层/急停/极限双保护回路，配导轨式固定底座与插拔端子。",
                    "en": "Designed for 1-6 stop external freight lifts, guide rail cargo hoists, and dumbwaiters. Features door interlock linkage, dual safety stop loops, and DIN-rail mounting base.",
                    "es": "Para montacargas exteriores de 1 a 6 paradas, plataformas de carga y montaplatos. Incluye enclavamiento de puertas, lazo de seguridad doble y base para riel DIN."
                },
                "highlights": {
                    "cn": "防误插端子 · 宽电压设计 · 即装即用",
                    "en": "Pluggable terminals · Wide voltage · Ready to install",
                    "es": "Terminales enchufables · Voltaje amplio · Listo para instalar"
                },
                "productIds": [
                    "fsz"
                ]
            },
            {
                "id": "sub_villa_ctrl",
                "name": {
                    "cn": "别墅梯与客梯一体化微机控制器",
                    "en": "Villa & Passenger Lift Intelligent Controllers",
                    "es": "Controladores Inteligentes para Ascensores Residenciales"
                },
                "desc": {
                    "cn": "适用于多层客梯与高端别墅梯，集成智能调度与故障自诊断，宽电压抗干扰设计，出厂预调参数，免纽扣电池航空合规直发。",
                    "en": "Engineered for multi-floor passenger and villa elevators. Integrated dispatch logic, fault self-diagnostics, anti-interference design, and compliant coin-battery-free air shipping.",
                    "es": "Para ascensores de pasajeros y residenciales multifamiliares. Lógica de despacho integrada, autodiagnóstico de fallas y despacho aéreo seguro sin baterías."
                },
                "highlights": {
                    "cn": "微机调度 · 故障自检 · 航空合规",
                    "en": "Microcomputer dispatch · Auto diagnostic · Air cargo safe",
                    "es": "Control por microcomputadora · Autodiagnóstico · Envío aéreo seguro"
                },
                "productIds": [
                    "ec500"
                ]
            },
            {
                "id": "sub_hyd_ctrl",
                "name": {
                    "cn": "液压升降平台专用防挤压控制器",
                    "en": "Hydraulic Lift Anti-Crush Control Modules",
                    "es": "Módulos Anti-Aplastamiento para Plataformas Hidráulicas"
                },
                "desc": {
                    "cn": "专为液压泵站与剪叉平台设计，支持电动推杆、压力变送器信号检测与下降防挤压安全联锁保护。",
                    "en": "Specifically built for hydraulic power units and scissor lifts. Interfaces with electric pushrods, pressure transducers, and anti-crush safety cut-offs.",
                    "es": "Especial para centrales hidráulicas y plataformas de tijera. Conexión con actuadores, transductores de presión y corte de seguridad anti-aplastamiento."
                },
                "highlights": {
                    "cn": "压力检测 · 推杆联动 · 安全防坠",
                    "en": "Pressure sensing · Actuator linkage · Anti-fall safety",
                    "es": "Sensado de presión · Enlace con actuador · Seguridad anti-caída"
                },
                "productIds": [
                    "hyd"
                ]
            },
            {
                "id": "sub_board_acc",
                "name": {
                    "cn": "呼梯显示板与楼层指示器配件",
                    "en": "Call Display Boards & Indicator Modules",
                    "es": "Tarjetas de Visualización y Módulos Indicadores"
                },
                "desc": {
                    "cn": "包含十进制与 BCD 码数码管显示板、点阵发光板、到站钟蜂鸣报警模块及配线辅助接插件。",
                    "en": "Covers decimal and BCD seven-segment display boards, LED dot matrices, arrival chimes, and wire harness terminal accessories.",
                    "es": "Incluye tarjetas de display BCD/decimal de 7 segmentos, matrices de puntos LED, timbres de llegada y conectores auxiliares."
                },
                "highlights": {
                    "cn": "高亮显示 · 兼容多协议 · 耐用稳定",
                    "en": "High brightness · Multi-protocol compatible · Durable",
                    "es": "Alta luminosidad · Compatible multiprotocolo · Robusto"
                },
                "productIds": []
            }
        ]
    },
    {
        "id": "vfd_drive",
        "cn": "变频驱动与电梯专机",
        "en": "Variable Frequency Drives (VFD) & Inverters",
        "es": "Variadores de Frecuencia (VFD) y Gabinetes Integrados",
        "desc": {
            "cn": "汇集电梯专用一体化驱动器与重载矢量变频器，兼容 Monarch 默纳克 NICE3000、K-DRIVE KD700 及主流异步/永磁同步主机；针对 200-240V/380V 多制式电网，提供成熟的平层精度调校与现场替换技术支持。",
            "en": "Integrated elevator-dedicated inverters and heavy-duty vector drives compatible with Monarch NICE3000, K-DRIVE KD700, and leading asynchronous/PMSM gearless traction motors. Configured for 200-240V and 380V grids with direct field leveling tuning support.",
            "es": "Variadores vectoriales y gabinetes integrados dedicados para tracción síncrona y asíncrona (Monarch NICE3000, K-DRIVE KD700). Diseñados para redes 220V trifásicas y 380V con soporte técnico de nivelación."
        },
        "services": [
            {
                "id": "s_vfd_sizing",
                "icon": "vfd",
                "name": {
                    "cn": "驱动器功率与电网制式选型校核",
                    "en": "Drive Sizing & Grid Voltage Matching",
                    "es": "Cálculo de Potencia y Adecuación de Red"
                },
                "desc": {
                    "cn": "根据买家所在国电网（如拉美 220V 三相 / 欧洲 380V-400V）与主机额定电流核算驱动冗余，避免起动过流跳闸。",
                    "en": "Verifies drive current headroom against target country grid voltages (e.g. LatAm 220V 3-phase vs Europe 380-400V) to prevent start-up overcurrent trips.",
                    "es": "Verifica la capacidad de corriente según la red local (220V trifásica en LatAm vs 380V en Europa) para evitar disparos por sobrecorriente al arranque."
                }
            },
            {
                "id": "s_vfd_macro",
                "icon": "vfd",
                "name": {
                    "cn": "抱闸时序与平层曲线宏参数预设",
                    "en": "Brake Timing & S-Curve Macro Setup",
                    "es": "Configuración de Tiempos de Freno y Curvas S"
                },
                "desc": {
                    "cn": "出厂写入抱闸开启延时、加减速 S 曲线与零速力矩保持参数，保障乘梯无顿挫感与平层零落差。",
                    "en": "Pre-configures mechanical brake release timing, jerk-free S-curve deceleration, and zero-speed holding torque for smooth riding.",
                    "es": "Preprogramación de tiempos de apertura de freno, curvas S suaves de aceleración y par a velocidad cero para nivelación exacta."
                }
            }
        ],
        "subcategories": [
            {
                "id": "sub_vfd_dedicated",
                "name": {
                    "cn": "电梯专用高性能重载矢量变频器",
                    "en": "Elevator Dedicated Heavy-Duty Vector Inverters",
                    "es": "Variadores Vectoriales de Alto Rendimiento para Elevación"
                },
                "desc": {
                    "cn": "覆盖 3.7kW~18.5kW（含 7.5kW/10HP 黄金功率段），内置抱闸逻辑控制、起动转矩补偿、零速悬停与超载自保护。",
                    "en": "Spans 3.7kW to 18.5kW ratings (featuring the 7.5kW/10HP golden range). Features integrated brake sequencing, roll-back prevention, and overload safety.",
                    "es": "Rango de 3.7kW a 18.5kW (incluyendo el estándar de 7.5kW/10HP). Secuencia de freno integrada, prevención de retroceso y protección contra sobrecarga."
                },
                "highlights": {
                    "cn": "7.5kW/10HP 黄金段 · 抱闸逻辑 · 零速悬停",
                    "en": "7.5kW/10HP core rating · Brake sequencing · Zero-speed hold",
                    "es": "Rango clave 7.5kW/10HP · Secuencia de freno · Par en parada"
                },
                "productIds": [
                    "kdrive"
                ]
            },
            {
                "id": "sub_vfd_integrated",
                "name": {
                    "cn": "一体化电梯专机与驱控集成系统",
                    "en": "Integrated Drive & Control Elevator Cabinets",
                    "es": "Gabinetes Integrados de Maniobra y Tracción"
                },
                "desc": {
                    "cn": "默纳克 NICE3000、新时达及同级驱控一体机，逻辑控制与变频驱动高度集成，减少机房布线达 60%，支持多段曲线平层。",
                    "en": "Monarch NICE3000 and equivalent integrated controllers combining logic and vector driving into one cabinet, cutting machine room wiring by up to 60%.",
                    "es": "Monarch NICE3000 y equivalentes que integran control lógico y tracción en un solo gabinete, reduciendo el cableado de sala de máquinas hasta un 60%."
                },
                "highlights": {
                    "cn": "高度集成 · 减少60%布线 · 行业标杆方案",
                    "en": "Highly integrated · 60% less wiring · Industry benchmark",
                    "es": "Alta integración · 60% menos cables · Estándar de la industria"
                },
                "productIds": [
                    "nice3000"
                ]
            }
        ]
    },
    {
        "id": "esc_wear",
        "cn": "自动扶梯运转与机械易损件",
        "en": "Escalator Drive & Mechanical Wear Components",
        "es": "Repuestos de Desgaste para Escaleras Mecánicas",
        "desc": {
            "cn": "提供扶手带（标准截面与 C 型闭口）、高耐磨聚氨酯包胶滚轮、梯级踏板、梯级链与驱动轮等全套商用维保配件；实测米数激光核验，熏蒸木箱或控制单箱毛重在 50 KG 以内走快件绿色通道。",
            "en": "Supplies commercial escalator wear components including vulcanized handrails (standard & C-profile), polyurethane-coated step rollers, aluminum alloy steps, return step chains, and machined heavy drive pulleys. Measured by verified millimeters, packed in ISPM15 crates or <50 KG express cartons.",
            "es": "Componentes de desgaste para escaleras mecánicas y rampas: pasamanos vulcanizados continuos, rodillos de poliuretano, peldaños de aluminio, cadenas de retorno y poleas pesadas mecanizadas. Despachos <50 KG para canal courier rápido."
        },
        "services": [
            {
                "id": "s_esc_measure",
                "icon": "chain",
                "name": {
                    "cn": "异型易损件尺寸测绘与图纸比对",
                    "en": "Wear Part Dimensioning & Cross-Referencing",
                    "es": "Cotejo Dimensional y Verificación de Planos"
                },
                "desc": {
                    "cn": "针对停产老旧扶梯零部件，通过买家提供的轴承内径、滚轮外径、齿板节距实测照片，匹配高耐磨工程塑料模具。",
                    "en": "Precision cross-referencing for obsolete escalator parts using customer bore/diameter/tooth-pitch measurements to match durable tooling.",
                    "es": "Identificación precisa de repuestos obsoletos mediante cotas de eje, diámetro exterior y paso de dientes para garantizar compatibilidad."
                }
            },
            {
                "id": "s_esc_vulcan",
                "icon": "belt",
                "name": {
                    "cn": "扶手带周长激光核验与闭环硫化",
                    "en": "Handrail Laser Length Sizing & Vulcanization",
                    "es": "Vulcanizado Continuo y Calibración de Pasamanos"
                },
                "desc": {
                    "cn": "按扶梯实际梯路定做连续闭环硫化扶手带，钢丝骨架均匀受力，出厂经疲劳拉伸试验，杜绝现场搭接断裂风险。",
                    "en": "Custom continuous endless vulcanized handrails with embedded high-tensile steel cords, fatigue-tested before export to eliminate field splice failures.",
                    "es": "Pasamanos vulcanizados continuos con alma de acero de alta resistencia, probados contra fatiga para evitar empalmes en obra."
                }
            }
        ],
        "subcategories": [
            {
                "id": "sub_esc_handrails",
                "name": {
                    "cn": "自动扶梯与人行道扶手带总成",
                    "en": "Escalator & Moving Walk Handrails",
                    "es": "Pasamanos para Escaleras Mecánicas y Rampas"
                },
                "desc": {
                    "cn": "采用耐候型聚氨酯与高强抗拉钢丝骨架，覆盖标准C型截面与斜坡人行道型，抗紫外线、耐油脂腐蚀，保障稳定同步运行。",
                    "en": "Weather-resistant polyurethane with embedded high-tensile steel cords. Covers standard C-profiles and inclined moving walk profiles.",
                    "es": "Poliuretano resistente a la intemperie con cables de acero de alta resistencia. Perfiles C estándar y para rampas móviles."
                },
                "highlights": {
                    "cn": "高抗拉钢丝芯 · C型闭口 · 激光测长",
                    "en": "High-tensile steel core · C-profile · Laser verified",
                    "es": "Alma de acero · Perfil C continuo · Medición láser"
                },
                "productIds": [
                    "sjechand",
                    "chand"
                ]
            },
            {
                "id": "sub_esc_rollers",
                "name": {
                    "cn": "聚氨酯梯级轮、导向轮与承重轴承轮",
                    "en": "Polyurethane Step Rollers & Guide Wheels",
                    "es": "Rodillos de Peldaño en Poliuretano y Rodamientos"
                },
                "desc": {
                    "cn": "采用高回弹聚氨酯包胶轮体，内嵌深沟球轴承（如6204-2RS），动平衡优良，运转噪音低，有效降低轨道磨损。",
                    "en": "High-rebound polyurethane tire bonded to deep-groove ball bearings (e.g. 6204-2RS). Quiet operation and extended track lifespan.",
                    "es": "Banda de poliuretano de alta resiliencia vulcanizada sobre rodamientos rígidos (ej. 6204-2RS). Marcha silenciosa y bajo desgaste."
                },
                "highlights": {
                    "cn": "耐磨PU包胶 · 6204-2RS · 低噪音动平衡",
                    "en": "Wear-resistant PU · 6204-2RS · Low noise balanced",
                    "es": "Poliuretano antidesgaste · 6204-2RS · Marcha silenciosa"
                },
                "productIds": [
                    "r6204"
                ]
            },
            {
                "id": "sub_esc_steps",
                "name": {
                    "cn": "铝合金梯级踏板与不锈钢人行道踏板",
                    "en": "Escalator Steps & Stainless Walkway Pallets",
                    "es": "Peldaños de Aluminio y Paletas Inoxidables"
                },
                "desc": {
                    "cn": "600mm / 800mm / 1000mm 铝合金高压压铸梯级与不锈钢人行道踏板，适配康力、西子奥的斯、通力、申龙、梅轮等主流梯型。",
                    "en": "Die-cast aluminum steps and stainless pallets (600/800/1000mm) compatible with Canny, Xizi Otis, KONE, Shenlong, and Meilun escalators.",
                    "es": "Peldaños de fundición de aluminio y paletas inoxidables (600/800/1000mm) para Canny, Xizi Otis, KONE, Shenlong y Meilun."
                },
                "highlights": {
                    "cn": "压铸一体成型 · 三边黄边警示 · 承载合规",
                    "en": "Die-cast integrated · 3 yellow safety borders · Compliant",
                    "es": "Fundición en una pieza · 3 franjas amarillas · Normado"
                },
                "productIds": [
                    "pedal"
                ]
            },
            {
                "id": "sub_esc_chains",
                "name": {
                    "cn": "梯级驱动链条与压紧链总成",
                    "en": "Step Chains & Drive Transmission Chains",
                    "es": "Cadenas de Peldaños y Cadenas de Tracción"
                },
                "desc": {
                    "cn": "高强度合金钢热处理滚子链、主驱动链、压紧链与回转链，节距精准，抗疲劳断裂，保障平稳无顿挫运行。",
                    "en": "Heat-treated alloy steel roller chains, main drive chains, tensioning chains, and turnaround chains engineered for zero-jerk operation.",
                    "es": "Cadenas de rodillos en acero aleado tratado térmicamente, cadenas principales y de retorno para tracción uniforme sin tirones."
                },
                "highlights": {
                    "cn": "合金热处理 · 精密节距 · 抗疲劳拉伸",
                    "en": "Alloy heat treated · Precision pitch · Fatigue resistant",
                    "es": "Tratamiento térmico · Paso exacto · Resistente a la fatiga"
                },
                "productIds": [
                    "chain"
                ]
            },
            {
                "id": "sub_esc_combs",
                "name": {
                    "cn": "扶梯安全梳齿板与导向支架组件",
                    "en": "Escalator Comb Plates & Safety Guides",
                    "es": "Placas Portapeines y Guías de Seguridad"
                },
                "desc": {
                    "cn": "扶梯出入口安全第一道防线，高韧性塑胶齿块与铝合金承重板，带有安全触点联动槽，异物卡入即刻停梯。",
                    "en": "Primary safety barrier at boarding zones: high-impact plastic teeth and aluminum backing plates with micro-switch trip cut-outs.",
                    "es": "Primera barrera de seguridad en embarques: peines plásticos de alto impacto y placas de aluminio con disparo de microinterruptor."
                },
                "highlights": {
                    "cn": "安全互锁 · 防夹保护 · 易拆装替换",
                    "en": "Safety interlock · Anti-trap protection · Easy swap",
                    "es": "Interbloqueo de seguridad · Anti-atrapamiento · Fácil recambio"
                },
                "productIds": [
                    "guide"
                ]
            },
            {
                "id": "sub_esc_pulleys",
                "name": {
                    "cn": "扶手带驱动摩擦轮与大传动链轮",
                    "en": "Handrail Friction Drive Wheels & Large Sprockets",
                    "es": "Poleas de Fricción de Pasamanos y Ruedas Dentadas"
                },
                "desc": {
                    "cn": "特种耐磨天然橡胶复合轮缘，高摩擦系数传动，防止扶手带打滑脱轨，保持与梯级运行速率绝对同步。",
                    "en": "Wear-resistant rubber composite rims delivering high-friction grip to eliminate handrail slip and ensure step synchronization.",
                    "es": "Ruedas de fricción recubiertas en caucho de alto coeficiente para evitar patinamiento y sincronizar velocidad con peldaños."
                },
                "highlights": {
                    "cn": "高摩擦配方 · 刚度动平衡 · 杜绝打滑",
                    "en": "High friction rubber · Dynamic balance · No slipping",
                    "es": "Caucho de alta fricción · Balanceo dinámico · Sin patinar"
                },
                "productIds": [
                    "pulley"
                ]
            }
        ]
    },
    {
        "id": "traction_hoist",
        "cn": "曳引系统与井道起重安装",
        "en": "Traction Machines & Hoisting Equipment",
        "es": "Máquinas de Tracción y Equipos de Izaje en Pozo",
        "desc": {
            "cn": "包含无齿轮永磁同步（PMSM）曳引机、替换用定子线圈及井道施工专用 1-2 吨长链电动葫芦；对无原厂授权部件均规范标注为“建议替换型号”，真实严谨，配备完整的机械安装图纸与电气工况确认。",
            "en": "Includes PMSM gearless traction machines, replacement stator coils, and 1-2 ton long-chain hoists (20-30m dual chain) engineered for shaft installation and car/counterweight rigging. Unofficial replacement units are strictly denoted as proposed replacement models.",
            "es": "Máquinas de tracción PMSM sin engranajes, estátors de bobinado y polipastos eléctricos de cadena (1-2 T, 20-30 m) para montaje e izaje en pozo. Denominados estrictamente como modelos de reemplazo propuestos."
        },
        "services": [
            {
                "id": "s_trac_sizing",
                "icon": "machine",
                "name": {
                    "cn": "曳引主机载荷、速比与槽型校核",
                    "en": "Traction Load Sizing & Sheave Groove Verification",
                    "es": "Cálculo de Carga de Tracción y Gargantas de Polea"
                },
                "desc": {
                    "cn": "按客梯载重（630kg-1000kg）、梯速（1.0-2.5m/s）及 2:1/1:1 曳引比验算抱闸力矩与钢丝绳比压，出具选型报告。",
                    "en": "Calculates required brake torque and rope specific pressure based on rated load (630-1000kg), speed, and roping ratio (2:1/1:1).",
                    "es": "Calcula el par de freno y la presión específica de cables según carga útil (630-1000kg), velocidad y suspensión (2:1 / 1:1)."
                }
            },
            {
                "id": "s_trac_crate",
                "icon": "machine",
                "name": {
                    "cn": "重载设备出口熏蒸木箱封装与防锈处理",
                    "en": "ISPM-15 Wooden Crating & Anti-Corrosion Packing",
                    "es": "Embalaje de Madera Tratada ISPM-15 y Anticorrosión"
                },
                "desc": {
                    "cn": "主机及定子表面加涂气相防锈油，高强度螺栓底座固定于 IPPC 熏蒸复合木箱，满足海运拼箱 45 天无潮蚀。",
                    "en": "Heavy machines coated with VCI anti-rust oil and bolt-secured in IPPC-compliant ISPM-15 crates for 45-day ocean transit protection.",
                    "es": "Equipos tratados con aceite inhibidor de corrosión VCI y apernados a cajas de madera tratada bajo norma IPPC para tránsito marítimo."
                }
            }
        ],
        "subcategories": [
            {
                "id": "sub_trac_gearless",
                "name": {
                    "cn": "永磁同步无齿轮曳引机总成",
                    "en": "PMSM Gearless Traction Machines",
                    "es": "Máquinas de Tracción PMSM Sin Engranajes"
                },
                "desc": {
                    "cn": "紧凑薄型无机房结构，高效节能，运行噪音低于 50dB，免更换润滑油（建议替换型号，中性规范标注）。",
                    "en": "Compact pancake and slimline machine-room-less (MRL) design. Highly energy efficient with silent operation <50dB. Denoted strictly as proposed replacement models.",
                    "es": "Diseño ultra compacto para ascensores con o sin sala de máquinas. Ahorro energético y operación silenciosa <50dB. Identificados como modelo de reemplazo propuesto."
                },
                "highlights": {
                    "cn": "PMSM 节能 · 无机房适用 · 建议替换型号",
                    "en": "PMSM efficient · MRL ready · Proposed replacement",
                    "es": "Eficiencia PMSM · Apto sin sala · Reemplazo propuesto"
                },
                "productIds": [
                    "frd27m",
                    "otismachine"
                ]
            },
            {
                "id": "sub_trac_stator",
                "name": {
                    "cn": "曳引机定子线圈与电机备件",
                    "en": "Traction Motor Stators & Rewound Coils",
                    "es": "Estátors Rebobinados y Repuestos de Motor"
                },
                "desc": {
                    "cn": "高品质无氧铜绕组真空浸漆定子，绝缘等级达 H 级，耐温抗老化，支持原厂规格同级重绕替换。",
                    "en": "Class-H insulated vacuum-pressure impregnated stators wound with oxygen-free copper. Restores traction motor duty cycle.",
                    "es": "Estátors impregnados al vacío con cobre libre de oxígeno y aislamiento térmico clase H para restauración de motores de tracción."
                },
                "highlights": {
                    "cn": "H级绝缘 · 无氧铜线组 · 真空压力浸漆",
                    "en": "Class-H insulation · Oxygen-free copper · VPI treated",
                    "es": "Aislamiento Clase H · Cobre sin oxígeno · Tratamiento VPI"
                },
                "productIds": [
                    "otisstator"
                ]
            },
            {
                "id": "sub_trac_hoist",
                "name": {
                    "cn": "井道施工安装专用长链电动葫芦",
                    "en": "Shaft Installation Heavy-Duty Chain Hoists",
                    "es": "Polipastos Eléctricos de Cadena para Montaje en Pozo"
                },
                "desc": {
                    "cn": "额定载荷 1T~2T，配 20m~30m 淬火双链条、上下双向限位行程开关与工业无线手柄，专用于井道内轿厢吊装与对重组装。",
                    "en": "1-2 Ton capacity with 20-30m hardened dual alloy chains, upper/lower limit cut-off switches, and industrial remote for shaft rigging.",
                    "es": "Capacidad 1-2 T con cadenas gemelas templadas de 20-30m, finales de carrera superior/inferior y control remoto para izaje en pozo."
                },
                "highlights": {
                    "cn": "1-2吨载荷 · 20-30m淬火双链 · 双向上极限位",
                    "en": "1-2 Ton rating · 20-30m dual chain · Dual limit switch",
                    "es": "Capacidad 1-2 T · Cadena 20-30m · Final de carrera doble"
                },
                "productIds": [
                    "hoist"
                ]
            },
            {
                "id": "sub_trac_acc",
                "name": {
                    "cn": "导轨润滑油杯与极限安全开关",
                    "en": "Guide Rail Lubricators & Limit Switches",
                    "es": "Aceiteras de Riel y Finales de Carrera de Seguridad"
                },
                "desc": {
                    "cn": "自动重力与毛毡吸附导轨滴油润滑器、重锤导向管、电梯强迫换速开关及底坑终端极限限位开关。",
                    "en": "Gravity felt-wick rail lubricators, counterweight guide tubes, forced slowdown limit switches, and terminal safety switches.",
                    "es": "Aceiteras de mecha para lubricación de rieles, tubos guía de contrapeso y finales de carrera para desaceleración forzada."
                },
                "highlights": {
                    "cn": "均匀导向润滑 · 灵敏急停断开 · 工业级防护",
                    "en": "Uniform rail lubrication · Instant stop · Industrial rating",
                    "es": "Lubricación uniforme de riel · Parada instantánea · Uso rudo"
                },
                "productIds": []
            }
        ]
    },
    {
        "id": "door_comm",
        "cn": "门机系统、轿厢操纵与应急通信",
        "en": "Door Operators, Operating Panels & Intercoms",
        "es": "Operadores de Puerta, Botoneras y Comunicación",
        "desc": {
            "cn": "涵盖不锈钢 LOP 厅外召唤盒、COP 轿厢操纵箱、门机控制器与安全联锁套件；配备受限物理钥匙锁与高寿命微动按钮，与 ATS 控制系统实现端对端免破线即插即用，显著降低公共与住宅梯改造成本。",
            "en": "Encompasses stainless steel Landing Operating Panels (LOP), Car Operating Panels (COP), door operators, and safety interlocks. Equipped with restricted physical keys, long-life illuminated buttons, and plug-and-play wiring matching ATS control modules.",
            "es": "Botoneras de pasillo LOP en acero inoxidable 304, botoneras de cabina COP, operadores de puerta y enclavamientos de seguridad. Conexión directa plug-and-play con tarjetas de control ATS."
        },
        "services": [
            {
                "id": "s_cop_custom",
                "icon": "board",
                "name": {
                    "cn": "操纵面板激光打标、开孔与盲文定制",
                    "en": "Panel Laser Cut-Out, Etching & Braille Customization",
                    "es": "Corte Láser, Grabado de Logotipos y Sistema Braille"
                },
                "desc": {
                    "cn": "支持买家根据建筑层标定制按键文字、客户公司 Logo 激光雕刻、残障人士标准凸起盲文及特种门禁刷卡开孔。",
                    "en": "Customized floor legends, customer logo laser etching, standard tactile Braille markings, and access control reader cutouts.",
                    "es": "Personalización de leyendas de pisos, grabado láser de marca corporativa, caracteres Braille normalizados y ranuras para control de acceso."
                }
            },
            {
                "id": "s_door_wiring",
                "icon": "board",
                "name": {
                    "cn": "门机改造接线图与转接方案设计",
                    "en": "Door Operator Retrofit Schematics",
                    "es": "Diagramas de Interconexión de Operadores de Puerta"
                },
                "desc": {
                    "cn": "为老旧交流门机替换为永磁变频门机提供开门力矩、门刀伸缩行程与关门防夹安全触点转接指南。",
                    "en": "Provides torque curve matching, mechanical vane travel schematics, and re-opening safety loop integration for PMSM door operator upgrades.",
                    "es": "Guías de cableado para actualizar operadores AC obsoletos a operadores PMSM síncronos con ajuste de torque y lazo de reapertura."
                }
            }
        ],
        "subcategories": [
            {
                "id": "sub_door_lop",
                "name": {
                    "cn": "厅外外呼盒 (LOP) 与召唤面板",
                    "en": "Landing Operating Panels (LOP) & Stations",
                    "es": "Botoneras de Pasillo (LOP) y Placas de Llamada"
                },
                "desc": {
                    "cn": "304拉丝不锈钢抗指纹面板，集成7段数码管/点阵楼层显示器、应急警铃、钥匙开关与盲文微动按钮。",
                    "en": "Brushed AISI 304 stainless steel surface mount and flush panels. Equipped with LED indicators, emergency bells, and Braille buttons.",
                    "es": "Placas en acero inoxidable AISI 304 cepillado. Equipadas con display LED de posición, botón de alarma y pulsadores Braille."
                },
                "highlights": {
                    "cn": "304拉丝不锈钢 · 窄边设计 · 24V微动按键",
                    "en": "AISI 304 stainless · Slim profile · 24V microswitches",
                    "es": "Inox AISI 304 · Perfil angosto · Pulsadores 24V"
                },
                "productIds": [
                    "lop"
                ]
            },
            {
                "id": "sub_door_cop",
                "name": {
                    "cn": "轿厢操纵箱 (COP) 与集成按键面板",
                    "en": "Car Operating Panels (COP) & In-Car Stations",
                    "es": "Botoneras de Cabina (COP) y Paneles Integrados"
                },
                "desc": {
                    "cn": "全高壁挂式或嵌入式轿厢操纵面板，含超载/满载显示、通风照明开关、消防运行钥匙锁与对讲机麦克风孔。",
                    "en": "Full-height or wall-mount car operating panels featuring overload indicators, fan/light toggles, fireman switches, and intercom slots.",
                    "es": "Paneles de cabina completos o de aplicar con indicación de sobrecarga, interruptor de luz/ventilador, llave de bomberos e intercomunicador."
                },
                "highlights": {
                    "cn": "集成消防开关 · 点阵楼显 · 模块化端子",
                    "en": "Fireman toggle · Dot matrix display · Modular wiring",
                    "es": "Llave de bomberos · Display matriz · Conexión modular"
                },
                "productIds": [
                    "cop"
                ]
            },
            {
                "id": "sub_door_curtain",
                "name": {
                    "cn": "红外线多光束电梯安全光幕",
                    "en": "Infrared Multi-Beam Door Safety Light Curtains",
                    "es": "Cortinas de Seguridad Fotoeléctricas Infrarrojas"
                },
                "desc": {
                    "cn": "微科/通达通用型数十至百余对红外光束密集交叉扫描，探测高度覆盖门洞全行程，强光自适应防误报，异物遮挡即刻开门。",
                    "en": "Dense cross-scanning multi-beam infrared light curtain covering full entrance height. Ambient light immune, triggering immediate door reopening upon obstruction.",
                    "es": "Barrera de múltiples haces infrarrojos densos que cubre toda la apertura de puerta. Inmune a luz parásita con reapertura instantánea ante obstáculos."
                },
                "highlights": {
                    "cn": "密集光束交叉 · 全行程防夹 · 强光抗扰",
                    "en": "Dense beams · Full door coverage · Sunlight immune",
                    "es": "Haces densos · Cobertura completa · Inmune a la luz"
                },
                "productIds": []
            },
            {
                "id": "sub_door_operator",
                "name": {
                    "cn": "变频永磁门机总成与层门联动锁",
                    "en": "PMSM Door Operators & Landing Interlocks",
                    "es": "Operadores de Puerta PMSM y Enclavamientos"
                },
                "desc": {
                    "cn": "变频同步带传动，闭环编码器反馈，开关门加减速平稳柔和，具备遇阻反弹自保护与机械联锁门刀。",
                    "en": "Synchronous belt drive with encoder closed-loop control. Smooth variable-speed door movement, obstruction bounce-back, and door clutch interlocks.",
                    "es": "Transmisión por correa sincrónica con lazo cerrado por encoder. Movimiento suave, reapertura por esfuerzo y espadín de arrastre."
                },
                "highlights": {
                    "cn": "永磁变频调速 · 遇阻柔和反弹 · 机械联锁可靠",
                    "en": "PMSM variable speed · Obstacle bounce · Sturdy clutch",
                    "es": "Velocidad variable PMSM · Rebote suave · Espadín robusto"
                },
                "productIds": []
            }
        ]
    },
    {
        "id": "retrofit_kits",
        "cn": "旧梯现代化改造与一站式维保服务",
        "en": "Modernization Packages & Technical Support",
        "es": "Kits de Modernización y Servicios Integrales",
        "desc": {
            "cn": "面向老旧梯与停产机型量身定制的“主板+变频器+按钮”一体化改造电气包，以及全球稀缺配件寻源、按图打样开模和国际清关物流方案；帮助海外维保商以最低改造成本重获设备可靠性。",
            "en": "Turnkey electrical modernization packages (Controller Board + Inverter + COP/LOP) for aging or discontinued elevators, along with global hard-to-find part sourcing, custom drawing manufacturing, and door-to-door customs logistics support.",
            "es": "Paquetes completos de modernización eléctrica (Tarjeta + Variador + Botoneras) para ascensores obsoletos, búsqueda global de repuestos descatalogados, fabricación a medida según plano y soporte logístico de importación."
        },
        "services": [
            {
                "id": "s_turnkey_mod",
                "icon": "board",
                "name": {
                    "cn": "老旧电梯电气全套现代化改造方案",
                    "en": "Turnkey Electrical Modernization Packages",
                    "es": "Paquetes Llave en Mano de Modernización Eléctrica"
                },
                "desc": {
                    "cn": "整套替换继电器旧柜，换装一体化微机控制柜、新随行电缆与井道感应开关，工期短见效快。",
                    "en": "Complete replacement of aging relay cabinets with integrated microcomputer controllers, high-flex traveling cables, and bistable magnetic sensors.",
                    "es": "Reemplazo integral de tableros a relés obsoletos por gabinetes microprocesados integrados, cable viajero flexible y sensores biestables."
                }
            },
            {
                "id": "s_hyd_safety",
                "icon": "board",
                "name": {
                    "cn": "液压升降平台防坠与安全阀改造",
                    "en": "Hydraulic Safety & Burst Valve Retrofits",
                    "es": "Actualización de Seguridad y Válvulas Paracaídas Hidráulicas"
                },
                "desc": {
                    "cn": "加装单向防爆裂阀、防坠安全钳与压力感应切断装置，消除升降平台管道破裂坠落风险。",
                    "en": "Retrofits pipe burst safety valves, progressive safety gears, and overload pressure switches to prevent hydraulic platform dropping.",
                    "es": "Instalación de válvulas paracaídas contra rotura de mangueras, cuñas de frenado progresivo y presostatos de corte por sobrepresión."
                }
            },
            {
                "id": "s_trade_assurance",
                "icon": "machine",
                "name": {
                    "cn": "Alibaba 阿里信保 100% 资金全额担保",
                    "en": "Alibaba Trade Assurance 100% Escrow Protection",
                    "es": "Garantía Comercial Alibaba Trade Assurance 100%"
                },
                "desc": {
                    "cn": "通过阿里巴巴官方平台生成正式信保订单并打入监管账户，货物验收合格后结汇，资金安全无忧。",
                    "en": "Orders processed via Alibaba Trade Assurance escrow system with verified bank accounts, protecting payment until verified delivery.",
                    "es": "Pagos protegidos bajo fideicomiso oficial de Alibaba Trade Assurance en cuenta verificada hasta la recepción conforme del pedido."
                }
            },
            {
                "id": "s_air_express",
                "icon": "chain",
                "name": {
                    "cn": "<50 KG 空运快件门到门极速交付",
                    "en": "Air Express Courier (<50 KG Door-to-Door)",
                    "es": "Envíos Aéreos Rápidos Puerta a Puerta (<50 KG)"
                },
                "desc": {
                    "cn": "针对急停停梯故障备件，控制单票毛重低于 50 KG 走快递快速清关绿色通道，4-7 个工作日直达维保现场。",
                    "en": "Emergency courier shipments strictly managed under 50 KG gross weight to bypass formal customs delays, arriving in 4-7 business days.",
                    "es": "Despachos de emergencia con peso bruto inferior a 50 KG para aduana simplificada, entregando en faena en 4 a 7 días hábiles."
                }
            },
            {
                "id": "s_ocean_lcl",
                "icon": "pulley",
                "name": {
                    "cn": "海运大件拼箱 (LCL) 出口与正规报关",
                    "en": "LCL Ocean Shipping & Custom Documentation",
                    "es": "Carga Marítima Consolidada (LCL) y Documentación"
                },
                "desc": {
                    "cn": "重载曳引机与批量扶梯踏板专业木箱包装订舱，提供正规商业发票、装箱单与产地证（CO/Form E/RUT适配）。",
                    "en": "Ocean freight consolidation for heavy traction machines and bulk escalator steps with commercial invoices, packing lists, and certificates of origin.",
                    "es": "Consolidación marítima para cargas pesadas como máquinas y peldaños con factura comercial formal, lista de empaque y certificado de origen."
                }
            },
            {
                "id": "s_global_source",
                "icon": "vfd",
                "name": {
                    "cn": "停产老旧料号全球逆向寻源与打样",
                    "en": "Global Sourcing for Discontinued Spare Parts",
                    "es": "Búsqueda Global de Repuestos Descatalogados"
                },
                "desc": {
                    "cn": "依托长三角与珠三角电梯产业带供应链数据库，针对欧美老梯停产备件提供同级材质替代品或定制开模打样。",
                    "en": "Leverages industrial cluster supply networks across Yangtze River Delta to source or custom-manufacture exact form-fit-function replacements.",
                    "es": "Búsqueda técnica y fabricación a medida en los polos industriales chinos de componentes descatalogados para ascensores europeos y americanos."
                }
            }
        ],
        "subcategories": [
            {
                "id": "sub_retro_electrical",
                "name": {
                    "cn": "现代化控制柜升级成套电气套件",
                    "en": "Turnkey Modernization Control Electrical Kits",
                    "es": "Kits Eléctricos para Modernización de Cuadros de Maniobra"
                },
                "desc": {
                    "cn": "包含一体化控制柜、高柔性随行扁电缆、井道磁开关、门区传感器及预制转接线束，工期短见效快。",
                    "en": "Pre-wired kit encompassing integrated control cabinet, high-flex traveling flat cables, shaft magnetic switches, and plug-and-play wiring looms.",
                    "es": "Conjunto precableado con cuadro de maniobra integrado, cable plano viajero flexible, interruptores magnéticos y arneses de interconexión."
                },
                "highlights": {
                    "cn": "成套预制 · 降低停梯工期 · 适配主流曳引机",
                    "en": "Pre-wired turnkey · Minimal downtime · PMSM/Geared fit",
                    "es": "Kit precableado · Mínimo tiempo fuera de servicio · Universal"
                },
                "productIds": []
            },
            {
                "id": "sub_retro_consumables",
                "name": {
                    "cn": "维保常备耗材与应急易损件包",
                    "en": "Elevator Maintenance Consumable & Emergency Packs",
                    "es": "Kits de Mantenimiento Preventivo y Repuestos Críticos"
                },
                "desc": {
                    "cn": "常用规格深沟球轴承、门导靴滑块、限位开关、微动触点、安全释放三角钥匙整套供应。",
                    "en": "Essential service package: standard deep-groove bearings, guide shoe inserts, limit switches, micro-contacts, and triangular release keys.",
                    "es": "Pack esencial para técnicos: rodamientos estándar, patines de guiado, microrruptores y llaves triangulares de desenclavamiento."
                },
                "highlights": {
                    "cn": "多品牌通用 · 应急常备 · 降低零散采购成本",
                    "en": "Multi-brand universal · Emergency ready · Bulk saving",
                    "es": "Universal multimarca · Stock crítico de emergencia · Ahorro"
                },
                "productIds": []
            }
        ]
    }
],
    products: [
    {
        "id": "fsz",
        "cat": "board_ctrl",
        "icon": "board",
        "name": {
            "cn": "FSZ 货梯 / 传菜梯通用控制板",
            "en": "FSZ Universal Control Board for Freight / Dumbwaiter Lifts",
            "es": "Tarjeta universal FSZ para montaplatos / elevador de carga"
        },
        "model": "FSZ Series · 2-5 paradas",
        "price": 76.25,
        "unit": {
            "cn": "/ SET",
            "en": "/ SET",
            "es": "/ SET"
        },
        "tags": [
            {
                "k": "stock",
                "cn": "现货",
                "en": "In Stock",
                "es": "Stock"
            },
            {
                "k": "deliv",
                "cn": "已交付哥伦比亚",
                "en": "Delivered to Colombia",
                "es": "Entregado en Colombia"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "适配层数",
                "Floors / Stops",
                "Paradas",
                "2-5 层（货梯 / 传菜梯）",
                "2-5 Stops (Freight / Dumbwaiter)",
                "2-5 paradas (montaplatos / carga)"
            ],
            [
                "端子类型",
                "Terminals",
                "Terminales",
                "全插拔绿端子，无纽扣电池设计（空运安全）",
                "Pluggable green terminals, coin-battery-free (air-safe)",
                "Terminales verdes extraíbles, sin batería de botón (aéreo seguro)"
            ],
            [
                "显示与驱动",
                "Display & Relays",
                "Display y relés",
                "内置数码显示 + 集成继电器",
                "Built-in digital display + integrated relays",
                "Pantalla digital integrada + relés de potencia"
            ],
            [
                "电压",
                "Power Supply",
                "Alimentación",
                "AC 200-240V",
                "AC 200-240V",
                "AC 200-240V"
            ],
            [
                "随货资料",
                "Included Docs",
                "Documentación",
                "英西双语接线图 + pinout 指南（A4 打印版随箱）",
                "Bilingual EN/ES wiring diagram + pinout guide (A4 printed in box)",
                "Diagrama de conexiones EN/ES + guía pinout (impreso en caja)"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "发往拉美空运订单已强制拔除 CR2032 纽扣电池，PI 同步声明 free of lithium / coin batteries，规避 DHL 空运锂电池管控。",
            "en": "Air express shipments to Latin America are strictly purged of CR2032 coin batteries; the PI explicitly declares \"free of lithium / coin batteries\" to meet DHL air regulations.",
            "es": "Pedidos aéreos a Latinoamérica se despachan sin baterías de botón CR2032; la PI declara \"free of lithium / coin batteries\" para cumplir la normativa DHL."
        }
    },
    {
        "id": "ec500",
        "cat": "board_ctrl",
        "icon": "board",
        "name": {
            "cn": "ATS-EC500 别墅 / 客梯智能控制器",
            "en": "ATS-EC500 Smart Controller for Passenger & Villa Lifts",
            "es": "Controlador inteligente ATS-EC500 para ascensor de pasajeros"
        },
        "model": "ATS-EC500 · 5 paradas · versión 2026",
        "price": 108.15,
        "unit": {
            "cn": "/ SET",
            "en": "/ SET",
            "es": "/ SET"
        },
        "tags": [
            {
                "k": "stock",
                "cn": "现货",
                "en": "In Stock",
                "es": "Stock"
            },
            {
                "k": "deliv",
                "cn": "已交付哥伦比亚",
                "en": "Delivered to Colombia",
                "es": "Entregado en Colombia"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "适配",
                "Application",
                "Aplicación",
                "别墅梯 / 客梯，5 层",
                "Villa / Passenger Elevators, up to 5 floors",
                "Ascensor de pasajeros / residencial, 5 paradas"
            ],
            [
                "门机控制",
                "Door Control",
                "Control de puerta",
                "Y20 开门 / Y21 关门，门联锁",
                "Y20 Open / Y21 Close, Door Interlock",
                "Y20 apertura / Y21 cierre, enclavamiento"
            ],
            [
                "接口",
                "Interfaces",
                "Interfaces",
                "X20 光幕接口",
                "X20 Light Curtain Interface",
                "X20 interfaz de cortina fotoeléctrica"
            ],
            [
                "显示",
                "Display",
                "Display",
                "十进制 / BCD",
                "Decimal / BCD",
                "Decimal / BCD"
            ],
            [
                "版本",
                "Version",
                "Versión",
                "2026 版（ATS 出口品番）",
                "2026 Edition (ATS Export Spec)",
                "Versión 2026 (especificación de exportación ATS)"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "箱内附英文 + 西语双语接线图与 pinout 指南，解决现场\"看得懂才敢接线\"的顾虑。",
            "en": "Includes bilingual English & Spanish wiring schematics and pinout guide inside the carton for seamless on-site wiring.",
            "es": "Incluye diagrama de conexiones y guía de pinout bilingües (EN/ES) impresos dentro de la caja."
        }
    },
    {
        "id": "hyd",
        "cat": "board_ctrl",
        "icon": "board",
        "name": {
            "cn": "液压平台控制板（1:2 · 3 层 · 手动门）",
            "en": "Hydraulic Platform Controller Board (1:2 Ratio · 3 Stops)",
            "es": "Tarjeta para plataforma hidráulica 1:2 (3 paradas)"
        },
        "model": "8537.10 · 3 paradas / puertas batientes manuales",
        "price": 78.95,
        "unit": {
            "cn": "/ SET",
            "en": "/ SET",
            "es": "/ SET"
        },
        "tags": [
            {
                "k": "stock",
                "cn": "现货",
                "en": "In Stock",
                "es": "Stock"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "适配",
                "Application",
                "Aplicación",
                "液压升降平台 1:2，3 层，手动平开门",
                "Hydraulic Lift Platform 1:2, 3 stops, manual swing doors",
                "Plataforma hidráulica 1:2, 3 paradas, puertas batientes manuales"
            ],
            [
                "控制逻辑",
                "Control Logic",
                "Lógica",
                "液压泵管理、下降电磁阀、12V DC 应急迫降",
                "Hydraulic pump management, lowering solenoid, 12V DC emergency drop",
                "Gestión de bomba hidráulica, solenoide de bajada, rescate 12V DC"
            ],
            [
                "输入",
                "Safety Inputs",
                "Entradas",
                "安全回路、门锁、限位开关",
                "Safety circuit, door locks, limit switches",
                "Circuito de seguridad, cerraduras, interruptores de límite"
            ],
            [
                "参考 HS",
                "HS Code (Ref.)",
                "HS (ref.)",
                "8537.10",
                "8537.10",
                "8537.10"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "已用于哥伦比亚学校电梯电气现代化套件（K-DRIVE 变频器 + 控制板 + LOP/COP 按钮组合方案）。",
            "en": "Applied in the electrical modernization kit for a school elevator in Colombia (K-DRIVE inverter + control board + LOP/COP buttons package).",
            "es": "Aplicada en el kit de modernización eléctrica para escuela en Colombia (variador K-DRIVE + tarjeta + botoneras LOP/COP)."
        }
    },
    {
        "id": "kdrive",
        "cat": "vfd_drive",
        "icon": "vfd",
        "name": {
            "cn": "K-DRIVE KD700-2T-4.0GB 矢量变频器",
            "en": "K-DRIVE KD700-2T-4.0GB Heavy-Duty Vector Inverter (4.0 kW)",
            "es": "Variador vectorial K-DRIVE KD700-2T-4.0GB"
        },
        "model": "KD700-2T-4.0GB · 4.0 kW · 17 A",
        "price": 268.95,
        "unit": {
            "cn": "/ SET",
            "en": "/ SET",
            "es": "/ SET"
        },
        "tags": [
            {
                "k": "stock",
                "cn": "现货",
                "en": "In Stock",
                "es": "Stock"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "功率",
                "Power Rating",
                "Potencia",
                "4.0 kW · 额定输出 17 A",
                "4.0 kW · Rated Output 17 A",
                "4.0 kW · Corriente nominal 17 A"
            ],
            [
                "输入",
                "Input Voltage",
                "Entrada",
                "200-240V AC 三相 50/60 Hz",
                "200-240V AC 3-Phase 50/60 Hz",
                "200-240V AC trifásico 50/60 Hz"
            ],
            [
                "替换",
                "Direct Replacement",
                "Reemplaza",
                "WEG CFW08 16 A（直接替换）",
                "WEG CFW08 16 A (Direct Replacement)",
                "WEG CFW08 16 A (reemplazo directo)"
            ],
            [
                "参考 HS",
                "HS Code (Ref.)",
                "HS (ref.)",
                "8504.40",
                "8504.40",
                "8504.40"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "哥伦比亚学校电梯电气现代化套件同款；替换前核对进线制式（单相 / 三相）与电机铭牌。",
            "en": "Same model used in the Colombian school elevator modernization package; confirm line supply (single/three phase) and motor nameplate before ordering.",
            "es": "Mismo modelo del kit de modernización para escuela en Colombia; verificar alimentación y placa del motor antes de reemplazar."
        }
    },
    {
        "id": "nice3000",
        "cat": "vfd_drive",
        "icon": "vfd",
        "name": {
            "cn": "Monarch NICE3000 电梯专用变频器（7.5 kW）",
            "en": "Monarch NICE3000 Integrated Elevator Controller / Inverter (7.5 kW)",
            "es": "Variador para tracción Monarch NICE3000 (7.5 kW)"
        },
        "model": "NICE3000 · 7.5 kW · 220V trifásico",
        "price": null,
        "unit": {
            "cn": "",
            "en": "",
            "es": ""
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            }
        ],
        "lead": {
            "cn": "询价确认",
            "en": "To be confirmed in quote",
            "es": "A confirmar en cotización"
        },
        "specs": [
            [
                "功率",
                "Power Rating",
                "Potencia",
                "7.5 kW（10 HP）",
                "7.5 kW (10 HP)",
                "7.5 kW (10 HP)"
            ],
            [
                "输入",
                "Power Supply",
                "Entrada",
                "220V 三相",
                "220V 3-Phase (60 Hz compatible)",
                "220V trifásico"
            ],
            [
                "适配",
                "Motor Compatibility",
                "Compatibilidad",
                "同步 / 异步曳引机",
                "PMSM Gearless & Asynchronous Induction Motors",
                "Máquinas síncronas (PMSM) y asíncronas"
            ],
            [
                "市场",
                "Market Availability",
                "Mercado",
                "哥伦比亚本地调试普及度高、备件通用性好",
                "Widely adopted in LatAm with universal spare parts accessibility",
                "Alta difusión en Colombia, repuestos y soporte técnico universal"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "询价请确认现场电网制式（单相 / 三相、60 Hz）与曳引机类型；可先做单机试单再谈整柜返单。",
            "en": "Please specify grid supply (single/3-phase, 60 Hz) and traction motor type; trial single-unit orders are supported prior to full container orders.",
            "es": "Confirmar red local (monofásica/trifásica, 60 Hz) y tipo de máquina; se puede iniciar con pedido unitario antes del contenedor."
        }
    },
    {
        "id": "sjechand",
        "cat": "esc_wear",
        "icon": "belt",
        "name": {
            "cn": "SJEC 橡胶扶手带（45.10 米整根）",
            "en": "SJEC Continuous Vulcanized Rubber Handrail (45.10 m Loop)",
            "es": "Pasamanos de caucho SJEC (45.10 m por unidad)"
        },
        "model": "SJEC · 80 × 37 mm · cerrado vulcanizado",
        "price": 988.15,
        "unit": {
            "cn": "/ 根（45.10 米）",
            "en": "/ Unit (45.10 m)",
            "es": "/ unidad (45.10 m)"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            },
            {
                "k": "deliv",
                "cn": "Makro 项目交付",
                "en": "Delivered to Makro Project",
                "es": "Proyecto Makro"
            }
        ],
        "lead": {
            "cn": "付款后 7-10 个工作日（切割硫化 + 集港）",
            "en": "7-10 business days (vulcanizing & port consolidation)",
            "es": "7-10 días hábiles (corte, vulcanizado y consolidación)"
        },
        "specs": [
            [
                "长度",
                "Total Length",
                "Longitud",
                "45.10 米（整根闭口）",
                "45.10 m (Continuous Closed Loop)",
                "45.10 m (anillo cerrado vulcanizado)"
            ],
            [
                "截面",
                "Profile Dimensions",
                "Perfil",
                "80 × 37 mm（A40 · B66 · C80 · D37 · E11 · F10）",
                "80 × 37 mm (A40 · B66 · C80 · D37 · E11 · F10)",
                "80 × 37 mm (A40 · B66 · C80 · D37 · E11 · F10)"
            ],
            [
                "结构",
                "Internal Structure",
                "Estructura",
                "内嵌多层钢丝绳，热硫化无接头",
                "Multi-layer steel cable carcass, seamless hot vulcanization",
                "Refuerzo de cables de acero multicapa, vulcanizado sin uniones"
            ],
            [
                "适配",
                "Compatibility",
                "Compatible",
                "SJEC 江南嘉捷人行道 / 自动扶梯",
                "SJEC Moving Walks and Escalators",
                "Rampas y escaleras mecánicas SJEC"
            ],
            [
                "包装",
                "Packaging",
                "Embalaje",
                "熏蒸木箱（IPPC / ISPM 15）",
                "Fumigated wooden crate (IPPC / ISPM 15)",
                "Caja de madera tratada (IPPC / ISPM 15)"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 PCS",
                "1 PCS",
                "1 PCS"
            ]
        ],
        "note": {
            "cn": "闭口带按实测米数结算（常见 44.85-45.15 m）；下单前核对旧带内印米数，确保与张紧轮匹配。",
            "en": "Invoiced based on verified millimeter length (typically 44.85-45.15 m); check stamped markings on the existing worn belt prior to placing order.",
            "es": "Se factura por la longitud real medida (habitualmente 44,85-45,15 m); verificar la medida impresa en la banda usada antes de ordenar."
        }
    },
    {
        "id": "chand",
        "cat": "esc_wear",
        "icon": "belt",
        "name": {
            "cn": "C 型闭口扶手带（62 米 · 75 × 27 mm）",
            "en": "C-Profile Seamless Vulcanized Handrail (62 m · 75 × 27 mm)",
            "es": "Pasamanos perfil C cerrado (62 m · 75 × 27 mm)"
        },
        "model": "Perfil C · D1 75 / H 27 / D 58 / d 38 / h 9 mm",
        "price": 1058.25,
        "unit": {
            "cn": "/ 根（62 米）",
            "en": "/ Unit (62 m)",
            "es": "/ unidad (62 m)"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            }
        ],
        "lead": {
            "cn": "付款后 7-10 个工作日",
            "en": "7-10 business days after payment",
            "es": "7-10 días hábiles tras el pago"
        },
        "specs": [
            [
                "长度",
                "Total Length",
                "Longitud",
                "62 米（按实测结算，如 61.85 / 62.15 m）",
                "62 m (invoiced on exact measured length, e.g. 61.85 / 62.15 m)",
                "62 m (facturado sobre longitud real medida, ej. 61,85 / 62,15 m)"
            ],
            [
                "截面",
                "Profile Dimensions",
                "Perfil",
                "外宽 75 × 总高 27 mm；内宽 58 / 开口 38 / 内高 9 mm",
                "Outer W 75 × H 27 mm; Inner W 58 / Lip 38 / Inner H 9 mm",
                "Ancho ext. 75 × alto 27 mm; ancho int. 58 / labio 38 / alto int. 9 mm"
            ],
            [
                "结构",
                "Structure",
                "Estructura",
                "热硫化闭口环形带",
                "Seamless endless hot-vulcanized loop",
                "Banda circular cerrada vulcanizada en caliente"
            ],
            [
                "工艺",
                "Manufacturing",
                "Proceso",
                "闭口带整体硫化，非现场粘接",
                "Factory endless cure, no on-site joint gluing",
                "Vulcanizado integral continuo de fábrica, no pegado en sitio"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 PCS",
                "1 PCS",
                "1 PCS"
            ]
        ],
        "note": {
            "cn": "参考价按 62 米整长估算；客户批准后以毫米级实测米数最终核价。",
            "en": "Reference price estimated on 62 m; final price adjusted to verified millimeter measurement upon client approval.",
            "es": "Precio de referencia calculado sobre 62 m; el precio final se ajusta a la longitud real en milímetros tras la aprobación."
        }
    },
    {
        "id": "r6204",
        "cat": "esc_wear",
        "icon": "roller",
        "name": {
            "cn": "6204-2RS 扶梯滚轮（聚氨酯包胶）",
            "en": "6204-2RS Escalator Step Roller with Polyurethane Tread",
            "es": "Rodillo 6204-2RS con banda de poliuretano"
        },
        "model": "6204-2RS · HS 8431.31",
        "price": 2.95,
        "unit": {
            "cn": "/ PCS",
            "en": "/ PCS",
            "es": "/ PCS"
        },
        "tags": [
            {
                "k": "stock",
                "cn": "现货",
                "en": "In Stock",
                "es": "Stock"
            },
            {
                "k": "deliv",
                "cn": "200 件已交付",
                "en": "200 Units Delivered",
                "es": "200 unds entregadas"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "轴承",
                "Bearing Type",
                "Rodamiento",
                "6204-2RS 双面接触密封",
                "6204-2RS Dual Rubber Contact Seals",
                "6204-2RS sellado de doble contacto"
            ],
            [
                "尺寸",
                "Dimensions",
                "Medidas",
                "外径 70-75 mm · 宽 23-25 mm · 轴孔 20 mm",
                "OD 70-75 mm · W 23-25 mm · Bore 20 mm",
                "DE 70-75 mm · Ancho 23-25 mm · Eje 20 mm"
            ],
            [
                "包胶",
                "Tread Material",
                "Banda",
                "高耐磨聚氨酯（Tongda / Hyundai 型）",
                "Wear-resistant Polyurethane (Tongda / Hyundai type)",
                "Poliuretano de alta resistencia al desgaste (tipo Tongda / Hyundai)"
            ],
            [
                "参考 HS",
                "HS Code (Ref.)",
                "HS (ref.)",
                "8431.31",
                "8431.31",
                "8431.31"
            ],
            [
                "包装",
                "Packaging",
                "Embalaje",
                "1 箱加固 40×35×30 cm，毛重约 26 KG（< 50 kg 快件线内）",
                "1 Reinforced carton 40×35×30 cm, gross wt ~26 KG (< 50 KG courier limit)",
                "1 caja reforzada 40×35×30 cm, peso bruto ~26 KG (< 50 KG aéreo urgente)"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "200 PCS",
                "200 PCS",
                "200 PCS"
            ]
        ],
        "note": {
            "cn": "空运单箱毛重严格控制在 50 KG 以内，适用目的国快件通道；轴径与宽度请现场核对梯级总成。",
            "en": "Air express gross weight strictly limited to <50 KG per parcel to utilize courier clearance; verify shaft bore and width against step assembly.",
            "es": "Caja aérea de aprox. 26 KG, dentro del límite de 50 KG para régimen de envíos urgentes; verificar eje y ancho en sitio."
        }
    },
    {
        "id": "pedal",
        "cat": "esc_wear",
        "icon": "chain",
        "name": {
            "cn": "铝合金扶梯踏板 J619001A201B（1000 mm）",
            "en": "Die-Cast Aluminum Escalator Step J619001A201B (1000 mm)",
            "es": "Peldaño de aluminio J619001A201B (1000 mm)"
        },
        "model": "J619001A201B · 1000 mm · tres líneas amarillas",
        "price": 132.15,
        "unit": {
            "cn": "/ PCS",
            "en": "/ PCS",
            "es": "/ PCS"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            },
            {
                "k": "deliv",
                "cn": "已交付哥伦比亚",
                "en": "Delivered to Colombia",
                "es": "Entregado en Colombia"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "型号",
                "Model / Type",
                "Modelo",
                "J619001A201B（三菱 / 通用压铸铝）",
                "J619001A201B (Mitsubishi / Universal Die-Cast Aluminum)",
                "J619001A201B (aluminio inyectado tipo Mitsubishi / universal)"
            ],
            [
                "梯级宽",
                "Step Width",
                "Ancho",
                "1000 mm",
                "1000 mm",
                "1000 mm"
            ],
            [
                "特征",
                "Safety Borders",
                "Detalle",
                "三边黄线",
                "3-Sided Yellow Demarcation Lines",
                "Demarcación con tres franjas amarillas"
            ],
            [
                "倾角",
                "Angle of Inclination",
                "Inclinación",
                "30° / 35°（下单确认，直接影响梳齿板咬合）",
                "30° / 35° (must confirm, affects comb plate meshing)",
                "30° / 35° (confirmar en pedido, determina engrane con peines)"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "2 PCS",
                "2 PCS",
                "2 PCS"
            ]
        ],
        "note": {
            "cn": "倾角模具 30° 与 35° 通用性不同，下单前必须确认旧踏板倾角，严防发错。",
            "en": "Tooling differs strictly between 30° and 35° inclination; verify existing step angle prior to ordering to prevent mismatch with comb plates.",
            "es": "Confirmar la inclinación del peldaño usado (30° o 35°) antes de ordenar; define el encaje con la placa de peines."
        }
    },
    {
        "id": "chain",
        "cat": "esc_wear",
        "icon": "chain",
        "name": {
            "cn": "梯级返回链（17 节 · Ref. 1105#）",
            "en": "Escalator Step Return Chain (17 Links · Ref. 1105#)",
            "es": "Cadena de retorno de 17 eslabones (Ref. 1105#)"
        },
        "model": "Ref. 1105# · 17 eslabones",
        "price": 52.72,
        "unit": {
            "cn": "/ PCS",
            "en": "/ PCS",
            "es": "/ PCS"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            },
            {
                "k": "deliv",
                "cn": "Makro 项目交付",
                "en": "Delivered to Makro Project",
                "es": "Proyecto Makro"
            }
        ],
        "lead": {
            "cn": "付款后 7-10 个工作日",
            "en": "7-10 business days after payment",
            "es": "7-10 días hábiles tras el pago"
        },
        "specs": [
            [
                "型号",
                "Model",
                "Modelo",
                "Ref. 1105#（17 节）",
                "Ref. 1105# (17 Links)",
                "Ref. 1105# (17 eslabones)"
            ],
            [
                "材质",
                "Material",
                "Material",
                "合金钢 + PU 导辊",
                "Alloy Steel + PU Guide Rollers",
                "Acero aleado + rodillos de poliuretano"
            ],
            [
                "适配",
                "Compatibility",
                "Compatible",
                "SJEC 梯级",
                "SJEC Escalator Step Assemblies",
                "Peldaños y rampas SJEC"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "6 PCS",
                "6 PCS",
                "6 PCS"
            ]
        ],
        "note": {
            "cn": "Makro 商场扶梯维保包件已按 6 条 17 节梯级链成组报价。",
            "en": "Quoted as a packaged set of 6 units of 17-link return chains for the Makro shopping mall escalator overhaul.",
            "es": "Incluido en el paquete de mantenimiento Makro (6 cadenas de 17 eslabones)."
        }
    },
    {
        "id": "guide",
        "cat": "esc_wear",
        "icon": "guide",
        "name": {
            "cn": "扶手带导轨支架（Ref. 1128#）",
            "en": "Handrail Guide Arc Bracket with Rollers (Ref. 1128#)",
            "es": "Guía / soporte de pasamanos (Ref. 1128#)"
        },
        "model": "Ref. 1128# · tipo arco con rodillos PU",
        "price": 36.95,
        "unit": {
            "cn": "/ SET",
            "en": "/ SET",
            "es": "/ SET"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            },
            {
                "k": "deliv",
                "cn": "Makro 项目交付",
                "en": "Delivered to Makro Project",
                "es": "Proyecto Makro"
            }
        ],
        "lead": {
            "cn": "付款后 7-10 个工作日",
            "en": "7-10 business days after payment",
            "es": "7-10 días hábiles tras el pago"
        },
        "specs": [
            [
                "型号",
                "Model / Profile",
                "Modelo",
                "Ref. 1128#（拱形式）",
                "Ref. 1128# (Arc Profile)",
                "Ref. 1128# (tipo arco)"
            ],
            [
                "结构",
                "Assembly Structure",
                "Estructura",
                "支架 + PU 滚轮",
                "Support Bracket + PU Guiding Rollers",
                "Soporte metálico + rodillos de PU"
            ],
            [
                "适配",
                "Compatibility",
                "Compatible",
                "SJEC 扶手带",
                "SJEC Escalator Handrails",
                "Pasamanos SJEC"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "7 SET",
                "7 SET",
                "7 SET"
            ]
        ],
        "note": {
            "cn": "与 SJEC 扶手带配套使用；Makro 项目按 7 套导轨支架成组报价。",
            "en": "Matched with SJEC handrails; quoted as a set of 7 guide bracket assemblies for the Makro commercial maintenance project.",
            "es": "Se usa junto con el pasamanos SJEC; proyecto Makro cotizado por 7 sets."
        }
    },
    {
        "id": "pulley",
        "cat": "esc_wear",
        "icon": "pulley",
        "name": {
            "cn": "重型驱动轮 Ø585 mm（Makro 扶梯）",
            "en": "Heavy-Duty Drive Pulley Ø585 mm (Makro Escalator)",
            "es": "Polea pesada de tracción Ø585 mm (rampa Makro)"
        },
        "model": "Ø585 mm · eje 175 mm · pernos 32 cm",
        "price": 162.95,
        "unit": {
            "cn": "/ PCS",
            "en": "/ PCS",
            "es": "/ PCS"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            },
            {
                "k": "deliv",
                "cn": "Makro 项目交付",
                "en": "Delivered to Makro Project",
                "es": "Proyecto Makro"
            }
        ],
        "lead": {
            "cn": "付款后 7-10 个工作日",
            "en": "7-10 business days after payment",
            "es": "7-10 días hábiles tras el pago"
        },
        "specs": [
            [
                "外径",
                "Outer Diameter",
                "Diámetro ext.",
                "585 mm（按现场 croquis 定制）",
                "585 mm (Custom machined to field sketch)",
                "585 mm (fabricada según croquis de campo)"
            ],
            [
                "轴径",
                "Shaft Bore",
                "Diámetro eje",
                "175 mm",
                "175 mm",
                "175 mm"
            ],
            [
                "螺栓分布",
                "Bolt Circle PCD",
                "Pernos",
                "32 cm",
                "32 cm",
                "32 cm"
            ],
            [
                "材质",
                "Material & Process",
                "Material",
                "重载铸造机体，整体机加工",
                "Heavy-duty cast body, precision CNC machined",
                "Cuerpo de fundición pesada, mecanizado integral"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "4 PCS",
                "4 PCS",
                "4 PCS"
            ]
        ],
        "note": {
            "cn": "按 Makro 现场手绘草图测绘定制，下单前复核草图尺寸与螺栓孔位。",
            "en": "Manufactured per Makro jobsite hand sketch; re-verify dimensions, bore, and bolt circle prior to casting & machining.",
            "es": "Fabricada según croquis de campo de Makro; verificar cotas y posición de pernos antes de ordenar."
        }
    },
    {
        "id": "frd27m",
        "cat": "traction_hoist",
        "icon": "machine",
        "name": {
            "cn": "FRD27M-1000 行星曳引主机",
            "en": "FRD27M-1000 Planetary Gearless Traction Machine",
            "es": "Máquina de tracción planetaria FRD27M-1000"
        },
        "model": "FRD27M-1000 · 630-1000 kg · 0.3-0.63 m/s",
        "price": null,
        "unit": {
            "cn": "",
            "en": "",
            "es": ""
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            }
        ],
        "lead": {
            "cn": "询价确认",
            "en": "To be confirmed in quote",
            "es": "A confirmar en cotización"
        },
        "specs": [
            [
                "载重",
                "Rated Capacity",
                "Carga",
                "630-1000 kg",
                "630-1000 kg",
                "630-1000 kg"
            ],
            [
                "速度",
                "Rated Speed",
                "Velocidad",
                "0.3-0.63 m/s",
                "0.3-0.63 m/s",
                "0.3-0.63 m/s"
            ],
            [
                "速比",
                "Roping Ratio",
                "Relación",
                "1:1",
                "1:1",
                "1:1"
            ],
            [
                "电压",
                "Voltage",
                "Alimentación",
                "AC 220/380V",
                "AC 220/380V 3-Phase",
                "AC 220/380V trifásico"
            ],
            [
                "制动",
                "Brake Voltage",
                "Freno",
                "DC 110V · 1.8A",
                "DC 110V · 1.8A",
                "DC 110V · 1.8A"
            ],
            [
                "行程",
                "Max Travel Height",
                "Recorrido",
                "15 m",
                "15 m",
                "15 m"
            ],
            [
                "防护 / 工作制",
                "Protection / Duty",
                "Protección / Servicio",
                "IP41 · S5-25%",
                "IP41 · S5-25%",
                "IP41 · S5-25%"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "无齿轮机房小井道场景主力机型；询价请提供井道图纸、载重与速度要求。",
            "en": "Primary model for compact shaft layouts without traditional machine rooms; please submit shaft drawings, load capacity, and speed requirements.",
            "es": "Modelo principal para pozos compactos sin cuarto de máquinas; enviar planos del pozo, carga y velocidad al cotizar."
        }
    },
    {
        "id": "otisstator",
        "cat": "traction_hoist",
        "icon": "machine",
        "name": {
            "cn": "Otis DAA20220BD 定子线圈（替换用）",
            "en": "Replacement Stator Coil for Otis DAA20220BD",
            "es": "Estátor (bobina) para Otis DAA20220BD"
        },
        "model": "DAA20220BD · FCA PEK / Tianjin",
        "price": 1382.95,
        "unit": {
            "cn": "（FCA 北京 / 天津）",
            "en": "(FCA Beijing / Tianjin)",
            "es": "(FCA PEK / Tianjin)"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日（空运）",
            "en": "3-5 business days (Air Express)",
            "es": "3-5 días hábiles (aéreo)"
        },
        "specs": [
            [
                "适配",
                "Target Machine",
                "Para",
                "Otis DAA20220BD",
                "Otis DAA20220BD Traction Machine",
                "Otis DAA20220BD"
            ],
            [
                "内容",
                "Component Type",
                "Contenido",
                "定子线圈（替换用）",
                "Stator Winding Coil (Replacement)",
                "Bobinado de estátor (repuesto alternativo)"
            ],
            [
                "术语",
                "Trade Terms",
                "Término",
                "FCA PEK / Tianjin（Incoterms 2020）",
                "FCA Beijing / Tianjin (Incoterms 2020)",
                "FCA PEK / Tianjin (Incoterms 2020)"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "安装前必须测量三相电阻；安装后若再次烧毁工厂不予保修（真实损坏可能源自变频器或其他部位）。中性替换表述，不构成原厂背书。",
            "en": "Must measure 3-phase resistance before mounting; no factory warranty if burnt after installation as root cause may stem from inverter or drive issues. Neutral proposed replacement wording.",
            "es": "Medir la resistencia trifásica antes de instalar; sin garantía si se quema tras la instalación (el daño puede originarse en el variador u otra parte). Repuesto propuesto, sin respaldo oficial de fábrica."
        }
    },
    {
        "id": "otismachine",
        "cat": "traction_hoist",
        "icon": "machine",
        "name": {
            "cn": "Otis DAA20220BZ671 曳引机（建议替换型号）",
            "en": "PMSM Gearless Traction Machine (Proposed Replacement for Otis DAA20220BZ671)",
            "es": "Máquina de tracción PMSM (modelo de reemplazo propuesto)"
        },
        "model": "DAA20220BZ671 · PMSM sin engranajes",
        "price": 4092.85,
        "unit": {
            "cn": "FOB 天津 / CIF 见详情",
            "en": "FOB Tianjin / CIF see details",
            "es": "FOB Tianjin / CIF ver detalle"
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            }
        ],
        "lead": {
            "cn": "制作 7-10 工作日 + 海运 30-45 天",
            "en": "7-10 days fabrication + 30-45 days ocean freight",
            "es": "7-10 días fabricación + 30-45 días marítimo"
        },
        "specs": [
            [
                "型号",
                "Model",
                "Modelo",
                "DAA20220BZ671（建议替换型号）",
                "DAA20220BZ671 (Proposed Replacement Model)",
                "DAA20220BZ671 (modelo de reemplazo propuesto)"
            ],
            [
                "类型",
                "Machine Type",
                "Tipo",
                "PMSM 无齿轮曳引机（替代方案）",
                "PMSM Gearless Traction Machine (Alternative)",
                "Máquina PMSM sin engranajes (alternativa)"
            ],
            [
                "FOB",
                "FOB Price",
                "FOB",
                "天津港 USD 2,965.85",
                "Tianjin Port USD 2,965.85",
                "Puerto de Tianjin USD 2.965,85"
            ],
            [
                "CIF",
                "CIF Price",
                "CIF",
                "Buenaventura USD 3,245.85 · Barranquilla USD 3,295.85",
                "Buenaventura USD 3,245.85 · Barranquilla USD 3,295.85",
                "Buenaventura USD 3.245,85 · Barranquilla USD 3.295,85"
            ],
            [
                "交期",
                "Lead Time",
                "Plazo",
                "制作 7-10 工作日 + 海运 30-35 天（Buenaventura）/ 38-45 天（Barranquilla）",
                "7-10 days build + 30-35 days sea (Buenaventura) / 38-45 days (Barranquilla)",
                "7-10 días fab. + 30-35 días mar (Buenaventura) / 38-45 días (Barranquilla)"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "统一表述为\"建议替换型号\"（modelo de reemplazo propuesto）——取得厂商书面 ECN / 铭牌前，不构成原厂背书；下单前核对铭牌与井道参数。",
            "en": "Strictly denoted as \"proposed replacement model\" (modelo de reemplazo propuesto) without OEM endorsement unless backed by written ECN; verify nameplate and shaft dimensions before order.",
            "es": "Se declara como \"modelo de reemplazo propuesto\"; sin ECN escrito o placa del fabricante no constituye reemplazo oficial. Verificar placa y parámetros del pozo antes de ordenar."
        }
    },
    {
        "id": "lop",
        "cat": "door_comm",
        "icon": "board",
        "name": {
            "cn": "不锈钢 LOP 楼层按钮（窄型 · 3 层）",
            "en": "Stainless Steel Narrow Landing Operating Panel (LOP · 3 Floors)",
            "es": "Botonera de pasillo LOP en acero inox (3 paradas)"
        },
        "model": "LOP estrecha · inox 304 · 24V",
        "price": 35.15,
        "unit": {
            "cn": "/ SET",
            "en": "/ SET",
            "es": "/ SET"
        },
        "tags": [
            {
                "k": "stock",
                "cn": "现货",
                "en": "In Stock",
                "es": "Stock"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "类型",
                "Mounting Type",
                "Tipo",
                "窄型表面安装（手动平开门框）",
                "Narrow Surface Mount (Manual Swing Door Frames)",
                "Montaje de superficie estrecha (marco de puerta batiente)"
            ],
            [
                "材质",
                "Material",
                "Material",
                "不锈钢 304",
                "Stainless Steel AISI 304",
                "Acero inoxidable AISI 304"
            ],
            [
                "显示",
                "Display",
                "Display",
                "数字楼层显示（1 / 2 / 3）",
                "Digital Floor Indicator (1 / 2 / 3)",
                "Indicador digital de piso (1 / 2 / 3)"
            ],
            [
                "安全",
                "Access Control",
                "Seguridad",
                "圆柱受限钥匙锁（防未授权使用）",
                "Cylindrical Key Switch (prevents unauthorized access)",
                "Cerradura cilíndrica de seguridad con llave"
            ],
            [
                "连接",
                "Wiring / Signal",
                "Conexión",
                "24V，pin-to-pin 兼容 FSZ 控制板",
                "24V DC, pin-to-pin compatible with FSZ controller board",
                "24V DC, conexión directa pin a pin con tarjeta FSZ"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "3 SET",
                "3 SET",
                "3 SET"
            ]
        ],
        "note": {
            "cn": "学校 / 公共场景推荐：受限钥匙锁防止儿童误用；与 FSZ 控制板直接对接，无需转接。",
            "en": "Ideal for schools and public facilities: restricted key prevents unauthorized use; direct plug-and-play pairing with FSZ boards without extra relays.",
            "es": "Recomendada para escuelas: llavín restringido; conexión directa con tarjeta FSZ sin adaptaciones."
        }
    },
    {
        "id": "cop",
        "cat": "door_comm",
        "icon": "board",
        "name": {
            "cn": "不锈钢 COP 轿厢按钮（壁挂 · 带显示）",
            "en": "Stainless Steel Wall-Mount Car Operating Panel (COP with Display)",
            "es": "Botonera de cabina COP en acero inox con display"
        },
        "model": "COP pared · inox 304",
        "price": 58.28,
        "unit": {
            "cn": "/ SET",
            "en": "/ SET",
            "es": "/ SET"
        },
        "tags": [
            {
                "k": "stock",
                "cn": "现货",
                "en": "In Stock",
                "es": "Stock"
            }
        ],
        "lead": {
            "cn": "付款后 3-5 个工作日",
            "en": "3-5 business days after payment",
            "es": "3-5 días hábiles tras el pago"
        },
        "specs": [
            [
                "类型",
                "Enclosure Type",
                "Tipo",
                "壁挂式轿厢操作箱",
                "Surface Wall-Mount Car Operating Box",
                "Botonera de cabina adosada a pared"
            ],
            [
                "材质",
                "Faceplate Material",
                "Material",
                "不锈钢 304",
                "Stainless Steel AISI 304",
                "Acero inoxidable AISI 304"
            ],
            [
                "按钮",
                "Push Buttons",
                "Pulsadores",
                "发光楼层按钮（1 / 2 / 3），高寿命",
                "Illuminated Floor Push Buttons (1/2/3), High Cycle Life",
                "Pulsadores luminosos de piso (1/2/3) de alta durabilidad"
            ],
            [
                "安全",
                "Emergency Devices",
                "Seguridad",
                "启用钥匙 + 蘑菇急停 + 警铃",
                "Enable Key Switch + Mushroom Emergency Stop + Alarm",
                "Llavín de servicio + seta de emergencia + pulsador de alarma"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "与 LOP 配套组成学校电梯按钮整体升级方案。",
            "en": "Pairs seamlessly with LOP for turnkey aesthetic and functional button upgrades in elevator renovation projects.",
            "es": "Se combina con la LOP para la renovación integral de botoneras."
        }
    },
    {
        "id": "hoist",
        "cat": "traction_hoist",
        "icon": "hoist",
        "name": {
            "cn": "井道安装电动葫芦（1-2 T · 20-30 m 链）",
            "en": "Elevator Shaft Rigging Electric Chain Hoist (1-2 Ton · 20-30 m Chain)",
            "es": "Polipasto eléctrico de cadena 1-2 T (20-30 m)"
        },
        "model": "1-2 T · cadena templada 20-30 m",
        "price": null,
        "unit": {
            "cn": "",
            "en": "",
            "es": ""
        },
        "tags": [
            {
                "k": "custom",
                "cn": "按单定制",
                "en": "Custom Order",
                "es": "Bajo pedido"
            }
        ],
        "lead": {
            "cn": "询价确认",
            "en": "To be confirmed in quote",
            "es": "A confirmar en cotización"
        },
        "specs": [
            [
                "吨位",
                "Rated Capacity",
                "Capacidad",
                "1-2 T",
                "1-2 Metric Tons",
                "1-2 toneladas"
            ],
            [
                "链长",
                "Lift / Chain Length",
                "Tiro de cadena",
                "20-30 m 淬火双链",
                "20-30 m Hardened Dual Load Chain",
                "20-30 m de cadena templada doble"
            ],
            [
                "用途",
                "Application",
                "Uso",
                "井道安装 / 轿厢与对重吊装",
                "Shaft Installation / Car & Counterweight Rigging",
                "Instalación en pozo / izaje de cabina y contrapeso"
            ],
            [
                "起订量",
                "MOQ",
                "Pedido mínimo",
                "1 SET",
                "1 SET",
                "1 SET"
            ]
        ],
        "note": {
            "cn": "询价请说明井道工况（提升高度、起吊频次）；哥伦比亚进口认证要求（RETIE）下单前另行确认。",
            "en": "Please state shaft height, voltage, and lifting duty cycle; Colombia electrical certification (RETIE) requirements to be verified prior to dispatch.",
            "es": "Indicar condiciones del pozo (altura, frecuencia); requisitos RETIE de importación a confirmar antes de ordenar."
        }
    }
],
    services: [
    {
        "id": "s_turnkey_mod",
        "icon": "board",
        "name": {
            "cn": "老旧电梯电气全套现代化改造方案",
            "en": "Turnkey Electrical Modernization Packages",
            "es": "Paquetes Llave en Mano de Modernización Eléctrica"
        },
        "desc": {
            "cn": "整套替换继电器旧柜，换装一体化微机控制柜、新随行电缆与井道感应开关，工期短见效快。",
            "en": "Complete replacement of aging relay cabinets with integrated microcomputer controllers, high-flex traveling cables, and bistable magnetic sensors.",
            "es": "Reemplazo integral de tableros a relés obsoletos por gabinetes microprocesados integrados, cable viajero flexible y sensores biestables."
        }
    },
    {
        "id": "s_hyd_safety",
        "icon": "board",
        "name": {
            "cn": "液压升降平台防坠与安全阀改造",
            "en": "Hydraulic Safety & Burst Valve Retrofits",
            "es": "Actualización de Seguridad y Válvulas Paracaídas Hidráulicas"
        },
        "desc": {
            "cn": "加装单向防爆裂阀、防坠安全钳与压力感应切断装置，消除升降平台管道破裂坠落风险。",
            "en": "Retrofits pipe burst safety valves, progressive safety gears, and overload pressure switches to prevent hydraulic platform dropping.",
            "es": "Instalación de válvulas paracaídas contra rotura de mangueras, cuñas de frenado progresivo y presostatos de corte por sobrepresión."
        }
    },
    {
        "id": "s_trade_assurance",
        "icon": "machine",
        "name": {
            "cn": "Alibaba 阿里信保 100% 资金全额担保",
            "en": "Alibaba Trade Assurance 100% Escrow Protection",
            "es": "Garantía Comercial Alibaba Trade Assurance 100%"
        },
        "desc": {
            "cn": "通过阿里巴巴官方平台生成正式信保订单并打入监管账户，货物验收合格后结汇，资金安全无忧。",
            "en": "Orders processed via Alibaba Trade Assurance escrow system with verified bank accounts, protecting payment until verified delivery.",
            "es": "Pagos protegidos bajo fideicomiso oficial de Alibaba Trade Assurance en cuenta verificada hasta la recepción conforme del pedido."
        }
    },
    {
        "id": "s_air_express",
        "icon": "chain",
        "name": {
            "cn": "<50 KG 空运快件门到门极速交付",
            "en": "Air Express Courier (<50 KG Door-to-Door)",
            "es": "Envíos Aéreos Rápidos Puerta a Puerta (<50 KG)"
        },
        "desc": {
            "cn": "针对急停停梯故障备件，控制单票毛重低于 50 KG 走快递快速清关绿色通道，4-7 个工作日直达维保现场。",
            "en": "Emergency courier shipments strictly managed under 50 KG gross weight to bypass formal customs delays, arriving in 4-7 business days.",
            "es": "Despachos de emergencia con peso bruto inferior a 50 KG para aduana simplificada, entregando en faena en 4 a 7 días hábiles."
        }
    },
    {
        "id": "s_ocean_lcl",
        "icon": "pulley",
        "name": {
            "cn": "海运大件拼箱 (LCL) 出口与正规报关",
            "en": "LCL Ocean Shipping & Custom Documentation",
            "es": "Carga Marítima Consolidada (LCL) y Documentación"
        },
        "desc": {
            "cn": "重载曳引机与批量扶梯踏板专业木箱包装订舱，提供正规商业发票、装箱单与产地证（CO/Form E/RUT适配）。",
            "en": "Ocean freight consolidation for heavy traction machines and bulk escalator steps with commercial invoices, packing lists, and certificates of origin.",
            "es": "Consolidación marítima para cargas pesadas como máquinas y peldaños con factura comercial formal, lista de empaque y certificado de origen."
        }
    },
    {
        "id": "s_global_source",
        "icon": "vfd",
        "name": {
            "cn": "停产老旧料号全球逆向寻源与打样",
            "en": "Global Sourcing for Discontinued Spare Parts",
            "es": "Búsqueda Global de Repuestos Descatalogados"
        },
        "desc": {
            "cn": "依托长三角与珠三角电梯产业带供应链数据库，针对欧美老梯停产备件提供同级材质替代品或定制开模打样。",
            "en": "Leverages industrial cluster supply networks across Yangtze River Delta to source or custom-manufacture exact form-fit-function replacements.",
            "es": "Búsqueda técnica y fabricación a medida en los polos industriales chinos de componentes descatalogados para ascensores europeos y americanos."
        }
    }
],
    badges: [
    {
        "icon": "machine",
        "cn": "工厂直供",
        "en": "Direct from Factory",
        "es": "Directo de Fábrica"
    },
    {
        "icon": "board",
        "cn": "阿里信保全额担保",
        "en": "100% Alibaba Escrow",
        "es": "Garantía Alibaba 100%"
    },
    {
        "icon": "hoist",
        "cn": "空运海运灵活交付",
        "en": "Air / Ocean Freight",
        "es": "Aéreo / Marítimo"
    },
    {
        "icon": "belt",
        "cn": "正品采购·严控质量",
        "en": "Rigorous QC Inspection",
        "es": "Control de Calidad Riguroso"
    },
    {
        "icon": "pulley",
        "cn": "中英西三语技术支持",
        "en": "Trilingual Tech Support",
        "es": "Soporte Trilingüe"
    }
],
    disclaimers: [
    {
        "cn": "本册标注的品牌商标（如 OTIS、KONE、Schindler、ThyssenKrupp、Monarch 等）仅供工程兼容性、替换匹配及技术指引参考，其商标权归各自合法所有权人所有；ATS 与上述品牌无直接商标授权或附属关系。",
        "en": "All third-party trademarks and brand names (including OTIS, KONE, Schindler, ThyssenKrupp, Monarch, etc.) are used exclusively for technical compatibility, fit reference, and engineering cross-reference. All trademark rights belong to their respective legal owners; ATS claims no affiliation or OEM endorsement.",
        "es": "Todas las marcas y nombres comerciales de terceros (incluyendo OTIS, KONE, Schindler, ThyssenKrupp, Monarch, etc.) se mencionan únicamente con fines de compatibilidad técnica y referencia de reemplazo. Todos los derechos pertenecen a sus respectivos titulares; ATS no ostenta relación de representación ni endoso de OEM."
    },
    {
        "cn": "对于未标明原厂正品的部件，一律规范为“建议替换型号”（modelo de reemplazo propuesto）；所有配件出厂前均经过机械配合或电气参数验证，确保符合对应工况标准。",
        "en": "Components not explicitly designated as original factory parts are strictly categorized as \"proposed replacement models\" (modelo de reemplazo propuesto); all items undergo mechanical fit or electrical validation before dispatch to satisfy target operating duty.",
        "es": "Los componentes no designados como repuestos originales se clasifican estrictamente como \"modelo de reemplazo propuesto\"; todos los ítems se someten a verificación dimensional o funcional previa al despacho para asegurar su rendimiento en servicio."
    },
    {
        "cn": "电梯与扶梯属于特种特种设备，所有部件的安装、调试、维护与检修必须由持有相应国家法定资质的特种设备专业工程师或维保机构实施；非资质人员违规操作造成之损失本公司不承担责任。",
        "en": "Elevators and escalators are regulated vertical transportation equipment. Installation, commissioning, maintenance, and inspection must strictly be conducted by certified elevator engineers or licensed maintenance contractors in accordance with local regulations.",
        "es": "Los ascensores y escaleras mecánicas son equipos regulados de transporte vertical. La instalación, ajuste, mantenimiento e inspección deben ser realizados exclusivamente por personal técnico certificado o empresas conservadoras habilitadas."
    },
    {
        "cn": "本册刊载价格为 2026年10月22日 制定之参考基础 FOB 单价（美元 USD，按 USD/CNY 6.71 基准汇率及防御性安全边际核算），未包含国际运费、关税及特定非标加工费；实际交易金额以双方最终签订的正式形式发票（Proforma Invoice）或阿里巴巴信保订单确认单为准。",
        "en": "Prices listed in this catalog represent baseline FOB reference prices in US Dollars (USD) issued on October 22, 2026 (calculated at baseline FX 1 USD = 6.71 CNY with defensive risk margins), excluding international freight, destination customs duties, and non-standard custom machining. Final pricing is governed exclusively by formal Proforma Invoices or confirmed Alibaba Trade Assurance contracts.",
        "es": "Los precios indicados en este catálogo corresponden a valores base de referencia FOB en dólares estadounidenses (USD) emitidos el 22 de octubre de 2026 (calculados a una tasa base de 1 USD = 6.71 CNY con margen preventivo de riesgo), sin incluir flete internacional ni aranceles. El precio final se rige por la Factura Proforma o el contrato formal en Alibaba Trade Assurance."
    },
    {
        "cn": "单票毛重低于 50 KG 的空运快件订单可走便捷通关通道；重载机械设备建议采用熏蒸木箱并选择海运拼箱（LCL）出运，随附提单、箱单、发票及产地证书。",
        "en": "Air express courier shipments with a gross weight under 50 KG qualify for simplified customs clearance. Heavy machinery is recommended to be packed in ISPM-15 wooden crates and shipped via LCL ocean freight with full B/L, packing list, invoice, and Certificate of Origin.",
        "es": "Los envíos courier aéreos con peso bruto inferior a 50 KG califican para despacho simplificado. Para maquinaria pesada se recomienda embalaje en caja de madera tratada ISPM-15 y flete marítimo consolidado (LCL) con juego completo de documentos."
    }
],
    rateNote: {
    "cn": "【价格保护、汇率核算与文件版本说明】本手册所有美元（USD）基准价制定于 2026年10月22日，按基准汇率 1 USD = 6.71 CNY（含 1.2%~1.5% 汇率防风险安全垫，锁汇底线 USD/CNY ≥ 6.60）核算。为应对国际海运、大宗原材料及汇率波动，基准价已上调 30%~50% 防御性边际以规避履约亏损风险；未签约订单如遇结汇汇率偏离基准超过 ±2.5%，ATS 保留按签订日汇率重新核价的权利，最终交易以正式形式发票（Proforma Invoice）为准。",
    "en": "[Price Protection, FX Baseline & Issue Date Notice] All baseline USD prices in this catalog were officially established on October 22, 2026, calculated against a benchmark exchange rate of 1 USD = 6.71 CNY (incorporating a 1.2%–1.5% FX risk cushion, with floor defense threshold USD/CNY >= 6.60). To safeguard against ocean freight volatility, raw material surges, and currency fluctuations, current prices incorporate a 30%–50% defensive contingency margin. In the event of exchange rate shifts exceeding +/- 2.5%, ATS reserves the right to review unconfirmed quotations; formal Proforma Invoices shall prevail.",
    "es": "[Aviso de protección de precios, tasa de cambio y fecha de emisión] Todos los precios base en USD de este catálogo fueron formalmente fijados el 22 de octubre de 2026, calculados sobre una tasa de cambio base de 1 USD = 6.71 CNY (con margen de seguridad cambiaria del 1.2%–1.5% y umbral de protección USD/CNY >= 6.60). Para prevenir pérdidas por fluctuaciones de flete, materias primas o divisas, los precios incluyen un margen preventivo del 30%–50%. Ante variaciones del tipo de cambio superiores al +/- 2.5%, prevalecerá la Factura Proforma formal definitiva."
},
    icons: {
    "belt": "<svg viewBox=\"0 0 48 48\"><path d=\"M6 30c0-8 8-12 18-12s18 4 18 12\"/><path d=\"M6 30v4c0 4 8 6 18 6s18-2 18-6v-4\"/><path d=\"M14 24l-3 8M34 24l3 8\"/></svg>",
    "roller": "<svg viewBox=\"0 0 48 48\"><circle cx=\"24\" cy=\"24\" r=\"14\"/><circle cx=\"24\" cy=\"24\" r=\"5\"/><path d=\"M24 10v-4M24 42v-4M10 24h-4M42 24h-4\"/></svg>",
    "chain": "<svg viewBox=\"0 0 48 48\"><rect x=\"8\" y=\"18\" width=\"9\" height=\"12\" rx=\"2\"/><rect x=\"19\" y=\"18\" width=\"9\" height=\"12\" rx=\"2\"/><rect x=\"30\" y=\"18\" width=\"9\" height=\"12\" rx=\"2\"/><path d=\"M13 24h5M24 24h5\"/></svg>",
    "guide": "<svg viewBox=\"0 0 48 48\"><path d=\"M10 36c0-12 6-20 14-20s14 8 14 20\"/><circle cx=\"16\" cy=\"28\" r=\"2.4\"/><circle cx=\"24\" cy=\"22\" r=\"2.4\"/><circle cx=\"32\" cy=\"28\" r=\"2.4\"/></svg>",
    "pulley": "<svg viewBox=\"0 0 48 48\"><circle cx=\"24\" cy=\"24\" r=\"16\"/><circle cx=\"24\" cy=\"24\" r=\"6\"/><path d=\"M24 8v-3M24 43v-3M8 24H5M43 24h-3M13 13l-2-2M37 37l-2-2M35 13l2-2M11 37l2-2\"/></svg>",
    "vfd": "<svg viewBox=\"0 0 48 48\"><rect x=\"10\" y=\"8\" width=\"28\" height=\"32\" rx=\"3\"/><path d=\"M16 16h6M16 22h6M16 28h6\"/><circle cx=\"32\" cy=\"17\" r=\"2\"/><circle cx=\"32\" cy=\"25\" r=\"2\"/><path d=\"M18 34h12\"/></svg>",
    "hoist": "<svg viewBox=\"0 0 48 48\"><path d=\"M24 6v8\"/><rect x=\"17\" y=\"14\" width=\"14\" height=\"8\" rx=\"2\"/><path d=\"M20 22v4M28 22v4\"/><path d=\"M14 30h20l-3 10H17z\"/></svg>",
    "machine": "<svg viewBox=\"0 0 48 48\"><ellipse cx=\"24\" cy=\"30\" rx=\"14\" ry=\"9\"/><path d=\"M24 21V10\"/><rect x=\"18\" y=\"6\" width=\"12\" height=\"5\" rx=\"2\"/><path d=\"M10 30H4M44 30h-6\"/></svg>",
    "board": "<svg viewBox=\"0 0 48 48\"><rect x=\"8\" y=\"8\" width=\"32\" height=\"32\" rx=\"3\"/><rect x=\"14\" y=\"14\" width=\"10\" height=\"8\" rx=\"1\"/><path d=\"M28 16h6M28 20h6M14 28h6M22 28h12M14 33h8M24 33h6\"/></svg>"
},

    getCategory: function (id) {
      for (var i = 0; i < this.categories.length; i++) {
        if (this.categories[i].id === id) return this.categories[i];
      }
      return this.categories[0];
    },

    getProduct: function (id) {
      for (var i = 0; i < this.products.length; i++) {
        if (this.products[i].id === id) return this.products[i];
      }
      return null;
    }
  };

})(window);

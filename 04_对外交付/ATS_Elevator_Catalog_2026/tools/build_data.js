// tools/build_data.js
// 重新生成纯文本化、层级化（大类 -> 服务 + 产品小类与说明 -> 代表型号与基准价）的完整三语数据
const fs = require('fs');
const path = require('path');

const targetPath = path.resolve(__dirname, '../assets/js/data.js');

const categories = [
  {
    id: 'all',
    cn: '全部商品与服务',
    en: 'All Products & Services',
    es: 'Todos los productos y servicios',
    desc: {
      cn: 'ATS 覆盖电梯与自动扶梯全生命周期维保备件：从电气控制主板、变频驱动专机到扶梯机械易损件、曳引主机与起重设备，提供工厂直采、阿里信保全额担保与灵活的国际物流服务。',
      en: 'ATS provides a comprehensive range of elevator and escalator maintenance components across their full lifecycle: from control boards and inverter drives to escalator mechanical wear parts, traction machines, hoisting tools, and full modernization solutions.',
      es: 'ATS cubre repuestos integrales para ascensores y escaleras mecánicas: desde tarjetas de control y variadores hasta repuestos mecánicos de desgaste, máquinas de tracción, equipos de izaje y paquetes de modernización.'
    }
  },
  {
    id: 'board_ctrl',
    cn: '电气控制与主板系统',
    en: 'Elevator Control Systems & PCB Boards',
    es: 'Sistemas de Control y Tarjetas Electrónicas',
    desc: {
      cn: '涵盖货梯、传菜梯、别墅梯与客梯核心控制主板及液压泵站控制模块；采用全插拔防误插端子设计，空运订单强制拔除纽扣电池以符合航空安全；随箱附赠英西双语现场接线图与 pinout 指针指南。',
      en: 'Covers core control boards and hydraulic controller modules for freight lifts, dumbwaiters, villa elevators, and passenger lifts. Features pluggable green terminal blocks, lithium/coin-battery-free design for air express compliance, and printed bilingual wiring/pinout schematics in every box.',
      es: 'Tarjetas de control principal y módulos de comando hidráulico para montacargas, montaplatos y ascensores de pasajeros. Conectores extraíbles, sin baterías de botón para envíos aéreos seguros y diagramas de conexión bilingües en caja.'
    },
    services: [
      {
        id: 's_pcb_test',
        icon: 'board',
        name: {
          cn: '主板参数预烧录与通电测试服务',
          en: 'PCB Pre-programming & Power-On Testing',
          es: 'Preprogramación de Parámetros y Pruebas en Banco'
        },
        desc: {
          cn: '根据买家现场梯型、层站数与平层传感器常开/常闭定义，出厂前完成固件烧录与逻辑验证，提供测试回执视频。',
          en: 'Factory firmware flashing and logic validation tailored to the buyer shaft stops, floor sensors (NO/NC), and leveling parameters before dispatch, accompanied by test bench video.',
          es: 'Programación de firmware y validación lógica en fábrica según paradas, sensores de nivelación (NA/NC) y parámetros del comprador antes del despacho con video de prueba.'
        }
      },
      {
        id: 's_pcb_diag',
        icon: 'board',
        name: {
          cn: '接线端子定义转接与远程排障',
          en: 'Pinout Mapping & Remote Troubleshooting',
          es: 'Diagramas de Conexión y Diagnóstico Remoto'
        },
        desc: {
          cn: '针对老旧停产控制箱提供端子对照定义转换图，工程师在线指导门联锁、安全回路与超速保护接线调试。',
          en: 'Provides terminal definition conversion schematics for discontinued legacy controllers, with online engineer guidance for safety loops and door interlocks.',
          es: 'Entrega diagramas de equivalencia para controladores obsoletos, con asistencia técnica remota para circuitos de seguridad y enclavamientos de puertas.'
        }
      }
    ],
    subcategories: [
      {
        id: 'sub_freight_ctrl',
        name: {
          cn: '货梯与杂物梯通用控制主板',
          en: 'Universal Freight & Cargo Lift Control Boards',
          es: 'Tarjetas de Control para Montacargas y Montaplatos'
        },
        desc: {
          cn: '适用于1~6层外控式货梯、导轨式升降平台与传菜梯，支持开门联动、平层/急停/极限双保护回路，配导轨式固定底座与插拔端子。',
          en: 'Designed for 1-6 stop external freight lifts, guide rail cargo hoists, and dumbwaiters. Features door interlock linkage, dual safety stop loops, and DIN-rail mounting base.',
          es: 'Para montacargas exteriores de 1 a 6 paradas, plataformas de carga y montaplatos. Incluye enclavamiento de puertas, lazo de seguridad doble y base para riel DIN.'
        },
        highlights: {
          cn: '防误插端子 · 宽电压设计 · 即装即用',
          en: 'Pluggable terminals · Wide voltage · Ready to install',
          es: 'Terminales enchufables · Voltaje amplio · Listo para instalar'
        },
        productIds: ['fsz']
      },
      {
        id: 'sub_villa_ctrl',
        name: {
          cn: '别墅梯与客梯一体化微机控制器',
          en: 'Villa & Passenger Lift Intelligent Controllers',
          es: 'Controladores Inteligentes para Ascensores Residenciales'
        },
        desc: {
          cn: '适用于多层客梯与高端别墅梯，集成智能调度与故障自诊断，宽电压抗干扰设计，出厂预调参数，免纽扣电池航空合规直发。',
          en: 'Engineered for multi-floor passenger and villa elevators. Integrated dispatch logic, fault self-diagnostics, anti-interference design, and compliant coin-battery-free air shipping.',
          es: 'Para ascensores de pasajeros y residenciales multifamiliares. Lógica de despacho integrada, autodiagnóstico de fallas y despacho aéreo seguro sin baterías.'
        },
        highlights: {
          cn: '微机调度 · 故障自检 · 航空合规',
          en: 'Microcomputer dispatch · Auto diagnostic · Air cargo safe',
          es: 'Control por microcomputadora · Autodiagnóstico · Envío aéreo seguro'
        },
        productIds: ['ec500']
      },
      {
        id: 'sub_hyd_ctrl',
        name: {
          cn: '液压升降平台专用防挤压控制器',
          en: 'Hydraulic Lift Anti-Crush Control Modules',
          es: 'Módulos Anti-Aplastamiento para Plataformas Hidráulicas'
        },
        desc: {
          cn: '专为液压泵站与剪叉平台设计，支持电动推杆、压力变送器信号检测与下降防挤压安全联锁保护。',
          en: 'Specifically built for hydraulic power units and scissor lifts. Interfaces with electric pushrods, pressure transducers, and anti-crush safety cut-offs.',
          es: 'Especial para centrales hidráulicas y plataformas de tijera. Conexión con actuadores, transductores de presión y corte de seguridad anti-aplastamiento.'
        },
        highlights: {
          cn: '压力检测 · 推杆联动 · 安全防坠',
          en: 'Pressure sensing · Actuator linkage · Anti-fall safety',
          es: 'Sensado de presión · Enlace con actuador · Seguridad anti-caída'
        },
        productIds: ['hyd']
      },
      {
        id: 'sub_board_acc',
        name: {
          cn: '呼梯显示板与楼层指示器配件',
          en: 'Call Display Boards & Indicator Modules',
          es: 'Tarjetas de Visualización y Módulos Indicadores'
        },
        desc: {
          cn: '包含十进制与 BCD 码数码管显示板、点阵发光板、到站钟蜂鸣报警模块及配线辅助接插件。',
          en: 'Covers decimal and BCD seven-segment display boards, LED dot matrices, arrival chimes, and wire harness terminal accessories.',
          es: 'Incluye tarjetas de display BCD/decimal de 7 segmentos, matrices de puntos LED, timbres de llegada y conectores auxiliares.'
        },
        highlights: {
          cn: '高亮显示 · 兼容多协议 · 耐用稳定',
          en: 'High brightness · Multi-protocol compatible · Durable',
          es: 'Alta luminosidad · Compatible multiprotocolo · Robusto'
        },
        productIds: []
      }
    ]
  },
  {
    id: 'vfd_drive',
    cn: '变频驱动与电梯专机',
    en: 'Variable Frequency Drives (VFD) & Inverters',
    es: 'Variadores de Frecuencia (VFD) y Gabinetes Integrados',
    desc: {
      cn: '汇集电梯专用一体化驱动器与重载矢量变频器，兼容 Monarch 默纳克 NICE3000、K-DRIVE KD700 及主流异步/永磁同步主机；针对 200-240V/380V 多制式电网，提供成熟的平层精度调校与现场替换技术支持。',
      en: 'Integrated elevator-dedicated inverters and heavy-duty vector drives compatible with Monarch NICE3000, K-DRIVE KD700, and leading asynchronous/PMSM gearless traction motors. Configured for 200-240V and 380V grids with direct field leveling tuning support.',
      es: 'Variadores vectoriales y gabinetes integrados dedicados para tracción síncrona y asíncrona (Monarch NICE3000, K-DRIVE KD700). Diseñados para redes 220V trifásicas y 380V con soporte técnico de nivelación.'
    },
    services: [
      {
        id: 's_vfd_sizing',
        icon: 'vfd',
        name: {
          cn: '驱动器功率与电网制式选型校核',
          en: 'Drive Sizing & Grid Voltage Matching',
          es: 'Cálculo de Potencia y Adecuación de Red'
        },
        desc: {
          cn: '根据买家所在国电网（如拉美 220V 三相 / 欧洲 380V-400V）与主机额定电流核算驱动冗余，避免起动过流跳闸。',
          en: 'Verifies drive current headroom against target country grid voltages (e.g. LatAm 220V 3-phase vs Europe 380-400V) to prevent start-up overcurrent trips.',
          es: 'Verifica la capacidad de corriente según la red local (220V trifásica en LatAm vs 380V en Europa) para evitar disparos por sobrecorriente al arranque.'
        }
      },
      {
        id: 's_vfd_macro',
        icon: 'vfd',
        name: {
          cn: '抱闸时序与平层曲线宏参数预设',
          en: 'Brake Timing & S-Curve Macro Setup',
          es: 'Configuración de Tiempos de Freno y Curvas S'
        },
        desc: {
          cn: '出厂写入抱闸开启延时、加减速 S 曲线与零速力矩保持参数，保障乘梯无顿挫感与平层零落差。',
          en: 'Pre-configures mechanical brake release timing, jerk-free S-curve deceleration, and zero-speed holding torque for smooth riding.',
          es: 'Preprogramación de tiempos de apertura de freno, curvas S suaves de aceleración y par a velocidad cero para nivelación exacta.'
        }
      }
    ],
    subcategories: [
      {
        id: 'sub_vfd_dedicated',
        name: {
          cn: '电梯专用高性能重载矢量变频器',
          en: 'Elevator Dedicated Heavy-Duty Vector Inverters',
          es: 'Variadores Vectoriales de Alto Rendimiento para Elevación'
        },
        desc: {
          cn: '覆盖 3.7kW~18.5kW（含 7.5kW/10HP 黄金功率段），内置抱闸逻辑控制、起动转矩补偿、零速悬停与超载自保护。',
          en: 'Spans 3.7kW to 18.5kW ratings (featuring the 7.5kW/10HP golden range). Features integrated brake sequencing, roll-back prevention, and overload safety.',
          es: 'Rango de 3.7kW a 18.5kW (incluyendo el estándar de 7.5kW/10HP). Secuencia de freno integrada, prevención de retroceso y protección contra sobrecarga.'
        },
        highlights: {
          cn: '7.5kW/10HP 黄金段 · 抱闸逻辑 · 零速悬停',
          en: '7.5kW/10HP core rating · Brake sequencing · Zero-speed hold',
          es: 'Rango clave 7.5kW/10HP · Secuencia de freno · Par en parada'
        },
        productIds: ['kdrive']
      },
      {
        id: 'sub_vfd_integrated',
        name: {
          cn: '一体化电梯专机与驱控集成系统',
          en: 'Integrated Drive & Control Elevator Cabinets',
          es: 'Gabinetes Integrados de Maniobra y Tracción'
        },
        desc: {
          cn: '默纳克 NICE3000、新时达及同级驱控一体机，逻辑控制与变频驱动高度集成，减少机房布线达 60%，支持多段曲线平层。',
          en: 'Monarch NICE3000 and equivalent integrated controllers combining logic and vector driving into one cabinet, cutting machine room wiring by up to 60%.',
          es: 'Monarch NICE3000 y equivalentes que integran control lógico y tracción en un solo gabinete, reduciendo el cableado de sala de máquinas hasta un 60%.'
        },
        highlights: {
          cn: '高度集成 · 减少60%布线 · 行业标杆方案',
          en: 'Highly integrated · 60% less wiring · Industry benchmark',
          es: 'Alta integración · 60% menos cables · Estándar de la industria'
        },
        productIds: ['nice3000']
      }
    ]
  },
  {
    id: 'esc_wear',
    cn: '自动扶梯运转与机械易损件',
    en: 'Escalator Drive & Mechanical Wear Components',
    es: 'Repuestos de Desgaste para Escaleras Mecánicas',
    desc: {
      cn: '提供扶手带（标准截面与 C 型闭口）、高耐磨聚氨酯包胶滚轮、梯级踏板、梯级链与驱动轮等全套商用维保配件；实测米数激光核验，熏蒸木箱或控制单箱毛重在 50 KG 以内走快件绿色通道。',
      en: 'Supplies commercial escalator wear components including vulcanized handrails (standard & C-profile), polyurethane-coated step rollers, aluminum alloy steps, return step chains, and machined heavy drive pulleys. Measured by verified millimeters, packed in ISPM15 crates or <50 KG express cartons.',
      es: 'Componentes de desgaste para escaleras mecánicas y rampas: pasamanos vulcanizados continuos, rodillos de poliuretano, peldaños de aluminio, cadenas de retorno y poleas pesadas mecanizadas. Despachos <50 KG para canal courier rápido.'
    },
    services: [
      {
        id: 's_esc_measure',
        icon: 'chain',
        name: {
          cn: '异型易损件尺寸测绘与图纸比对',
          en: 'Wear Part Dimensioning & Cross-Referencing',
          es: 'Cotejo Dimensional y Verificación de Planos'
        },
        desc: {
          cn: '针对停产老旧扶梯零部件，通过买家提供的轴承内径、滚轮外径、齿板节距实测照片，匹配高耐磨工程塑料模具。',
          en: 'Precision cross-referencing for obsolete escalator parts using customer bore/diameter/tooth-pitch measurements to match durable tooling.',
          es: 'Identificación precisa de repuestos obsoletos mediante cotas de eje, diámetro exterior y paso de dientes para garantizar compatibilidad.'
        }
      },
      {
        id: 's_esc_vulcan',
        icon: 'belt',
        name: {
          cn: '扶手带周长激光核验与闭环硫化',
          en: 'Handrail Laser Length Sizing & Vulcanization',
          es: 'Vulcanizado Continuo y Calibración de Pasamanos'
        },
        desc: {
          cn: '按扶梯实际梯路定做连续闭环硫化扶手带，钢丝骨架均匀受力，出厂经疲劳拉伸试验，杜绝现场搭接断裂风险。',
          en: 'Custom continuous endless vulcanized handrails with embedded high-tensile steel cords, fatigue-tested before export to eliminate field splice failures.',
          es: 'Pasamanos vulcanizados continuos con alma de acero de alta resistencia, probados contra fatiga para evitar empalmes en obra.'
        }
      }
    ],
    subcategories: [
      {
        id: 'sub_esc_handrails',
        name: {
          cn: '自动扶梯与人行道扶手带总成',
          en: 'Escalator & Moving Walk Handrails',
          es: 'Pasamanos para Escaleras Mecánicas y Rampas'
        },
        desc: {
          cn: '采用耐候型聚氨酯与高强抗拉钢丝骨架，覆盖标准C型截面与斜坡人行道型，抗紫外线、耐油脂腐蚀，保障稳定同步运行。',
          en: 'Weather-resistant polyurethane with embedded high-tensile steel cords. Covers standard C-profiles and inclined moving walk profiles.',
          es: 'Poliuretano resistente a la intemperie con cables de acero de alta resistencia. Perfiles C estándar y para rampas móviles.'
        },
        highlights: {
          cn: '高抗拉钢丝芯 · C型闭口 · 激光测长',
          en: 'High-tensile steel core · C-profile · Laser verified',
          es: 'Alma de acero · Perfil C continuo · Medición láser'
        },
        productIds: ['sjechand', 'chand']
      },
      {
        id: 'sub_esc_rollers',
        name: {
          cn: '聚氨酯梯级轮、导向轮与承重轴承轮',
          en: 'Polyurethane Step Rollers & Guide Wheels',
          es: 'Rodillos de Peldaño en Poliuretano y Rodamientos'
        },
        desc: {
          cn: '采用高回弹聚氨酯包胶轮体，内嵌深沟球轴承（如6204-2RS），动平衡优良，运转噪音低，有效降低轨道磨损。',
          en: 'High-rebound polyurethane tire bonded to deep-groove ball bearings (e.g. 6204-2RS). Quiet operation and extended track lifespan.',
          es: 'Banda de poliuretano de alta resiliencia vulcanizada sobre rodamientos rígidos (ej. 6204-2RS). Marcha silenciosa y bajo desgaste.'
        },
        highlights: {
          cn: '耐磨PU包胶 · 6204-2RS · 低噪音动平衡',
          en: 'Wear-resistant PU · 6204-2RS · Low noise balanced',
          es: 'Poliuretano antidesgaste · 6204-2RS · Marcha silenciosa'
        },
        productIds: ['r6204']
      },
      {
        id: 'sub_esc_steps',
        name: {
          cn: '铝合金梯级踏板与不锈钢人行道踏板',
          en: 'Escalator Steps & Stainless Walkway Pallets',
          es: 'Peldaños de Aluminio y Paletas Inoxidables'
        },
        desc: {
          cn: '600mm / 800mm / 1000mm 铝合金高压压铸梯级与不锈钢人行道踏板，适配康力、西子奥的斯、通力、申龙、梅轮等主流梯型。',
          en: 'Die-cast aluminum steps and stainless pallets (600/800/1000mm) compatible with Canny, Xizi Otis, KONE, Shenlong, and Meilun escalators.',
          es: 'Peldaños de fundición de aluminio y paletas inoxidables (600/800/1000mm) para Canny, Xizi Otis, KONE, Shenlong y Meilun.'
        },
        highlights: {
          cn: '压铸一体成型 · 三边黄边警示 · 承载合规',
          en: 'Die-cast integrated · 3 yellow safety borders · Compliant',
          es: 'Fundición en una pieza · 3 franjas amarillas · Normado'
        },
        productIds: ['pedal']
      },
      {
        id: 'sub_esc_chains',
        name: {
          cn: '梯级驱动链条与压紧链总成',
          en: 'Step Chains & Drive Transmission Chains',
          es: 'Cadenas de Peldaños y Cadenas de Tracción'
        },
        desc: {
          cn: '高强度合金钢热处理滚子链、主驱动链、压紧链与回转链，节距精准，抗疲劳断裂，保障平稳无顿挫运行。',
          en: 'Heat-treated alloy steel roller chains, main drive chains, tensioning chains, and turnaround chains engineered for zero-jerk operation.',
          es: 'Cadenas de rodillos en acero aleado tratado térmicamente, cadenas principales y de retorno para tracción uniforme sin tirones.'
        },
        highlights: {
          cn: '合金热处理 · 精密节距 · 抗疲劳拉伸',
          en: 'Alloy heat treated · Precision pitch · Fatigue resistant',
          es: 'Tratamiento térmico · Paso exacto · Resistente a la fatiga'
        },
        productIds: ['chain']
      },
      {
        id: 'sub_esc_combs',
        name: {
          cn: '扶梯安全梳齿板与导向支架组件',
          en: 'Escalator Comb Plates & Safety Guides',
          es: 'Placas Portapeines y Guías de Seguridad'
        },
        desc: {
          cn: '扶梯出入口安全第一道防线，高韧性塑胶齿块与铝合金承重板，带有安全触点联动槽，异物卡入即刻停梯。',
          en: 'Primary safety barrier at boarding zones: high-impact plastic teeth and aluminum backing plates with micro-switch trip cut-outs.',
          es: 'Primera barrera de seguridad en embarques: peines plásticos de alto impacto y placas de aluminio con disparo de microinterruptor.'
        },
        highlights: {
          cn: '安全互锁 · 防夹保护 · 易拆装替换',
          en: 'Safety interlock · Anti-trap protection · Easy swap',
          es: 'Interbloqueo de seguridad · Anti-atrapamiento · Fácil recambio'
        },
        productIds: ['guide']
      },
      {
        id: 'sub_esc_pulleys',
        name: {
          cn: '扶手带驱动摩擦轮与大传动链轮',
          en: 'Handrail Friction Drive Wheels & Large Sprockets',
          es: 'Poleas de Fricción de Pasamanos y Ruedas Dentadas'
        },
        desc: {
          cn: '特种耐磨天然橡胶复合轮缘，高摩擦系数传动，防止扶手带打滑脱轨，保持与梯级运行速率绝对同步。',
          en: 'Wear-resistant rubber composite rims delivering high-friction grip to eliminate handrail slip and ensure step synchronization.',
          es: 'Ruedas de fricción recubiertas en caucho de alto coeficiente para evitar patinamiento y sincronizar velocidad con peldaños.'
        },
        highlights: {
          cn: '高摩擦配方 · 刚度动平衡 · 杜绝打滑',
          en: 'High friction rubber · Dynamic balance · No slipping',
          es: 'Caucho de alta fricción · Balanceo dinámico · Sin patinar'
        },
        productIds: ['pulley']
      }
    ]
  },
  {
    id: 'traction_hoist',
    cn: '曳引系统与井道起重安装',
    en: 'Traction Machines & Hoisting Equipment',
    es: 'Máquinas de Tracción y Equipos de Izaje en Pozo',
    desc: {
      cn: '包含无齿轮永磁同步（PMSM）曳引机、替换用定子线圈及井道施工专用 1-2 吨长链电动葫芦；对无原厂授权部件均规范标注为“建议替换型号”，真实严谨，配备完整的机械安装图纸与电气工况确认。',
      en: 'Includes PMSM gearless traction machines, replacement stator coils, and 1-2 ton long-chain hoists (20-30m dual chain) engineered for shaft installation and car/counterweight rigging. Unofficial replacement units are strictly denoted as proposed replacement models.',
      es: 'Máquinas de tracción PMSM sin engranajes, estátors de bobinado y polipastos eléctricos de cadena (1-2 T, 20-30 m) para montaje e izaje en pozo. Denominados estrictamente como modelos de reemplazo propuestos.'
    },
    services: [
      {
        id: 's_trac_sizing',
        icon: 'machine',
        name: {
          cn: '曳引主机载荷、速比与槽型校核',
          en: 'Traction Load Sizing & Sheave Groove Verification',
          es: 'Cálculo de Carga de Tracción y Gargantas de Polea'
        },
        desc: {
          cn: '按客梯载重（630kg-1000kg）、梯速（1.0-2.5m/s）及 2:1/1:1 曳引比验算抱闸力矩与钢丝绳比压，出具选型报告。',
          en: 'Calculates required brake torque and rope specific pressure based on rated load (630-1000kg), speed, and roping ratio (2:1/1:1).',
          es: 'Calcula el par de freno y la presión específica de cables según carga útil (630-1000kg), velocidad y suspensión (2:1 / 1:1).'
        }
      },
      {
        id: 's_trac_crate',
        icon: 'machine',
        name: {
          cn: '重载设备出口熏蒸木箱封装与防锈处理',
          en: 'ISPM-15 Wooden Crating & Anti-Corrosion Packing',
          es: 'Embalaje de Madera Tratada ISPM-15 y Anticorrosión'
        },
        desc: {
          cn: '主机及定子表面加涂气相防锈油，高强度螺栓底座固定于 IPPC 熏蒸复合木箱，满足海运拼箱 45 天无潮蚀。',
          en: 'Heavy machines coated with VCI anti-rust oil and bolt-secured in IPPC-compliant ISPM-15 crates for 45-day ocean transit protection.',
          es: 'Equipos tratados con aceite inhibidor de corrosión VCI y apernados a cajas de madera tratada bajo norma IPPC para tránsito marítimo.'
        }
      }
    ],
    subcategories: [
      {
        id: 'sub_trac_gearless',
        name: {
          cn: '永磁同步无齿轮曳引机总成',
          en: 'PMSM Gearless Traction Machines',
          es: 'Máquinas de Tracción PMSM Sin Engranajes'
        },
        desc: {
          cn: '紧凑薄型无机房结构，高效节能，运行噪音低于 50dB，免更换润滑油（建议替换型号，中性规范标注）。',
          en: 'Compact pancake and slimline machine-room-less (MRL) design. Highly energy efficient with silent operation <50dB. Denoted strictly as proposed replacement models.',
          es: 'Diseño ultra compacto para ascensores con o sin sala de máquinas. Ahorro energético y operación silenciosa <50dB. Identificados como modelo de reemplazo propuesto.'
        },
        highlights: {
          cn: 'PMSM 节能 · 无机房适用 · 建议替换型号',
          en: 'PMSM efficient · MRL ready · Proposed replacement',
          es: 'Eficiencia PMSM · Apto sin sala · Reemplazo propuesto'
        },
        productIds: ['frd27m', 'otismachine']
      },
      {
        id: 'sub_trac_stator',
        name: {
          cn: '曳引机定子线圈与电机备件',
          en: 'Traction Motor Stators & Rewound Coils',
          es: 'Estátors Rebobinados y Repuestos de Motor'
        },
        desc: {
          cn: '高品质无氧铜绕组真空浸漆定子，绝缘等级达 H 级，耐温抗老化，支持原厂规格同级重绕替换。',
          en: 'Class-H insulated vacuum-pressure impregnated stators wound with oxygen-free copper. Restores traction motor duty cycle.',
          es: 'Estátors impregnados al vacío con cobre libre de oxígeno y aislamiento térmico clase H para restauración de motores de tracción.'
        },
        highlights: {
          cn: 'H级绝缘 · 无氧铜线组 · 真空压力浸漆',
          en: 'Class-H insulation · Oxygen-free copper · VPI treated',
          es: 'Aislamiento Clase H · Cobre sin oxígeno · Tratamiento VPI'
        },
        productIds: ['otisstator']
      },
      {
        id: 'sub_trac_hoist',
        name: {
          cn: '井道施工安装专用长链电动葫芦',
          en: 'Shaft Installation Heavy-Duty Chain Hoists',
          es: 'Polipastos Eléctricos de Cadena para Montaje en Pozo'
        },
        desc: {
          cn: '额定载荷 1T~2T，配 20m~30m 淬火双链条、上下双向限位行程开关与工业无线手柄，专用于井道内轿厢吊装与对重组装。',
          en: '1-2 Ton capacity with 20-30m hardened dual alloy chains, upper/lower limit cut-off switches, and industrial remote for shaft rigging.',
          es: 'Capacidad 1-2 T con cadenas gemelas templadas de 20-30m, finales de carrera superior/inferior y control remoto para izaje en pozo.'
        },
        highlights: {
          cn: '1-2吨载荷 · 20-30m淬火双链 · 双向上极限位',
          en: '1-2 Ton rating · 20-30m dual chain · Dual limit switch',
          es: 'Capacidad 1-2 T · Cadena 20-30m · Final de carrera doble'
        },
        productIds: ['hoist']
      },
      {
        id: 'sub_trac_acc',
        name: {
          cn: '导轨润滑油杯与极限安全开关',
          en: 'Guide Rail Lubricators & Limit Switches',
          es: 'Aceiteras de Riel y Finales de Carrera de Seguridad'
        },
        desc: {
          cn: '自动重力与毛毡吸附导轨滴油润滑器、重锤导向管、电梯强迫换速开关及底坑终端极限限位开关。',
          en: 'Gravity felt-wick rail lubricators, counterweight guide tubes, forced slowdown limit switches, and terminal safety switches.',
          es: 'Aceiteras de mecha para lubricación de rieles, tubos guía de contrapeso y finales de carrera para desaceleración forzada.'
        },
        highlights: {
          cn: '均匀导向润滑 · 灵敏急停断开 · 工业级防护',
          en: 'Uniform rail lubrication · Instant stop · Industrial rating',
          es: 'Lubricación uniforme de riel · Parada instantánea · Uso rudo'
        },
        productIds: []
      }
    ]
  },
  {
    id: 'door_comm',
    cn: '门机系统、轿厢操纵与应急通信',
    en: 'Door Operators, Operating Panels & Intercoms',
    es: 'Operadores de Puerta, Botoneras y Comunicación',
    desc: {
      cn: '涵盖不锈钢 LOP 厅外召唤盒、COP 轿厢操纵箱、门机控制器与安全联锁套件；配备受限物理钥匙锁与高寿命微动按钮，与 ATS 控制系统实现端对端免破线即插即用，显著降低公共与住宅梯改造成本。',
      en: 'Encompasses stainless steel Landing Operating Panels (LOP), Car Operating Panels (COP), door operators, and safety interlocks. Equipped with restricted physical keys, long-life illuminated buttons, and plug-and-play wiring matching ATS control modules.',
      es: 'Botoneras de pasillo LOP en acero inoxidable 304, botoneras de cabina COP, operadores de puerta y enclavamientos de seguridad. Conexión directa plug-and-play con tarjetas de control ATS.'
    },
    services: [
      {
        id: 's_cop_custom',
        icon: 'board',
        name: {
          cn: '操纵面板激光打标、开孔与盲文定制',
          en: 'Panel Laser Cut-Out, Etching & Braille Customization',
          es: 'Corte Láser, Grabado de Logotipos y Sistema Braille'
        },
        desc: {
          cn: '支持买家根据建筑层标定制按键文字、客户公司 Logo 激光雕刻、残障人士标准凸起盲文及特种门禁刷卡开孔。',
          en: 'Customized floor legends, customer logo laser etching, standard tactile Braille markings, and access control reader cutouts.',
          es: 'Personalización de leyendas de pisos, grabado láser de marca corporativa, caracteres Braille normalizados y ranuras para control de acceso.'
        }
      },
      {
        id: 's_door_wiring',
        icon: 'board',
        name: {
          cn: '门机改造接线图与转接方案设计',
          en: 'Door Operator Retrofit Schematics',
          es: 'Diagramas de Interconexión de Operadores de Puerta'
        },
        desc: {
          cn: '为老旧交流门机替换为永磁变频门机提供开门力矩、门刀伸缩行程与关门防夹安全触点转接指南。',
          en: 'Provides torque curve matching, mechanical vane travel schematics, and re-opening safety loop integration for PMSM door operator upgrades.',
          es: 'Guías de cableado para actualizar operadores AC obsoletos a operadores PMSM síncronos con ajuste de torque y lazo de reapertura.'
        }
      }
    ],
    subcategories: [
      {
        id: 'sub_door_lop',
        name: {
          cn: '厅外外呼盒 (LOP) 与召唤面板',
          en: 'Landing Operating Panels (LOP) & Stations',
          es: 'Botoneras de Pasillo (LOP) y Placas de Llamada'
        },
        desc: {
          cn: '304拉丝不锈钢抗指纹面板，集成7段数码管/点阵楼层显示器、应急警铃、钥匙开关与盲文微动按钮。',
          en: 'Brushed AISI 304 stainless steel surface mount and flush panels. Equipped with LED indicators, emergency bells, and Braille buttons.',
          es: 'Placas en acero inoxidable AISI 304 cepillado. Equipadas con display LED de posición, botón de alarma y pulsadores Braille.'
        },
        highlights: {
          cn: '304拉丝不锈钢 · 窄边设计 · 24V微动按键',
          en: 'AISI 304 stainless · Slim profile · 24V microswitches',
          es: 'Inox AISI 304 · Perfil angosto · Pulsadores 24V'
        },
        productIds: ['lop']
      },
      {
        id: 'sub_door_cop',
        name: {
          cn: '轿厢操纵箱 (COP) 与集成按键面板',
          en: 'Car Operating Panels (COP) & In-Car Stations',
          es: 'Botoneras de Cabina (COP) y Paneles Integrados'
        },
        desc: {
          cn: '全高壁挂式或嵌入式轿厢操纵面板，含超载/满载显示、通风照明开关、消防运行钥匙锁与对讲机麦克风孔。',
          en: 'Full-height or wall-mount car operating panels featuring overload indicators, fan/light toggles, fireman switches, and intercom slots.',
          es: 'Paneles de cabina completos o de aplicar con indicación de sobrecarga, interruptor de luz/ventilador, llave de bomberos e intercomunicador.'
        },
        highlights: {
          cn: '集成消防开关 · 点阵楼显 · 模块化端子',
          en: 'Fireman toggle · Dot matrix display · Modular wiring',
          es: 'Llave de bomberos · Display matriz · Conexión modular'
        },
        productIds: ['cop']
      },
      {
        id: 'sub_door_curtain',
        name: {
          cn: '红外线多光束电梯安全光幕',
          en: 'Infrared Multi-Beam Door Safety Light Curtains',
          es: 'Cortinas de Seguridad Fotoeléctricas Infrarrojas'
        },
        desc: {
          cn: '微科/通达通用型数十至百余对红外光束密集交叉扫描，探测高度覆盖门洞全行程，强光自适应防误报，异物遮挡即刻开门。',
          en: 'Dense cross-scanning multi-beam infrared light curtain covering full entrance height. Ambient light immune, triggering immediate door reopening upon obstruction.',
          es: 'Barrera de múltiples haces infrarrojos densos que cubre toda la apertura de puerta. Inmune a luz parásita con reapertura instantánea ante obstáculos.'
        },
        highlights: {
          cn: '密集光束交叉 · 全行程防夹 · 强光抗扰',
          en: 'Dense beams · Full door coverage · Sunlight immune',
          es: 'Haces densos · Cobertura completa · Inmune a la luz'
        },
        productIds: []
      },
      {
        id: 'sub_door_operator',
        name: {
          cn: '变频永磁门机总成与层门联动锁',
          en: 'PMSM Door Operators & Landing Interlocks',
          es: 'Operadores de Puerta PMSM y Enclavamientos'
        },
        desc: {
          cn: '变频同步带传动，闭环编码器反馈，开关门加减速平稳柔和，具备遇阻反弹自保护与机械联锁门刀。',
          en: 'Synchronous belt drive with encoder closed-loop control. Smooth variable-speed door movement, obstruction bounce-back, and door clutch interlocks.',
          es: 'Transmisión por correa sincrónica con lazo cerrado por encoder. Movimiento suave, reapertura por esfuerzo y espadín de arrastre.'
        },
        highlights: {
          cn: '永磁变频调速 · 遇阻柔和反弹 · 机械联锁可靠',
          en: 'PMSM variable speed · Obstacle bounce · Sturdy clutch',
          es: 'Velocidad variable PMSM · Rebote suave · Espadín robusto'
        },
        productIds: []
      }
    ]
  },
  {
    id: 'retrofit_kits',
    cn: '旧梯现代化改造与一站式维保服务',
    en: 'Modernization Packages & Technical Support',
    es: 'Kits de Modernización y Servicios Integrales',
    desc: {
      cn: '面向老旧梯与停产机型量身定制的“主板+变频器+按钮”一体化改造电气包，以及全球稀缺配件寻源、按图打样开模和国际清关物流方案；帮助海外维保商以最低改造成本重获设备可靠性。',
      en: 'Turnkey electrical modernization packages (Controller Board + Inverter + COP/LOP) for aging or discontinued elevators, along with global hard-to-find part sourcing, custom drawing manufacturing, and door-to-door customs logistics support.',
      es: 'Paquetes completos de modernización eléctrica (Tarjeta + Variador + Botoneras) para ascensores obsoletos, búsqueda global de repuestos descatalogados, fabricación a medida según plano y soporte logístico de importación.'
    },
    services: [
      {
        id: 's_turnkey_mod',
        icon: 'board',
        name: {
          cn: '老旧电梯电气全套现代化改造方案',
          en: 'Turnkey Electrical Modernization Packages',
          es: 'Paquetes Llave en Mano de Modernización Eléctrica'
        },
        desc: {
          cn: '整套替换继电器旧柜，换装一体化微机控制柜、新随行电缆与井道感应开关，工期短见效快。',
          en: 'Complete replacement of aging relay cabinets with integrated microcomputer controllers, high-flex traveling cables, and bistable magnetic sensors.',
          es: 'Reemplazo integral de tableros a relés obsoletos por gabinetes microprocesados integrados, cable viajero flexible y sensores biestables.'
        }
      },
      {
        id: 's_hyd_safety',
        icon: 'board',
        name: {
          cn: '液压升降平台防坠与安全阀改造',
          en: 'Hydraulic Safety & Burst Valve Retrofits',
          es: 'Actualización de Seguridad y Válvulas Paracaídas Hidráulicas'
        },
        desc: {
          cn: '加装单向防爆裂阀、防坠安全钳与压力感应切断装置，消除升降平台管道破裂坠落风险。',
          en: 'Retrofits pipe burst safety valves, progressive safety gears, and overload pressure switches to prevent hydraulic platform dropping.',
          es: 'Instalación de válvulas paracaídas contra rotura de mangueras, cuñas de frenado progresivo y presostatos de corte por sobrepresión.'
        }
      },
      {
        id: 's_trade_assurance',
        icon: 'machine',
        name: {
          cn: 'Alibaba 阿里信保 100% 资金全额担保',
          en: 'Alibaba Trade Assurance 100% Escrow Protection',
          es: 'Garantía Comercial Alibaba Trade Assurance 100%'
        },
        desc: {
          cn: '通过阿里巴巴官方平台生成正式信保订单并打入监管账户，货物验收合格后结汇，资金安全无忧。',
          en: 'Orders processed via Alibaba Trade Assurance escrow system with verified bank accounts, protecting payment until verified delivery.',
          es: 'Pagos protegidos bajo fideicomiso oficial de Alibaba Trade Assurance en cuenta verificada hasta la recepción conforme del pedido.'
        }
      },
      {
        id: 's_air_express',
        icon: 'chain',
        name: {
          cn: '<50 KG 空运快件门到门极速交付',
          en: 'Air Express Courier (<50 KG Door-to-Door)',
          es: 'Envíos Aéreos Rápidos Puerta a Puerta (<50 KG)'
        },
        desc: {
          cn: '针对急停停梯故障备件，控制单票毛重低于 50 KG 走快递快速清关绿色通道，4-7 个工作日直达维保现场。',
          en: 'Emergency courier shipments strictly managed under 50 KG gross weight to bypass formal customs delays, arriving in 4-7 business days.',
          es: 'Despachos de emergencia con peso bruto inferior a 50 KG para aduana simplificada, entregando en faena en 4 a 7 días hábiles.'
        }
      },
      {
        id: 's_ocean_lcl',
        icon: 'pulley',
        name: {
          cn: '海运大件拼箱 (LCL) 出口与正规报关',
          en: 'LCL Ocean Shipping & Custom Documentation',
          es: 'Carga Marítima Consolidada (LCL) y Documentación'
        },
        desc: {
          cn: '重载曳引机与批量扶梯踏板专业木箱包装订舱，提供正规商业发票、装箱单与产地证（CO/Form E/RUT适配）。',
          en: 'Ocean freight consolidation for heavy traction machines and bulk escalator steps with commercial invoices, packing lists, and certificates of origin.',
          es: 'Consolidación marítima para cargas pesadas como máquinas y peldaños con factura comercial formal, lista de empaque y certificado de origen.'
        }
      },
      {
        id: 's_global_source',
        icon: 'vfd',
        name: {
          cn: '停产老旧料号全球逆向寻源与打样',
          en: 'Global Sourcing for Discontinued Spare Parts',
          es: 'Búsqueda Global de Repuestos Descatalogados'
        },
        desc: {
          cn: '依托长三角与珠三角电梯产业带供应链数据库，针对欧美老梯停产备件提供同级材质替代品或定制开模打样。',
          en: 'Leverages industrial cluster supply networks across Yangtze River Delta to source or custom-manufacture exact form-fit-function replacements.',
          es: 'Búsqueda técnica y fabricación a medida en los polos industriales chinos de componentes descatalogados para ascensores europeos y americanos.'
        }
      }
    ],
    subcategories: [
      {
        id: 'sub_retro_electrical',
        name: {
          cn: '现代化控制柜升级成套电气套件',
          en: 'Turnkey Modernization Control Electrical Kits',
          es: 'Kits Eléctricos para Modernización de Cuadros de Maniobra'
        },
        desc: {
          cn: '包含一体化控制柜、高柔性随行扁电缆、井道磁开关、门区传感器及预制转接线束，工期短见效快。',
          en: 'Pre-wired kit encompassing integrated control cabinet, high-flex traveling flat cables, shaft magnetic switches, and plug-and-play wiring looms.',
          es: 'Conjunto precableado con cuadro de maniobra integrado, cable plano viajero flexible, interruptores magnéticos y arneses de interconexión.'
        },
        highlights: {
          cn: '成套预制 · 降低停梯工期 · 适配主流曳引机',
          en: 'Pre-wired turnkey · Minimal downtime · PMSM/Geared fit',
          es: 'Kit precableado · Mínimo tiempo fuera de servicio · Universal'
        },
        productIds: []
      },
      {
        id: 'sub_retro_consumables',
        name: {
          cn: '维保常备耗材与应急易损件包',
          en: 'Elevator Maintenance Consumable & Emergency Packs',
          es: 'Kits de Mantenimiento Preventivo y Repuestos Críticos'
        },
        desc: {
          cn: '常用规格深沟球轴承、门导靴滑块、限位开关、微动触点、安全释放三角钥匙整套供应。',
          en: 'Essential service package: standard deep-groove bearings, guide shoe inserts, limit switches, micro-contacts, and triangular release keys.',
          es: 'Pack esencial para técnicos: rodamientos estándar, patines de guiado, microrruptores y llaves triangulares de desenclavamiento.'
        },
        highlights: {
          cn: '多品牌通用 · 应急常备 · 降低零散采购成本',
          en: 'Multi-brand universal · Emergency ready · Bulk saving',
          es: 'Universal multimarca · Stock crítico de emergencia · Ahorro'
        },
        productIds: []
      }
    ]
  }
];

const icons = {
  belt: '<svg viewBox="0 0 48 48"><path d="M6 30c0-8 8-12 18-12s18 4 18 12"/><path d="M6 30v4c0 4 8 6 18 6s18-2 18-6v-4"/><path d="M14 24l-3 8M34 24l3 8"/></svg>',
  roller: '<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="14"/><circle cx="24" cy="24" r="5"/><path d="M24 10v-4M24 42v-4M10 24h-4M42 24h-4"/></svg>',
  chain: '<svg viewBox="0 0 48 48"><rect x="8" y="18" width="9" height="12" rx="2"/><rect x="19" y="18" width="9" height="12" rx="2"/><rect x="30" y="18" width="9" height="12" rx="2"/><path d="M13 24h5M24 24h5"/></svg>',
  guide: '<svg viewBox="0 0 48 48"><path d="M10 36c0-12 6-20 14-20s14 8 14 20"/><circle cx="16" cy="28" r="2.4"/><circle cx="24" cy="22" r="2.4"/><circle cx="32" cy="28" r="2.4"/></svg>',
  pulley: '<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="16"/><circle cx="24" cy="24" r="6"/><path d="M24 8v-3M24 43v-3M8 24H5M43 24h-3M13 13l-2-2M37 37l-2-2M35 13l2-2M11 37l2-2"/></svg>',
  vfd: '<svg viewBox="0 0 48 48"><rect x="10" y="8" width="28" height="32" rx="3"/><path d="M16 16h6M16 22h6M16 28h6"/><circle cx="32" cy="17" r="2"/><circle cx="32" cy="25" r="2"/><path d="M18 34h12"/></svg>',
  hoist: '<svg viewBox="0 0 48 48"><path d="M24 6v8"/><rect x="17" y="14" width="14" height="8" rx="2"/><path d="M20 22v4M28 22v4"/><path d="M14 30h20l-3 10H17z"/></svg>',
  machine: '<svg viewBox="0 0 48 48"><ellipse cx="24" cy="30" rx="14" ry="9"/><path d="M24 21V10"/><rect x="18" y="6" width="12" height="5" rx="2"/><path d="M10 30H4M44 30h-6"/></svg>',
  board: '<svg viewBox="0 0 48 48"><rect x="8" y="8" width="32" height="32" rx="3"/><rect x="14" y="14" width="10" height="8" rx="1"/><path d="M28 16h6M28 20h6M14 28h6M22 28h12M14 33h8M24 33h6"/></svg>'
};

// 提取既有 18 款代表商品：完全保留原始价格（只减不增铁律）、型号、6 元组规格，仅移除 img 字段
const rawOldData = fs.readFileSync(path.resolve(__dirname, '../_backup_v1_with_images/index.html'), 'utf8');
// 从 data.js 读取已有商品配置（兼容 IIFE 全局对象与旧版 var 变量声明）
const oldDataJs = fs.readFileSync(path.resolve(__dirname, '../assets/js/data.js'), 'utf8');
let oldProducts = null;

try {
  const fakeGlobal = {};
  const runner = new Function('window', 'global', oldDataJs + '; return (window.ELVCAT && window.ELVCAT.Data) ? window.ELVCAT.Data.products : null;');
  oldProducts = runner(fakeGlobal, fakeGlobal);
} catch (e) {}

if (!oldProducts) {
  const pTag = oldDataJs.indexOf('products:') !== -1 ? 'products:' : 'var products =';
  const sTag = oldDataJs.indexOf('services:') !== -1 ? 'services:' : 'var services =';
  const idxP = oldDataJs.indexOf(pTag);
  const idxS = oldDataJs.indexOf(sTag);
  if (idxP === -1 || idxS === -1) {
    console.error('无法定位 products 变量位置');
    process.exit(1);
  }
  const rawStr = oldDataJs.substring(idxP + pTag.length, idxS).trim();
  const startBracket = rawStr.indexOf('[');
  const endBracket = rawStr.lastIndexOf(']');
  const arrStr = rawStr.substring(startBracket, endBracket + 1);
  oldProducts = (new Function('return ' + arrStr))();
}

// 核心定价映射表：根据用户指令全面涨价 30%——50% 建立防御性边际，防范各类汇率、运费及原材料亏损风险
// 同时严格遵循外贸 B2B 工业品 E1 定价铁律：
// 1. 整数末位锁定为 {2, 5, 6, 8}，绝无 0 结尾；
// 2. 小数尾数严格限定在 {.15, .18, .25, .28, .35, .42, .48, .65, .72, .85, .95}，禁用 .00/.10/.20/.50/.99；
// 3. 询价型号保持 null。
const PRICE_REVISION = {
  fsz:         { price: 76.25,   old: 55.25,   uplift: '+38.01%' },
  ec500:       { price: 108.15,  old: 78.25,   uplift: '+38.21%' },
  hyd:         { price: 78.95,   old: 58.25,   uplift: '+35.54%' },
  kdrive:      { price: 268.95,  old: 195.85,  uplift: '+37.32%' },
  nice3000:    { price: null,    old: null,    uplift: '询价' },
  sjechand:    { price: 988.15,  old: 715.85,  uplift: '+38.04%' },
  chand:       { price: 1058.25, old: 766.85,  uplift: '+37.99%' },
  r6204:       { price: 2.95,    old: 2.25,    uplift: '+31.11%' },
  pedal:       { price: 132.15,  old: 94.85,   uplift: '+39.33%' },
  chain:       { price: 52.72,   old: 38.25,   uplift: '+37.83%' },
  guide:       { price: 36.95,   old: 26.85,   uplift: '+37.62%' },
  pulley:      { price: 162.95,  old: 118.25,  uplift: '+37.80%' },
  frd27m:      { price: null,    old: null,    uplift: '询价' },
  otisstator:  { price: 1382.95, old: 1002.85, uplift: '+37.90%' },
  otismachine: { price: 4092.85, old: 2965.85, uplift: '+38.00%' },
  hoist:       { price: null,    old: null,    uplift: '询价' },
  lop:         { price: 35.15,   old: 24.85,   uplift: '+41.45%' },
  cop:         { price: 58.28,   old: 42.25,   uplift: '+37.94%' }
};

// 清理商品数据，彻底移除 img 属性并赋新定价值
const products = oldProducts.map(p => {
  const pCopy = Object.assign({}, p);
  delete pCopy.img;
  if (PRICE_REVISION[pCopy.id]) {
    pCopy.price = PRICE_REVISION[pCopy.id].price;
  }
  return pCopy;
});

// 全局服务项目（兼容旧逻辑，汇总6大服务）
const services = categories.find(c => c.id === 'retrofit_kits').services.map(s => ({
  id: s.id,
  icon: s.icon,
  name: s.name,
  desc: s.desc
}));

const badges = [
  { icon: 'machine', cn: '工厂直供', en: 'Direct from Factory', es: 'Directo de Fábrica' },
  { icon: 'board', cn: '阿里信保全额担保', en: '100% Alibaba Escrow', es: 'Garantía Alibaba 100%' },
  { icon: 'hoist', cn: '空运海运灵活交付', en: 'Air / Ocean Freight', es: 'Aéreo / Marítimo' },
  { icon: 'belt', cn: '正品采购·严控质量', en: 'Rigorous QC Inspection', es: 'Control de Calidad Riguroso' },
  { icon: 'pulley', cn: '中英西三语技术支持', en: 'Trilingual Tech Support', es: 'Soporte Trilingüe' }
];

const disclaimers = [
  {
    cn: '本册标注的品牌商标（如 OTIS、KONE、Schindler、ThyssenKrupp、Monarch 等）仅供工程兼容性、替换匹配及技术指引参考，其商标权归各自合法所有权人所有；ATS 与上述品牌无直接商标授权或附属关系。',
    en: 'All third-party trademarks and brand names (including OTIS, KONE, Schindler, ThyssenKrupp, Monarch, etc.) are used exclusively for technical compatibility, fit reference, and engineering cross-reference. All trademark rights belong to their respective legal owners; ATS claims no affiliation or OEM endorsement.',
    es: 'Todas las marcas y nombres comerciales de terceros (incluyendo OTIS, KONE, Schindler, ThyssenKrupp, Monarch, etc.) se mencionan únicamente con fines de compatibilidad técnica y referencia de reemplazo. Todos los derechos pertenecen a sus respectivos titulares; ATS no ostenta relación de representación ni endoso de OEM.'
  },
  {
    cn: '对于未标明原厂正品的部件，一律规范为“建议替换型号”（modelo de reemplazo propuesto）；所有配件出厂前均经过机械配合或电气参数验证，确保符合对应工况标准。',
    en: 'Components not explicitly designated as original factory parts are strictly categorized as "proposed replacement models" (modelo de reemplazo propuesto); all items undergo mechanical fit or electrical validation before dispatch to satisfy target operating duty.',
    es: 'Los componentes no designados como repuestos originales se clasifican estrictamente como "modelo de reemplazo propuesto"; todos los ítems se someten a verificación dimensional o funcional previa al despacho para asegurar su rendimiento en servicio.'
  },
  {
    cn: '电梯与扶梯属于特种特种设备，所有部件的安装、调试、维护与检修必须由持有相应国家法定资质的特种设备专业工程师或维保机构实施；非资质人员违规操作造成之损失本公司不承担责任。',
    en: 'Elevators and escalators are regulated vertical transportation equipment. Installation, commissioning, maintenance, and inspection must strictly be conducted by certified elevator engineers or licensed maintenance contractors in accordance with local regulations.',
    es: 'Los ascensores y escaleras mecánicas son equipos regulados de transporte vertical. La instalación, ajuste, mantenimiento e inspección deben ser realizados exclusivamente por personal técnico certificado o empresas conservadoras habilitadas.'
  },
  {
    cn: '本册刊载价格为 2026年10月22日 制定之参考基础 FOB 单价（美元 USD，按 USD/CNY 6.71 基准汇率及防御性安全边际核算），未包含国际运费、关税及特定非标加工费；实际交易金额以双方最终签订的正式形式发票（Proforma Invoice）或阿里巴巴信保订单确认单为准。',
    en: 'Prices listed in this catalog represent baseline FOB reference prices in US Dollars (USD) issued on October 22, 2026 (calculated at baseline FX 1 USD = 6.71 CNY with defensive risk margins), excluding international freight, destination customs duties, and non-standard custom machining. Final pricing is governed exclusively by formal Proforma Invoices or confirmed Alibaba Trade Assurance contracts.',
    es: 'Los precios indicados en este catálogo corresponden a valores base de referencia FOB en dólares estadounidenses (USD) emitidos el 22 de octubre de 2026 (calculados a una tasa base de 1 USD = 6.71 CNY con margen preventivo de riesgo), sin incluir flete internacional ni aranceles. El precio final se rige por la Factura Proforma o el contrato formal en Alibaba Trade Assurance.'
  },
  {
    cn: '单票毛重低于 50 KG 的空运快件订单可走便捷通关通道；重载机械设备建议采用熏蒸木箱并选择海运拼箱（LCL）出运，随附提单、箱单、发票及产地证书。',
    en: 'Air express courier shipments with a gross weight under 50 KG qualify for simplified customs clearance. Heavy machinery is recommended to be packed in ISPM-15 wooden crates and shipped via LCL ocean freight with full B/L, packing list, invoice, and Certificate of Origin.',
    es: 'Los envíos courier aéreos con peso bruto inferior a 50 KG califican para despacho simplificado. Para maquinaria pesada se recomienda embalaje en caja de madera tratada ISPM-15 y flete marítimo consolidado (LCL) con juego completo de documentos.'
  }
];

const rateNote = {
  cn: '【价格保护、汇率核算与文件版本说明】本手册所有美元（USD）基准价制定于 2026年10月22日，按基准汇率 1 USD = 6.71 CNY（含 1.2%~1.5% 汇率防风险安全垫，锁汇底线 USD/CNY ≥ 6.60）核算。为应对国际海运、大宗原材料及汇率波动，基准价已上调 30%~50% 防御性边际以规避履约亏损风险；未签约订单如遇结汇汇率偏离基准超过 ±2.5%，ATS 保留按签订日汇率重新核价的权利，最终交易以正式形式发票（Proforma Invoice）为准。',
  en: '[Price Protection, FX Baseline & Issue Date Notice] All baseline USD prices in this catalog were officially established on October 22, 2026, calculated against a benchmark exchange rate of 1 USD = 6.71 CNY (incorporating a 1.2%–1.5% FX risk cushion, with floor defense threshold USD/CNY >= 6.60). To safeguard against ocean freight volatility, raw material surges, and currency fluctuations, current prices incorporate a 30%–50% defensive contingency margin. In the event of exchange rate shifts exceeding +/- 2.5%, ATS reserves the right to review unconfirmed quotations; formal Proforma Invoices shall prevail.',
  es: '[Aviso de protección de precios, tasa de cambio y fecha de emisión] Todos los precios base en USD de este catálogo fueron formalmente fijados el 22 de octubre de 2026, calculados sobre una tasa de cambio base de 1 USD = 6.71 CNY (con margen de seguridad cambiaria del 1.2%–1.5% y umbral de protección USD/CNY >= 6.60). Para prevenir pérdidas por fluctuaciones de flete, materias primas o divisas, los precios incluyen un margen preventivo del 30%–50%. Ante variaciones del tipo de cambio superiores al +/- 2.5%, prevalecerá la Factura Proforma formal definitiva.'
};

const meta = {
  issueDate: '2026-10-22',
  baselineFx: 6.71,
  fxCushion: '1.2%-1.5%',
  floorFx: 6.60,
  pricingPolicy: 'Defensive contingency margin (+30% to +50%) applied across all spare parts'
};

const output = `/* ============================================================
   data.js — ATS 电梯维保服务与产品册数据源（层级化纯文本版）
   结构：大类 (Major Categories) -> 服务 (Services) + 产品小类与说明 (Subcategories & Descriptions) -> 代表型号与基准价 (Representative Models)
   规范：无任何商品图片，严格保留 E1 定价规则与合规红线，中英西三语全量支持
   版本制定日期：2026-10-22 | 核算基准汇率：1 USD = 6.71 CNY (USD/CNY >= 6.60)
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};

  ELVCAT.Data = {
    meta: ${JSON.stringify(meta, null, 4)},
    categories: ${JSON.stringify(categories, null, 4)},
    products: ${JSON.stringify(products, null, 4)},
    services: ${JSON.stringify(services, null, 4)},
    badges: ${JSON.stringify(badges, null, 4)},
    disclaimers: ${JSON.stringify(disclaimers, null, 4)},
    rateNote: ${JSON.stringify(rateNote, null, 4)},
    icons: ${JSON.stringify(icons, null, 4)},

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
`;

fs.writeFileSync(targetPath, output, 'utf8');
console.log('data.js build complete. Total categories:', categories.length, 'Products:', products.length);

'use strict';
/*
 * SEED 种子数据（内置默认值，首次运行复制进 localStorage，可自由修改）

 * 来源标注：
 *  - 开发信模板：按 rules/project_rules.md 商务英文标准（单句≤25词、去AI腔、DD Mon YYYY）
 *  - 市场情报热卖品类：06_Prompt/供不应求产品筛选_区域热卖流量_20260915.md、爆单品类推荐_20260915.md
 *  - 客户线索：03_distilled/02_客户档案.md §六（细节标[待核]，联系方式留空由用户补充）
 *  - 集装箱内尺寸：行业通用参考值，以船司/货代实测为准
 * ============================================================ */
const SEED = {
/* 全球商贸时钟城市（wd: 0=周日；默认周一至五 09:00-18:00，可编辑） */
cities:[
 {id:'c01',name:'米兰',flag:'🇮🇹',tz:'Europe/Rome',ws:'09:00',we:'18:00',wd:[1,2,3,4,5],star:1},
 {id:'c02',name:'布鲁塞尔',flag:'🇧🇪',tz:'Europe/Brussels',ws:'09:00',we:'18:00',wd:[1,2,3,4,5],star:1},
 {id:'c03',name:'阿尔及尔',flag:'🇩🇿',tz:'Africa/Algiers',ws:'09:00',we:'17:00',wd:[0,1,2,3,4],star:1},
 {id:'c04',name:'迪拜',flag:'🇦🇪',tz:'Asia/Dubai',ws:'09:00',we:'18:00',wd:[1,2,3,4,5],star:1},
 {id:'c05',name:'利雅得',flag:'🇸🇦',tz:'Asia/Riyadh',ws:'09:00',we:'18:00',wd:[0,1,2,3,4],star:1},
 {id:'c06',name:'伊斯坦布尔',flag:'🇹🇷',tz:'Europe/Istanbul',ws:'09:00',we:'18:00',wd:[1,2,3,4,5],star:1},
 {id:'c07',name:'伦敦',flag:'🇬🇧',tz:'Europe/London',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c08',name:'纽约',flag:'🇺🇸',tz:'America/New_York',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c09',name:'洛杉矶',flag:'🇺🇸',tz:'America/Los_Angeles',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c10',name:'圣保罗',flag:'🇧🇷',tz:'America/Sao_Paulo',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c11',name:'墨西哥城',flag:'🇲🇽',tz:'America/Mexico_City',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c12',name:'华沙',flag:'🇵🇱',tz:'Europe/Warsaw',ws:'09:00',we:'17:00',wd:[1,2,3,4,5]},
 {id:'c13',name:'马德里',flag:'🇪🇸',tz:'Europe/Madrid',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c14',name:'阿姆斯特丹',flag:'🇳🇱',tz:'Europe/Amsterdam',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c15',name:'开罗',flag:'🇪🇬',tz:'Africa/Cairo',ws:'09:00',we:'17:00',wd:[0,1,2,3,4]},
 {id:'c16',name:'拉各斯',flag:'🇳🇬',tz:'Africa/Lagos',ws:'09:00',we:'17:00',wd:[1,2,3,4,5]},
 {id:'c17',name:'约翰内斯堡',flag:'🇿🇦',tz:'Africa/Johannesburg',ws:'09:00',we:'17:00',wd:[1,2,3,4,5]},
 {id:'c18',name:'孟买',flag:'🇮🇳',tz:'Asia/Kolkata',ws:'10:00',we:'19:00',wd:[1,2,3,4,5]},
 {id:'c19',name:'曼谷',flag:'🇹🇭',tz:'Asia/Bangkok',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c20',name:'新加坡',flag:'🇸🇬',tz:'Asia/Singapore',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c21',name:'吉隆坡',flag:'🇲🇾',tz:'Asia/Kuala_Lumpur',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]},
 {id:'c22',name:'雅加达',flag:'🇮🇩',tz:'Asia/Jakarta',ws:'09:00',we:'17:00',wd:[1,2,3,4,5]},
 {id:'c23',name:'悉尼',flag:'🇦🇺',tz:'Australia/Sydney',ws:'09:00',we:'17:30',wd:[1,2,3,4,5]},
 {id:'c24',name:'莫斯科',flag:'🇷🇺',tz:'Europe/Moscow',ws:'09:00',we:'18:00',wd:[1,2,3,4,5]}
],
/* 汇率 */
fxShow:['USD','EUR','GBP','JPY','AED','SAR','TRY','EGP','DZD','AUD','CAD','CHF','SGD','MYR'],
fxAll:['USD','EUR','GBP','JPY','AED','SAR','TRY','EGP','DZD','AUD','CAD','CHF','SGD','MYR','INR','THB','VND','PHP','IDR','KRW','RUB','BRL','MXN','PLN','SEK','NZD','ZAR','NGN'],
fxName:{USD:'美元',EUR:'欧元',GBP:'英镑',JPY:'日元',AED:'迪拉姆',SAR:'里亚尔',TRY:'里拉',EGP:'埃镑',DZD:'第纳尔',AUD:'澳元',CAD:'加元',CHF:'瑞郎',SGD:'新元',MYR:'马币',INR:'卢比',THB:'泰铢',VND:'越南盾',PHP:'比索',IDR:'印尼盾',KRW:'韩元',RUB:'卢布',BRL:'雷亚尔',MXN:'墨西哥比索',PLN:'兹罗提',SEK:'瑞典克朗',NZD:'新西兰元',ZAR:'兰特',NGN:'奈拉'},
/* 离线参考值：1 外币 = X 人民币（仅当官方代理与备用源都抓不到时兜底，界面显著标"非实时"）
 * 核对：2026-11-13 9:15 中国货币网（CFETS）人民币汇率中间价，实测 25 个货币对；
 *       fxAll 28 币种中 20 个有官方中间价，已按官方值刷新；
 *       余 8 个（fxFallbackUnofficial）中国货币网未公布，沿用 2026-09-22 的 open.er-api 离线参考值，
 *       界面在官方模式下会标「参考」，不得当成官方中间价用于对外报价。
 * 三套口径别混用：① 工作台=官方中间价参考 ② shop_status 快照=台账基准 ③ 成本折算=公司固定汇率 6.6
 * ⚠ 这是"某一天"的静态快照，不是实时价；人民币中间价 ≠ 银行现汇买卖价。 */
fxFallbackDate:'2026-11-13',
fxFallbackSource:'中国货币网 chinamoney.com.cn (CFETS) 人民币汇率中间价 2026-11-13 9:15',
fxFallbackUnofficial:['EGP','DZD','INR','VND','PHP','IDR','BRL','NGN'],
fxFallback:{USD:6.7152,EUR:7.4023,GBP:8.8641,JPY:0.041952,AED:1.822722,SAR:1.783803,TRY:0.133147,EGP:0.129221,DZD:0.050151,AUD:4.5575,CAD:4.6947,CHF:8.0195,SGD:5.2064,MYR:1.643277,INR:0.069990,THB:0.197402,VND:0.00025839,PHP:0.106810,IDR:0.00037612,KRW:0.005002,RUB:0.080587,BRL:1.3077,MXN:0.360088,PLN:1.68234,SEK:0.667646,NZD:3.7123,ZAR:0.399984,NGN:0.0050426},
/* 集装箱参考内尺寸（cm）与常用限重（kg）[参考值，以船司/货代实测为准] */
containers:[
 {id:'20GP',name:'20GP 小柜',L:589.8,W:235.2,H:239.3,vol:33.2,maxLoad:28000,note:'实际配载常用 21~25 吨'},
 {id:'40GP',name:'40GP 平柜',L:1203.2,W:235.2,H:239.3,vol:67.7,maxLoad:26500,note:'实际配载常用 22~26 吨'},
 {id:'40HQ',name:'40HQ 高柜',L:1203.2,W:235.2,H:269.8,vol:76.3,maxLoad:26500,note:'大件设备/轻抛货常用'},
 {id:'45HQ',name:'45HQ 超高柜',L:1355.6,W:235.2,H:269.8,vol:86.0,maxLoad:26000,note:'欧美内陆点常见'}
],
/* 开发信 / 话术模板（占位符 {X} 会在"变量填充"中替换） */
tplCats:['首次破冰','RFQ 回复','报价后追踪','展会后跟进','激活老客户','订单与物流','节日问候','售后与复购'],
templates:[
{id:'t01',cat:'首次破冰',name:'首次开发信 · 仓储搬运设备',subject:'Warehouse equipment supply for {Country} -- electric stackers and spare parts',
body:`Dear {CustomerName},

This is {MyName} from {MyCompany} in China. We supply warehouse and light construction equipment to overseas distributors.

Our main lines: electric stackers, pallet trucks, scissor lift tables, racking and 900+ forklift spare part SKUs.

Which models sell well in {Country}? Send me your target specs and I will quote FOB prices within 24 hours.

Best regards,
{MyName}
{MyCompany}
{MyEmail} | {MyPhone}`},
{id:'t02',cat:'首次破冰',name:'RFQ 首次回复并报价',subject:'Re: RFQ {Product} -- offer from {MyCompany}',
body:`Dear {CustomerName},

Thank you for your RFQ on {Product}. Please see our offer:
- Model: {Product}
- Quantity: {Qty}
- Unit price: {Price} FOB Shanghai
- Valid until: {ValidUntil}

Lead time is 25 days after deposit. If your specs differ, send the details and I will adjust the offer today.

Best regards,
{MyName} | {MyCompany}`},
{id:'t03',cat:'报价后追踪',name:'报价后 3 天跟进',subject:'Follow-up: our offer for {Product}',
body:`Dear {CustomerName},

I am following up on our offer for {Product} sent on {Date}.

Do you need any clarification on specs, price or lead time? If the price is above your target, tell me your target and I will check with the factory.

Looking forward to your feedback.

Best regards,
{MyName}`},
{id:'t04',cat:'报价后追踪',name:'报价有效期最后提醒',subject:'Price valid until {ValidUntil} -- {Product}',
body:`Dear {CustomerName},

A quick reminder: our quotation for {Product} is valid until {ValidUntil}.

Material costs may change after that date. If you plan to order, please confirm this week so I can lock the current price for you.

Best regards,
{MyName}`},
{id:'t05',cat:'展会后跟进',name:'展会认识后跟进',subject:'Great meeting you at {Event} -- {Product}',
body:`Dear {CustomerName},

Thank you for visiting our booth at {Event}. It was a pleasure to discuss {Product} with you.

As promised, the catalogue and price list are attached. Tell me the models you prefer and I will prepare a formal quotation with FOB and CIF prices.

Best regards,
{MyName}`},
{id:'t06',cat:'激活老客户',name:'长期未回复激活（不纠缠）',subject:'Any update on {Product}?',
body:`Dear {CustomerName},

I wrote to you earlier about {Product} but have not heard back.

If the project is on hold, just let me know and I will keep the file open. If your priorities changed, I am still glad to help when the timing is right.

May I ask about your current plan?

Best regards,
{MyName}`},
{id:'t07',cat:'订单与物流',name:'交期与发货通知',subject:'Shipment update -- PI {PINo}',
body:`Dear {CustomerName},

Goods under PI {PINo} are ready. ETD is {Date1} and ETA at {Port} is around {Date2}.

I will send the packing list, loading photos and B/L copy right after loading. Please arrange the balance payment so we can release the documents on time.

Best regards,
{MyName}`},
{id:'t08',cat:'订单与物流',name:'礼貌催付尾款',subject:'Payment reminder -- PI {PINo}',
body:`Dear {CustomerName},

A kind reminder that the balance of PI {PINo} ({Price}) is due, and we have not received it yet.

Documents will be released right after payment arrives. If the payment is already arranged, please share the bank slip and ignore this message.

Best regards,
{MyName}`},
{id:'t09',cat:'节日问候',name:'圣诞与新年祝福',subject:'Season greetings from {MyCompany}',
body:`Dear {CustomerName},

Thank you for your trust and support this year. Wish you a merry Christmas and a prosperous new year.

Our office will be closed from {Date1} to {Date2}. For urgent matters, reach me by email or WhatsApp anytime.

Best regards,
{MyName}`},
{id:'t10',cat:'节日问候',name:'开斋节祝福 Eid Mubarak',subject:'Eid Mubarak from {MyCompany}',
body:`Dear {CustomerName},

Eid Mubarak to you and your family. Thank you for your trust and support over the past months.

May this festive season bring health, happiness and good business to you.

Best regards,
{MyName}`},
{id:'t11',cat:'售后与复购',name:'发货后回访与复购引导',subject:'How is the {Product} working?',
body:`Dear {CustomerName},

The {Product} shipped on {Date1} -- how is it running so far? Feedback on quality or packing is always welcome.

If you need spare parts, we keep 900+ SKUs in stock for fast dispatch. Tell me your next purchase plan and I will prepare prices in advance.

Best regards,
{MyName}`}
],
/* 多语言商务短语速查（离线可用；阿语为常用简写，正式对外请再核） */
phraseCats:['问候与介绍','产品与报价','价格与交期','付款与物流','礼貌与祝福'],
phrases:[
{cat:'问候与介绍',zh:'你好，很高兴认识你',en:'Hello, nice to meet you.',it:'Salve, piacere di conoscerla.',fr:'Bonjour, enchanté de vous rencontrer.',ar:'مرحبا، سعيد بلقائك',es:'Hola, mucho gusto.',de:'Hallo, freut mich, Sie kennenzulernen.',ru:'Здравствуйте, приятно познакомиться.'},
{cat:'问候与介绍',zh:'我是 ATS 公司的 Cooper',en:'I am Cooper from ATS International Trading.',it:'Sono Cooper, della ATS International Trading.',fr:'Je suis Cooper, de ATS International Trading.',ar:'أنا كوبر من شركة ATS للتجارة الدولية',es:'Soy Cooper, de ATS International Trading.',de:'Ich bin Cooper von ATS International Trading.',ru:'Меня зовут Купер, компания ATS International Trading.'},
{cat:'问候与介绍',zh:'我们专业供应仓储搬运设备与叉车配件',en:'We supply warehouse handling equipment and forklift spare parts.',it:'Forniamo attrezzature per magazzino e ricambi per carrelli elevatori.',fr:'Nous fournissons des équipements de manutention et des pièces de chariots élévateurs.',ar:'نحن نورد معدات مناولة المستودعات وقطع غيار الرافعات الشوكية',es:'Suministramos equipos de manejo de almacén y repuestos para montacargas.',de:'Wir liefern Lagertechnik und Gabelstapler-Ersatzteile.',ru:'Мы поставляем складское оборудование и запчасти для погрузчиков.'},
{cat:'问候与介绍',zh:'请问您对哪种产品感兴趣？',en:'Which product are you interested in?',it:'Quale prodotto la interessa?',fr:'Quel produit vous intéresse ?',ar:'أي منتج يهمك؟',es:'¿Qué producto le interesa?',de:'Für welches Produkt interessieren Sie sich?',ru:'Какой продукт вас интересует?'},
{cat:'问候与介绍',zh:'请随时联系我',en:'Feel free to contact me anytime.',it:'Non esiti a contattarmi in qualsiasi momento.',fr:"N'hésitez pas à me contacter à tout moment.",ar:'لا تتردد في التواصل معي في أي وقت',es:'No dude en contactarme en cualquier momento.',de:'Kontaktieren Sie mich jederzeit gern.',ru:'Обращайтесь ко мне в любое время.'},
{cat:'产品与报价',zh:'这是我们的报价：FOB 上海',en:'Here is our offer: FOB Shanghai.',it:'Ecco la nostra offerta: FOB Shanghai.',fr:'Voici notre offre : FOB Shanghai.',ar:'هذا هو عرضنا: FOB شنغهاي',es:'Esta es nuestra oferta: FOB Shanghái.',de:'Hier ist unser Angebot: FOB Shanghai.',ru:'Вот наше предложение: FOB Шанхай.'},
{cat:'产品与报价',zh:'最小起订量是 1 台',en:'The minimum order quantity is 1 unit.',it:"La quantità minima d'ordine è 1 unità.",fr:"La quantité minimum de commande est d'une unité.",ar:'الحد الأدنى للطلب هو وحدة واحدة',es:'La cantidad mínima de pedido es 1 unidad.',de:'Die Mindestbestellmenge ist 1 Stück.',ru:'Минимальный заказ — 1 единица.'},
{cat:'产品与报价',zh:'报价单和产品册见附件',en:'Please find the quotation and catalogue attached.',it:'In allegato trovate il preventivo e il catalogo.',fr:'Veuillez trouver ci-joint le devis et le catalogue.',ar:'تجدون في المرفقات عرض السعر والكتالوج',es:'Adjunto encontrará la cotización y el catálogo.',de:'Im Anhang finden Sie Angebot und Katalog.',ru:'Во вложении — коммерческое предложение и каталог.'},
{cat:'价格与交期',zh:'交期：收到定金后 25 天',en:'Lead time is 25 days after receiving the deposit.',it:"Consegna in 25 giorni dal ricevimento dell'acconto.",fr:"Délai de livraison : 25 jours après réception de l'acompte.",ar:'مدة التسليم 25 يوماً بعد استلام العربون',es:'El plazo de entrega es de 25 días tras recibir el anticipo.',de:'Lieferzeit: 25 Tage nach Eingang der Anzahlung.',ru:'Срок поставки — 25 дней после получения предоплаты.'},
{cat:'价格与交期',zh:'请确认是否接受这个价格',en:'Please confirm whether you accept this price.',it:'La prego di confermare se accetta questo prezzo.',fr:'Veuillez confirmer si vous acceptez ce prix.',ar:'يرجى تأكيد ما إذا كنت تقبل هذا السعر',es:'Por favor, confirme si acepta este precio.',de:'Bitte bestätigen Sie, ob Sie diesen Preis akzeptieren.',ru:'Пожалуйста, подтвердите, принимаете ли вы эту цену.'},
{cat:'价格与交期',zh:'如果量大，我们可以给 2% 折扣',en:'For larger orders we can give a 2 percent discount.',it:'Per ordini più grandi possiamo dare uno sconto del 2 percento.',fr:'Pour de plus grandes commandes, nous pouvons accorder une remise de 2 pour cent.',ar:'للطلبات الأكبر يمكننا منح خصم 2 في المئة',es:'Para pedidos mayores podemos dar un descuento del 2 por ciento.',de:'Bei größeren Bestellungen gewähren wir 2 Prozent Rabatt.',ru:'При большем заказе мы можем дать скидку 2 процента.'},
{cat:'付款与物流',zh:'付款方式：T/T，30% 定金，70% 见提单副本',en:'Payment terms: T/T, 30% deposit, 70% against B/L copy.',it:'Pagamento: T/T, 30% acconto e 70% contro copia della polizza.',fr:'Paiement : T/T, 30% d\'acompte, 70% contre copie du connaissement.',ar:'شروط الدفع: تحويل بنكي، 30% عربون و70% مقابل نسخة بوليصة الشحن',es:'Pago: T/T, 30% de anticipo y 70% contra copia del conocimiento de embarque.',de:'Zahlung: T/T, 30% Anzahlung, 70% gegen B/L-Kopie.',ru:'Оплата: T/T, 30% предоплата, 70% против копии коносамента.'},
{cat:'付款与物流',zh:'我们可以提供免费样品，运费到付',en:'We can offer a free sample; freight collect.',it:'Possiamo offrire un campione gratuito, trasporto a carico del destinatario.',fr:'Nous pouvons offrir un échantillon gratuit, fret à la charge du destinataire.',ar:'يمكننا تقديم عينة مجانية، والشحن على حساب المستلم',es:'Podemos ofrecer una muestra gratis; flete por cobrar.',de:'Wir bieten ein kostenloses Muster an; Fracht zahlt der Empfänger.',ru:'Мы можем предоставить бесплатный образец; фрахт за счёт получателя.'},
{cat:'付款与物流',zh:'货已发出，提单副本见附件',en:'The goods have been shipped; please find the B/L copy attached.',it:'La merce è stata spedita; in allegato la copia della polizza.',fr:'La marchandise a été expédiée ; veuillez trouver la copie du connaissement en pièce jointe.',ar:'تم شحن البضاعة، وتجدون نسخة بوليصة الشحن في المرفقات',es:'La mercancía ya fue enviada; adjunto la copia del conocimiento de embarque.',de:'Die Ware wurde verschickt; die B/L-Kopie liegt bei.',ru:'Товар отгружен; копия коносамента во вложении.'},
{cat:'礼貌与祝福',zh:'抱歉回复晚了',en:'Sorry for the late reply.',it:'Scusi per la risposta tardiva.',fr:'Désolé pour la réponse tardive.',ar:'آسف على الرد المتأخر',es:'Disculpe la respuesta tardía.',de:'Entschuldigung für die späte Antwort.',ru:'Извините за поздний ответ.'},
{cat:'礼貌与祝福',zh:'祝生意兴隆',en:'Wish you a prosperous business.',it:'Le auguro ottimi affari.',fr:"Je vous souhaite d'excellentes affaires.",ar:'أتمنى لكم تجارة مزدهرة',es:'Le deseo prósperos negocios.',de:'Ich wünsche Ihnen gute Geschäfte.',ru:'Желаю вам процветания в бизнесе.'},
{cat:'礼貌与祝福',zh:'圣诞快乐，新年快乐',en:'Merry Christmas and a happy new year.',it:'Buon Natale e felice anno nuovo.',fr:'Joyeux Noël et bonne année.',ar:'كريسماس سعيد وسنة جديدة سعيدة',es:'Feliz Navidad y próspero año nuevo.',de:'Frohe Weihnachten und ein glückliches neues Jahr.',ru:'С Рождеством и Новым годом!'},
{cat:'礼貌与祝福',zh:'开斋节快乐',en:'Eid Mubarak.',it:'Eid Mubarak.',fr:'Eid Moubarak.',ar:'عيد مبارك',es:'Eid Mubarak.',de:'Eid Mubarak.',ru:'Ид мубарак!'}
],
/* 目标市场与品类情报（hot 每行一条；带 [待核]/[通用参考] 的勿直接对外承诺） */
markets:[
{id:'m01',region:'欧洲',country:'意大利',flag:'🇮🇹',hot:['中小型剪叉升降平台 · 小车间/汽修厂刚需 —— [通用参考]','手动与半电动堆高车 · 轻工业仓储 —— [通用参考]'],packing:'木箱加固；整托清点；重视包装外观',compliance:'CE 为强制门槛：机械指令 2006/42/EC，2027-01-20 起由 Regulation (EU) 2023/1230 取代 —— 已核 04_审核记录/05_经营与发品/联网核查记录_20260917.md',culture:'重关系、爱打电话；8 月全月假期联络减少；英语可用，意语更亲切',note:'线索 Stefano（巴里港 CIF 方案，运费倒挂教训）—— 02_客户档案 §六'},
{id:'m02',region:'欧洲',country:'比利时',flag:'🇧🇪',hot:['仓储搬运设备 · 经安特卫普港分拨至欧洲内陆 —— [通用参考]'],packing:'欧标托盘常见；单据需英文/荷语可选',compliance:'CE 强制（同欧盟）',culture:'荷语/法语/英语并用；邮件正式，回复偏慢需跟进',note:'客户档案现有 TRILIGHT 在马来西亚，比利时暂无在跟客户'},
{id:'m03',region:'欧洲',country:'德国',flag:'🇩🇪',hot:['高品质堆高车/升降台 · 参数敏感型采购 —— [通用参考]'],packing:'包装与标识要求严格，缺件投诉率高',compliance:'CE + 常被要求 TÜV 报告 [待核]',culture:'直接、守时、重合同细节；报价要留余量别报虚价',note:''},
{id:'m04',region:'欧洲',country:'法国',flag:'🇫🇷',hot:['300kg 钢制/防滑四轮平台手推车 · 区域热卖 —— 来源 06_Prompt/供不应求产品筛选_20260915（图 5）'],packing:'商超/海外仓批量采购常整柜',compliance:'CE 强制（同欧盟）',culture:'法语邮件回复率更高；8 月假期；谈判重礼仪',note:''},
{id:'m05',region:'欧洲',country:'波兰',flag:'🇵🇱',hot:['仓储与电商仓配设备增长，价格敏感 —— [通用参考]'],packing:'中欧班列/卡航可做急单 —— 21_供应链与货代SOP §三',compliance:'CE 强制（同欧盟）',culture:'务实直接，重价格与交期',note:''},
{id:'m06',region:'欧洲',country:'克罗地亚',flag:'🇭🇷',hot:['升降类设备 —— 线索 ToroToro（已纠偏 108kg 实测，推 $210 样机）02_客户档案 §六'],packing:'小批量样机先行',compliance:'CE 强制（同欧盟）',culture:'回复慢，需多次温和跟进',note:''},
{id:'m07',region:'中东',country:'阿联酋',flag:'🇦🇪',hot:['仓储搬运设备 · 迪拜转口整个中东与东非 —— [通用参考]'],packing:'转口货物唛头与单据要干净规范',compliance:'ECAS/ESMA 认证常被提及 [待核]',culture:'英语/阿语；周末安排存在分歧（政府周一至五，私营有周五六）[待核]，约见前先确认',note:''},
{id:'m08',region:'中东',country:'沙特',flag:'🇸🇦',hot:['大项目采购潜力，重型仓储设备 —— [通用参考]'],packing:'整柜发运为主',compliance:'SASO / SABER 认证平台 [待核]',culture:'周五六周末；谈判节奏慢、重关系与耐心',note:''},
{id:'m09',region:'中东',country:'土耳其',flag:'🇹🇷',hot:['本地制造能力强、竞争激烈；对欧转口活跃 —— [通用参考]'],packing:'陆运/海陆联运常见',compliance:'CE 常见（对欧出口）',culture:'里拉波动大：报价必须写有效期；忌纯机翻长文 —— Hussein 教训 02_客户档案 §六',note:''},
{id:'m10',region:'北非',country:'阿尔及利亚',flag:'🇩🇿',hot:['工业与仓储设备 · 公司重点市场 —— 来源 03_distilled/01_主体_公司与团队.md'],packing:'清关文件要求严格 [通用参考]',compliance:'进口管制与信用证结算常见 [待核]',culture:'法语为主，阿语亦可；政府项目占比高、节奏慢',note:'公司主体文件明确目标市场含阿尔及利亚 —— 03_distilled/01_主体_公司与团队.md'},
{id:'m11',region:'北非',country:'埃及',flag:'🇪🇬',hot:['价格敏感型采购；转口非洲腹地 —— [通用参考]'],packing:'单据合规要求高',compliance:'CO 等原产地文件 [通用参考]',culture:'英语/阿语；周五六周末',note:''},
{id:'m12',region:'东南亚',country:'泰国',flag:'🇹🇭',hot:['剪叉式升降台 · 线索 Wasuphon（350kg/1.3m/台面 915×500，报价 $205 推打样）—— 来源 02_客户档案 §六'],packing:'中泰专线：陆运/海运双清包税，3~5 天，广州/义乌直发曼谷 —— 21_供应链与货代SOP §三',compliance:'TISI 认证部分品类 [待核]',culture:'Line/微信沟通；重人情，先做样品',note:''},
{id:'m13',region:'东南亚',country:'菲律宾',flag:'🇵🇭',hot:['镀锌带轮铁丝周转箱/折叠物流周转车 · 区域热卖：一次 100~300 台直接塞满 40HQ —— 来源 06_Prompt/爆单品类推荐_20260915','电商仓储基建爆发，本地缺金属加工供应链 —— 同上来源'],packing:'整柜发运、强调可折叠省运费的卖点',compliance:'[待核]',culture:'英语通行；价格敏感但要强调耐用性',note:'可借"手推车/周转车"流量带动店铺权重'},
{id:'m14',region:'东南亚',country:'马来西亚',flag:'🇲🇾',hot:['现有客户 TRILIGHT（已购 14 台 F20 PDA，潜在二开：防静电推车）—— 来源 02_客户档案 §六'],packing:'北赖自由工业区清关，地址含空格 Kawasan Perusahaan Bebas Perai（易错）',compliance:'SIRIM 部分品类 [待核]',culture:'中文/英语/马来语通行；华人客户沟通直接',note:'发票 Terms 建议注明 CIF Penang'},
{id:'m15',region:'南亚',country:'印度',flag:'🇮🇳',hot:['价格极度敏感；小型堆高车与手推车 — [通用参考]'],packing:'拼箱常见',compliance:'BIS 认证 [待核]',culture:'英语通行；砍价狠，报价预留空间',note:''},
{id:'m16',region:'拉美',country:'智利',flag:'🇨🇱',hot:['300kg 钢制平台车 · 区域热卖 —— 来源 06_Prompt/供不应求产品筛选_20260915（图 3）','液压柴油移动式牵引升降工作台 · 区域热卖 —— 同上（图 2）'],packing:'南美专线货代关键；海运周期长',compliance:'[待核]',culture:'西语；线索 Eugenio（400kg 升降车被前任报 $700 运费吓跑）02_客户档案 §六',note:''},
{id:'m17',region:'拉美',country:'墨西哥',flag:'🇲🇽',hot:['伸缩臂式/移动式液压升降平台 · 区域热卖 —— 来源 06_Prompt/供不应求产品筛选_20260915（图 4）'],packing:'北美内陆运输可拼柜',compliance:'NOM 认证 [待核]',culture:'西语；清关复杂 [通用参考]',note:''},
{id:'m18',region:'北美',country:'美国',flag:'🇺🇸',hot:['手动 0.5 吨 1600mm 堆高机 · 区域热卖引流款（农场/车库/小商铺刚需）—— 来源 06_Prompt/供不应求产品筛选_20260915（图 1）','伸缩臂式移动高空作业平台 · 区域热卖 —— 同上（图 4）'],packing:'小件快递/整托皆可；注意箱唛英制单位',compliance:'UL/ANSI 常被要求 [待核]',culture:'单位红线：美制磅(lbs)与公制吨必须先锁死再签约 —— Murat 案例 02_客户档案 §六',note:'可做"引流款带高端款"的店铺打法'},
{id:'m19',region:'北美',country:'加拿大',flag:'🇨🇦',hot:['四轮平台式金属手推车 · 区域热卖 —— 来源 06_Prompt/供不应求产品筛选_20260915（图 5）'],packing:'北美内陆派送，注意偏远附加费',compliance:'CSA/UL [待核]',culture:'英语/法语；沟通礼貌务实',note:''},
{id:'m20',region:'大洋洲',country:'澳大利亚',flag:'🇦🇺',hot:['300kg 工业四轮防滑平台手推车 · 区域热卖 —— 来源 06_Prompt/供不应求产品筛选_20260915（图 2）'],packing:'海运整柜/拼箱；注意木质包装 IPPC',compliance:'RCM/AS 认证 [待核]；电压 230V/50Hz',culture:'英语；重视售后与备件供应',note:''}
],
/* 国际资讯与常用导航 */
links:[
{cat:'物流与航运',name:'Splash 247',url:'https://splash247.com/',desc:'全球航运新闻'},
{cat:'物流与航运',name:'Container News',url:'https://container-news.com/',desc:'集装箱与港口动态'},
{cat:'物流与航运',name:'The Loadstar',url:'https://theloadstar.com/',desc:'物流供应链深度'},
{cat:'物流与航运',name:'FreightWaves',url:'https://www.freightwaves.com/',desc:'货运与运价'},
{cat:'物流与航运',name:'锦程物流网',url:'https://www.jctrans.com/',desc:'找货代/查航线（一手庄家多）'},
{cat:'物流与航运',name:'福步外贸论坛',url:'https://bbs.fobbusiness.cn/',desc:'货代比价与外贸社区'},
{cat:'政策与合规',name:'中国海关总署',url:'http://www.customs.gov.cn/',desc:'公告与统计'},
{cat:'政策与合规',name:'商务部贸易救济',url:'https://trs.mofcom.gov.cn/',desc:'反倾销/贸易摩擦预警'},
{cat:'政策与合规',name:'自贸区服务网（FTA 税率）',url:'https://fta.mofcom.gov.cn/',desc:'协定关税查询'},
{cat:'政策与合规',name:'中国国际贸易单一窗口',url:'https://www.singlewindow.cn/',desc:'报关/HS 与申报'},
{cat:'政策与合规',name:'EUR-Lex 欧盟法规',url:'https://eur-lex.europa.eu/',desc:'CE/机械法规原文'},
{cat:'汇率与金融',name:'中国货币网 · 人民币汇率中间价',url:'https://www.chinamoney.com.cn/chinese/bkccpr/',desc:'CFETS 官方中间价（工作台汇率主源，每日 9:15 发布）'},
{cat:'汇率与金融',name:'中国银行外汇牌价',url:'https://www.boc.cn/sourcedb/whpj/',desc:'现汇买入/卖出价（对外报价财务口径）'},
{cat:'汇率与金融',name:'XE 汇率',url:'https://www.xe.com/',desc:'参考汇率与走势'},
{cat:'客户与市调',name:'阿里国际站',url:'https://www.alibaba.com/',desc:'前台比价与竞品'},
{cat:'客户与市调',name:'阿里卖家工作台',url:'https://seller.alibaba.com/',desc:'询盘/RFQ 处理'},
{cat:'客户与市调',name:'Google Trends',url:'https://trends.google.com/',desc:'区域搜索热度'},
{cat:'客户与市调',name:'天眼查',url:'https://www.tianyancha.com/',desc:'查工厂/客户资质 —— 21_供应链SOP'},
{cat:'客户与市调',name:'爱企查',url:'https://aiqicha.baidu.com/',desc:'查工厂联系方式 —— 21_供应链SOP'}
],
/* 出货前检查清单（可自由增删；勾选状态保存在本地） */
checkitems:[
'商业发票 CI：数量×单价=总价复算一致；大小写金额一致',
'装箱单 PL：箱数/毛净重/尺寸与实物一致',
'合同或 PI：客户已签回；付款条款与实际一致',
'唛头：与实物箱唛一致（件数/毛净重/原产地）',
'HS Code：与申报要素一致，跨文件不冲突',
'报关资料：报关单/申报要素齐全',
'原产地证：按客户要求（CO / FORM E / RCEP）',
'木包装：实木箱/托盘有 IPPC 熏蒸标识',
'带电/带油：危包证或运输鉴定报告（铅酸 UN2800、液压油）',
'保险：CIF/CIP 已投保，金额为发票值 110%',
'提单信息：收货人/通知人/目的港与客户确认一致',
'交单方式：电放/正本按 PI 约定；尾款到账再放单'
],
/* 每日例行（一键生成今日待办） */
routines:['查看今日汇率与隔夜资讯','清理昨日未回复询盘','给 3 位客户写跟进记录并更新下次跟进日期','检查今日装柜/发货节点'],
/* 其他字典 */
channels:['阿里国际站询盘','阿里 RFQ','旺旺/TradeManager','WhatsApp','邮件','展会','独立站/官网','老客户转介','直播间','其他'],
statuses:['新询盘','已回复','已报价','打样中','待付款','已成交','已丢单','暂停'],
grades:['A','B','C','D'],
gradeTip:{A:'明确采购意向（有数量/预算/交期）',B:'有需求，正在比价',C:'潜在需求，待培育',D:'暂无明确需求'},
categories:['电动叉车','电动堆高车','手动堆高车/地牛','托盘搬运车','升降平台/剪叉台','仓储货架','周转笼车/小推车','叉车配件','吊具/属具','轮子/脚轮','起重葫芦','其他'],
logTypes:['联系','报价','打样','寄样','待付款','收款','售后','其他'],
countryTz:{'意大利':'Europe/Rome','比利时':'Europe/Brussels','德国':'Europe/Berlin','法国':'Europe/Paris','西班牙':'Europe/Madrid','荷兰':'Europe/Amsterdam','波兰':'Europe/Warsaw','英国':'Europe/London','土耳其':'Europe/Istanbul','克罗地亚':'Europe/Zagreb','斯洛文尼亚':'Europe/Ljubljana','阿联酋':'Asia/Dubai','沙特':'Asia/Riyadh','卡塔尔':'Asia/Qatar','埃及':'Africa/Cairo','阿尔及利亚':'Africa/Algiers','摩洛哥':'Africa/Casablanca','尼日利亚':'Africa/Lagos','南非':'Africa/Johannesburg','泰国':'Asia/Bangkok','马来西亚':'Asia/Kuala_Lumpur','菲律宾':'Asia/Manila','越南':'Asia/Ho_Chi_Minh','印度尼西亚':'Asia/Jakarta','新加坡':'Asia/Singapore','印度':'Asia/Kolkata','巴基斯坦':'Asia/Karachi','智利':'America/Santiago','墨西哥':'America/Mexico_City','巴西':'America/Sao_Paulo','美国':'America/New_York','加拿大':'America/Toronto','澳大利亚':'Australia/Sydney','韩国':'Asia/Seoul','日本':'Asia/Tokyo','俄罗斯':'Europe/Moscow'},
/* 客户线索种子（来自 02_客户档案 §六，细节标[待核]，联系方式留空由用户补充） */
seedCustomers:[
{company:'Murat（阿拉伯语买家）',contact:'Murat',country:'美国',grade:'B',source:'阿里国际站询盘',note:'手动液压堆高车；已出阿语三方案，首档 $685 FOB。红线：美制磅 vs 公制吨必须先锁死再签 [待核]'},
{company:'TRILIGHT OPTICS (MALAYSIA) SDN. BHD.',contact:'Jocelyn Chua',country:'马来西亚',grade:'A',source:'老客户转介',note:'已购 14 台 F20 PDA（$6,600）；潜在二开：防静电推车；中文沟通 [待核]'},
{company:'Wasuphon',contact:'Wasuphon',country:'泰国',grade:'B',source:'阿里国际站询盘',note:'剪叉升降台 350kg/1.3m/台面 915×500；报价 $205，推进 1 台打样'},
{company:'Stefano（买家待核身份）',contact:'Stefano',country:'意大利',grade:'B',source:'阿里国际站询盘',note:'小型升降台约 57kg；DDP 运费倒挂 → 改报 CIF 巴里港；同名歧义待核'},
{company:'ToroToro',contact:'ToroToro',country:'克罗地亚',grade:'C',source:'阿里国际站询盘',note:'升降类设备；已纠偏 108kg 实测参数，推 $210 样机'},
{company:'Hussein Yakub',contact:'Hussein',country:'土耳其',grade:'C',source:'阿里国际站询盘',note:'100 寸智能大屏（前任遗留）；冷场待破冰；忌纯土语机翻长文'},
{company:'FellSaeed',contact:'FellSaeed',country:'马来西亚',grade:'C',source:'阿里国际站询盘',note:'贴牌定制曾两次问加 Logo；被前任冷场 48 天；策略：1 台样机也打专属 Logo —— 20_破零开单作战方案'},
{company:'Janez',contact:'Janez',country:'斯洛文尼亚',grade:'C',source:'阿里国际站询盘',note:'普通碳钢地牛；前任误报 $655 不锈钢吓跑 40 天；已推 $160 碳钢底价等唤醒'},
{company:'Eugenio',contact:'Eugenio',country:'智利',grade:'C',source:'阿里国际站询盘',note:'400kg 升降车；前任报 $700 天价运费吓跑 34 天'},
{company:'David',contact:'David',country:'德国',grade:'C',source:'阿里国际站询盘',note:'欧洲时段跟进名单成员 [待补全]'},
{company:'直播间客 Max',contact:'Max',country:'美国',grade:'C',source:'直播间',note:'样品需求（连进 3 次直播间、追问 4 次）；被前任晾死 [待补全]'}
]
};

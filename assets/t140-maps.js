/* t140: Interactive Animated SVG Mind Maps for Heidelberg Catechism (52 LD) & WSC (107 Q) */
(function(){
  "use strict";

  /* ── Palette (works crisply in light AND dark themes via CSS color-mix) ── */
  const COL = {
    gold:  "#c0841a",
    rose:  "#c2415c",
    teal:  "#1d8a7e",
    blue:  "#2b6cb0",
    indigo:"#6352c7",
    green: "#2f855a",
    amber: "#b86b14"
  };

  /* ════════════════════════════════════════════════════════════════════════
     1. HEIDELBERG CATECHISM — ALL 52 LORD'S DAYS (from 07b12 + 07b13)
     ════════════════════════════════════════════════════════════════════════ */
  const HC_LDS = [
    // 总纲 (p1)
    {ld:1, q:"Q1–2", p:"p1", part:"总纲 · 唯一安慰", c:COL.gold, t:"我们唯一的安慰与三一上帝",
      b:[["生死间我属谁",["不属自己，乃属信实的救主耶稣基督","子：用宝血完全偿还罪债、脱离魔鬼权势","父：若非天父允许，一根头发也不掉落","灵：赐永生确据，使我甘心乐意为祂而活"]],
         ["必须知道三件事",["① 罪恶与愁苦有多大（主日 2–4）","② 如何脱离一切罪恶与愁苦（主日 5–31）","③ 当如何为这拯救感谢神（主日 32–52）"]]]},
    // 第一部 愁苦 (p1)
    {ld:2, q:"Q3–5", p:"p1", part:"第一部 · 罪恶与愁苦", c:COL.rose, t:"律法显明愁苦与爱的总纲",
      b:[["从何知晓愁苦",["从神的律法认识自己的罪恶与败坏"]],
         ["律法总纲与本性",["尽心尽性尽力爱神，并爱人如己","按本性人全然不能遵守，反倒倾向恨神恨人"]]]},
    {ld:3, q:"Q6–8", p:"p1", part:"第一部 · 罪恶与愁苦", c:COL.rose, t:"神的形象、堕落与全然败坏",
      b:[["起初受造良善",["神按自己公义圣洁的形象造人，为要荣耀祂"]],
         ["败坏的根源",["始祖亚当夏娃在乐园违命堕落，人性全面中毒","除非借圣灵重生，人完全无力行善、倾向诸恶"]]]},
    {ld:4, q:"Q9–11", p:"p1", part:"第一部 · 罪恶与愁苦", c:COL.rose, t:"神的公义、刑罚与怜悯",
      b:[["神绝不冤枉人",["神造人时已赐守法能力，乃人自愿受诱而背叛"]],
         ["公义与怜悯并行",["神既慈爱又极公义，罪必受今生与永恒的刑罚","救赎必须完全满足神公义的要求"]]]},
    // 第二部 救赎 (p2)
    {ld:5, q:"Q12–15", p:"p2", part:"第二部 · 中保与真信", c:COL.teal, t:"寻求合乎公义的中保与救主",
      b:[["人的无能",["我们无力自赎，反日日加添罪债","任何受造物都不能代人承受神永恒的忿怒"]],
         ["中保的资格",["必须是真实无罪的人，同时又必须是真实的神"]]]},
    {ld:6, q:"Q16–19", p:"p2", part:"第二部 · 中保与真信", c:COL.teal, t:"完全之神与完全之人的中保",
      b:[["为何神人二性",["真人：因人性犯罪，须由无罪真人代偿","真神：借神性大能担当神忿怒并赢回公义生命"]],
         ["福音的启示",["这中保就是主耶稣基督","神在乐园起初应许，借先知礼仪预表，终在独生子成全"]]]},
    {ld:7, q:"Q20–23", p:"p2", part:"第二部 · 中保与真信", c:COL.teal, t:"真信心的本质与使徒信经",
      b:[["得救的唯一途径",["唯有借真信心与基督联合并领受祂一切恩惠者得救"]],
         ["真信心二要素",["确实的知识：笃信神在圣经中一切启示为真","坚定的信靠：圣灵借福音在我心生发，确信赦罪唯独因基督功劳"]]]},
    {ld:8, q:"Q24–25", p:"p2", part:"第二部 · 使徒信经与圣父", c:COL.blue, t:"使徒信经三段与三位一体",
      b:[["信经三段划分",["圣父与我们的受造 · 圣子与我们的救赎 · 圣灵与我们的成圣"]],
         ["三位一体真神",["神独一无二，却在圣经中启示为父、子、圣灵三个不同位格"]]]},
    {ld:9, q:"Q26", p:"p2", part:"第二部 · 使徒信经与圣父", c:COL.blue, t:"全能创造主是我信实的天父",
      b:[["创造与收养",["从无造有天地万物，并凭永恒旨意托住治理"]],
         ["儿女的信靠",["因基督缘故，祂是我的神、我的父，必供应身心所需并化万事为益"]]]},
    {ld:10, q:"Q27–28", p:"p2", part:"第二部 · 使徒信经与圣父", c:COL.blue, t:"神的护理与明白护理的益处",
      b:[["护理的含义",["神无所不在、无所不能的大能，如亲手托住治理万有","世事绝非偶然，皆出于天父之手"]],
         ["三大属灵益处",["逆境中忍耐 · 顺境中感恩 · 对未来笃信天父永不使我们与祂的爱隔绝"]]]},
    {ld:11, q:"Q29–30", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"耶稣：唯一且完全的救主",
      b:[["耶稣之名",["意即“救主”，因祂要将自己的百姓从罪恶里救出来"]],
         ["唯一救主",["凡在圣徒、自己或别处寻救恩者，皆实质否认耶稣为唯一救主"]]]},
    {ld:12, q:"Q31–32", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"基督三重职分与基督徒身份",
      b:[["基督（受膏者）三职",["大先知：完全启示神救赎隐密旨意","唯一大祭司：一次献身赎罪并代求","永恒君王：以道与灵治理保守我们"]],
         ["基督徒有份于受膏",["借信心成为基督肢体：先知（认主名）、祭司（献己为活祭）、君王（与罪争战并与主同王）"]]]},
    {ld:13, q:"Q33–34", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"神独生子、养子与买赎之主",
      b:[["独生子与养子",["唯基督是神永恒本性独生子；我们乃因祂蒙恩被收养为神儿女"]],
         ["称祂为主",["祂不用金银，乃用宝血将我们身心从罪与魔鬼权下买赎归祂自己"]]]},
    {ld:14, q:"Q35–36", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"圣灵成孕与童贞女所生",
      b:[["道成肉身",["永恒神子借圣灵大能取了马利亚真实人性，却毫无罪污"]],
         ["带来的益处",["祂成为我们的中保，以完全圣洁遮盖我在神面前生来就有的罪孽"]]]},
    {ld:15, q:"Q37–39", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"受苦、彼拉多定罪与十字架",
      b:[["一生担当忿怒",["基督在世全部时间，尤其末了，以身心担当神对全人类罪恶的忿怒"]],
         ["十架咒诅",["在世上法官前被定罪，为要叫我们在神最后审判前免被定罪","被挂木头证明祂替我们承担了律法的咒诅"]]]},
    {ld:16, q:"Q40–44", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"受死、埋葬与降在阴间",
      b:[["受死与埋葬",["唯有神子之死能偿还罪债；埋葬证明祂真实死了","信徒之死不再是罪债刑罚，乃是止息犯罪、进入永生之门"]],
         ["降在阴间",["在极深试炼中确信：基督已借无法言喻的忧伤痛苦，救我脱离地狱的煎熬"]]]},
    {ld:17, q:"Q45", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"基督复活带来的三大恩惠",
      b:[["三大复活恩惠",["① 胜过死亡，使我们有份于祂受死赢回的公义","② 借祂大能使我们今生复起进入新生命","③ 成为我们将来荣耀身体复活的稳固凭据"]]]},
    {ld:18, q:"Q46–49", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"基督升天与神人二性同在",
      b:[["升天与同在",["按人性祂在天上，按神性、威严、恩典与圣灵祂片刻不离我们"]],
         ["升天三大益处",["① 在天父面前作我们的中保代求","② 我们的肉身已在天上作保证，元首必接肢体同去","③ 差遣圣灵作凭据，使我们思念天上之事"]]]},
    {ld:19, q:"Q50–52", p:"p2", part:"第二部 · 圣子与救赎", c:COL.indigo, t:"坐父右边掌权与荣耀再来审判",
      b:[["坐父右边",["作为教会元首，天父借祂治理万有；祂借圣灵浇灌恩赐并保护我们胜过仇敌"]],
         ["再来审判的安慰",["在一切患难逼迫中抬头盼望：那曾代我受审的主，必从天降临接我进入永恒喜乐"]]]},
    {ld:20, q:"Q53", p:"p2", part:"第二部 · 圣灵教会与永生", c:COL.blue, t:"圣灵神所赐的永恒安慰",
      b:[["圣灵的位格",["与父、子同为永恒真神"]],
         ["圣灵的工作",["赐予我，借真信心使我有份于基督及其一切恩惠，安慰我并永远与我同在"]]]},
    {ld:21, q:"Q54–56", p:"p2", part:"第二部 · 圣灵教会与永生", c:COL.blue, t:"大公教会、圣徒相通与罪得赦免",
      b:[["大公教会与相通",["神子借圣灵与圣道从全人类招聚、保护、存留选民直到永生","信徒同为基督肢体，甘心彼此分享恩赐益处"]],
         ["罪得赦免",["因基督赎罪祭，神永不再记念我一切罪过与一生挣扎的罪性，白白赐我基督的义"]]]},
    {ld:22, q:"Q57–58", p:"p2", part:"第二部 · 圣灵教会与永生", c:COL.blue, t:"身体复活与永生的双重安慰",
      b:[["身体复活",["死后灵魂即刻归于元首基督；末日身体借基督大能复活与灵魂联合，像主荣耀身体"]],
         ["永生确据",["今生心中已初尝永恒喜乐，来生必享眼未见、耳未闻的完全福乐永远赞美神"]]]},
    {ld:23, q:"Q59–61", p:"p2", part:"第二部 · 称义与善行", c:COL.teal, t:"唯独因信称义的宝贵益处",
      b:[["如何算为义",["虽良心控告我干犯众诫，神单凭恩典将基督完全的赎罪、公义与圣洁归算给我"]],
         ["唯独借信心领受",["不是因信心本身的功德，乃因信心是领受并支取基督公义的唯一器皿"]]]},
    {ld:24, q:"Q62–64", p:"p2", part:"第二部 · 称义与善行", c:COL.teal, t:"善行非称义根基乃信仰果子",
      b:[["善行不能称义",["连我们今生最好的善行也受罪污染；神赐赏赐纯出于恩典而非功劳"]],
         ["绝不致人放纵",["凡借真信心接枝在基督里的，必然结出感恩的果子"]]]},
    {ld:25, q:"Q65–68", p:"p2", part:"第二部 · 真道圣礼与钥匙", c:COL.blue, t:"圣道生发信心、圣礼坚固信心",
      b:[["圣道与圣礼",["圣灵借福音宣讲在心生发真信，并借圣礼印证坚固信心"]],
         ["新约两大圣礼",["基督只设立洗礼与圣餐，将福音应许具体化、可见化地指向十架一次献祭"]]]},
    {ld:26, q:"Q69–71", p:"p2", part:"第二部 · 真道圣礼与钥匙", c:COL.blue, t:"洗礼：基督宝血与圣灵洗净",
      b:[["外在水洗与内里印证",["水洗去身体污秽的事实，印证基督宝血与圣灵同样真实洗净我灵魂的罪污"]],
         ["双重洗净",["宝血洗净（因信得赦免称义）与圣灵更新（成圣治死老我）"]]]},
    {ld:27, q:"Q72–74", p:"p2", part:"第二部 · 真道圣礼与钥匙", c:COL.blue, t:"澄清洗礼误解与婴儿受洗",
      b:[["水非洗罪本身",["唯有基督宝血与圣灵能洗罪；称水为“重生之洗”乃圣经圣礼语言"]],
         ["圣约儿女受洗",["信徒婴孩同在神的圣约与教会中，正如旧约割礼，新约当以洗礼归入恩典之约"]]]},
    {ld:28, q:"Q75–77", p:"p2", part:"第二部 · 真道圣礼与钥匙", c:COL.blue, t:"圣餐：记念、喂养与联合",
      b:[["可见的应许",["正如眼见擘饼递杯、口尝饼酒，基督的身体同样确实为我舍弃、宝血为我流出"]],
         ["领受基督身体宝血",["以信心领受基督苦难之死，并借圣灵与祂荣耀身体日益紧密联合"]]]},
    {ld:29, q:"Q78–79", p:"p2", part:"第二部 · 真道圣礼与钥匙", c:COL.blue, t:"饼酒本质与属灵真联合",
      b:[["非变质乃圣礼印记",["饼酒并未变成基督真体真血，而是按圣礼性质作为确实的记号与印证"]],
         ["真实喂养灵魂",["借圣灵使我们真实有份于基督自己，正如饼酒维系肉身生命"]]]},
    {ld:30, q:"Q80–82", p:"p2", part:"第二部 · 真道圣礼与钥匙", c:COL.blue, t:"主餐桌与当赴圣餐之人",
      b:[["十架一次献祭",["圣餐见证罪借十架一次献祭完全得赦，绝非重新献祭的祭坛"]],
         ["省察与护卫圣桌",["唯真诚恨恶己罪、信靠基督并愿在爱中活出感恩者当赴席；不信不悔改者当借钥匙劝戒"]]]},
    {ld:31, q:"Q83–85", p:"p2", part:"第二部 · 真道圣礼与钥匙", c:COL.blue, t:"天国的两把钥匙",
      b:[["第一把：宣讲圣洁福音",["向真信者宣告天国敞开、罪得赦免；向不信不悔改者宣告神忿怒与永恒定罪"]],
         ["第二把：教会劝惩纪律",["按太18章步骤挽回犯罪弟兄，必要时暂禁圣礼，直至显出真实悔改再接纳"]]]},
    // 第三部 感恩 (p3)
    {ld:32, q:"Q86–87", p:"p3", part:"第三部 · 悔改与善行", c:COL.green, t:"感恩行善的四大理由",
      b:[["为何仍须行善",["① 基督借圣灵更新我们成为祂的形象","② 以一生向神献上感恩使神得荣耀","③ 借果子确知自己有真信心","④ 以敬虔品行引领邻舍归主"]],
         ["警戒不悔改者",["凡沉溺恶行不愿回转归向神者，不能承受神的国"]]]},
    {ld:33, q:"Q88–91", p:"p3", part:"第三部 · 悔改与善行", c:COL.green, t:"真悔改二要素与真善行三标准",
      b:[["真实悔改",["治死旧人（真心痛悔恨恶罪、日益逃避）＋ 活出新人（在基督里以神为乐、甘心行善）"]],
         ["真善行三标准",["唯独出于真信心 · 唯独合乎神律法 · 唯独归荣耀于神"]]]},
    {ld:34, q:"Q92–95", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"十诫序言、两块法版与第一诫",
      b:[["十诫结构",["先恩典后律法（领出埃及）；前四诫论爱神、后六诫论爱邻舍"]],
         ["第一诫：敬拜对象",["弃绝一切偶像与受造物信靠，唯独认识、敬畏、爱戴、信赖独一真神"]]]},
    {ld:35, q:"Q96–98", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第二诫：合乎圣经的敬拜方式",
      b:[["禁止造像",["不可用任何形像描绘神，也不可按圣经未吩咐的方法敬拜神"]],
         ["活道胜于哑像",["基督徒当借圣道宣讲受教，而非借无声的画像偶像"]]]},
    {ld:36, q:"Q99–100", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第三诫：尊荣圣名与禁戒亵渎",
      b:[["不可妄称神名",["禁止咒诅、起假誓、轻率呼求神名，也不可沉默纵容他人亵渎"]],
         ["敬畏称呼",["唯独存敬畏之心使用圣名，使祂得正确的承认、敬拜与荣耀"]]]},
    {ld:37, q:"Q101–102", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第三诫续：敬虔正当的起誓",
      b:[["何时可起誓",["当官长要求或为维护真理诚信之必要时，可敬虔奉神名起誓"]],
         ["唯独奉神名",["不可奉圣徒或受造物起誓，因唯独神鉴察人心并审判虚谎"]]]},
    {ld:38, q:"Q103", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第四诫：圣道事奉与永恒安息",
      b:[["主日聚会",["维持福音事奉与神学教导；尤在主日勤赴教会听道、领圣礼、公祷并赒济穷人"]],
         ["永恒安息的预尝",["一生止息恶行，让主借圣灵在我们里面作工，今生即开始永恒的安息"]]]},
    {ld:39, q:"Q104", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第五诫：孝敬父母与顺服权柄",
      b:[["敬爱与顺服",["向父母及一切掌权者存尊荣、爱心、忠心，顺服正当教导与管教"]],
         ["忍耐软弱",["因神喜悦借他们治理我们，在主里忍耐他们的软弱（但以不违背神命令为界限）"]]]},
    {ld:40, q:"Q105–107", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第六诫：不可杀人，以爱护命",
      b:[["根除杀机",["禁止在思想、言语、表情或行动上侮辱、憎恨、伤害邻舍，连嫉妒报复也算杀人根源"]],
         ["积极护卫生命",["爱邻舍如己，以忍耐、和平、温柔、怜悯待人，竭力保护其免受伤害"]]]},
    {ld:41, q:"Q108–109", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第七诫：婚姻圣洁与身心贞洁",
      b:[["圣灵的殿",["无论已婚未婚，身体灵魂皆是圣灵之殿，当保持完全贞洁端庄"]],
         ["禁止一切不洁",["神咒诅一切淫乱、不洁之念、言语、举止及任何诱发情欲之事"]]]},
    {ld:42, q:"Q110–111", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第八诫：诚实勤劳与增进邻益",
      b:[["禁止一切不义之财",["不仅禁偷盗抢劫，更禁欺诈、短斤少两、贪婪及挥霍神所赐之物"]],
         ["积极善用财物",["竭力增进邻舍益处，如己所愿待人，殷勤作工以便帮补缺乏者"]]]},
    {ld:43, q:"Q112", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第九诫：爱慕真理与护卫名誉",
      b:[["禁止一切虚谎",["不可作假见证、歪曲人话、背后说人、毁谤或未经听审就轻率定罪"]],
         ["积极捍卫名誉",["在法庭与日常皆爱慕、诚实说出并维护真理，竭力保护邻舍好名声"]]]},
    {ld:44, q:"Q113–115", p:"p3", part:"第三部 · 立约十诫", c:COL.green, t:"第十诫与严格宣讲十诫的功用",
      b:[["第十诫：洁净心念",["连最微小的违诫意念也不可存留，乃全心恨恶诸罪、爱慕公义"]],
         ["为何严格宣讲十诫",["① 一生愈发认识罪性，更热切在基督里求赦免与义","② 不断恳求圣灵恩典，日益更新像神形象，直到来生达于完全"]]]},
    {ld:45, q:"Q116–119", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"祷告是感恩的核心与主祷文总纲",
      b:[["为何必须祷告",["祷告是神所要求感恩的最重要部分；神只把恩典与圣灵赐给恒切祈求感谢之人"]],
         ["蒙垂听祷告的条件",["按神心意、深知己匮乏谦卑祈求、唯靠主基督稳固根基祈求"]]]},
    {ld:46, q:"Q120–121", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"主祷文序言：我们在天上的父",
      b:[["称神为父",["唤醒如孩童般的敬畏与信靠：因基督神已是我们的父，比世父更乐意赐下善物"]],
         ["在天上",["不以属世狭隘看待神威严，乃仰望祂全能大能供应身心一切所需"]]]},
    {ld:47, q:"Q122", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"第一祈求：愿人都尊祢的名为圣",
      b:[["首要祈求",["求神先使我们正确认识祂，并在祂一切作为中尊荣赞美祂的大能、智慧、良善、公义、慈爱与真理"]],
         ["生命见证",["求神引导我们一切思想、言语、行为，使神圣名因我们得荣耀而非受亵渎"]]]},
    {ld:48, q:"Q123", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"第二祈求：愿祢的国降临",
      b:[["圣道与圣灵掌权",["求神以圣道与圣灵治理我们，使我们日益顺服祂；保守并扩充祂的教会"]],
         ["败坏魔鬼作为",["摧毁一切抵挡神圣道与教会的权势，直到神荣耀国度完全降临"]]]},
    {ld:49, q:"Q124", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"第三祈求：愿祢的旨意行在地上",
      b:[["舍己顺服",["求神使我们和众人都放弃己意，毫无怨言地顺服祂独一美善的旨意"]],
         ["如同天使",["叫每人甘心忠心履行各自呼召与职分，正如天上众天使一样"]]]},
    {ld:50, q:"Q125", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"第四祈求：日用的饮食今日赐给我们",
      b:[["仰望供应",["求神照顾身体一切所需，使我们认出唯有祂是一切美善的源头"]],
         ["唯靠赐福",["若无神赐福，劳碌与恩赐皆无益处；求使我们不靠受造物，唯独信靠祂"]]]},
    {ld:51, q:"Q126", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"第五祈求：免我们的债",
      b:[["因宝血赦免",["因基督宝血，求神不将我们这可怜罪人的一切过犯与内住罪性归算给我们"]],
         ["饶恕的凭据",["正如我们在自己里面看见神恩典的明证：立定心志真诚饶恕邻舍"]]]},
    {ld:52, q:"Q127–129", p:"p3", part:"第三部 · 祷告与主祷文", c:COL.amber, t:"第六祈求、颂赞与“阿们”的稳固确信",
      b:[["属灵争战（Q127）",["我们极其软弱，魔鬼、世界与肉体不断攻击；求主借圣灵大能保守坚固直到完全得胜"]],
         ["颂赞与阿们（Q128–129）",["国度、权柄、荣耀全是祢的：祂既有能力又乐意赐福，一切荣耀归祂","阿们：诚心所愿！神垂听我的祷告，比我心所切慕的更加确定"]]]}
  ];

  /* ════════════════════════════════════════════════════════════════════════
     2. WESTMINSTER SHORTER CATECHISM — ALL 31 GROUPS / 107 Q (09b15–09b17)
     ════════════════════════════════════════════════════════════════════════ */
  const WSC_GROUPS = [
    // 引言 + 第一部分：当信的真理 (faith)
    {id:"w1", q:"Q1–3", p:"faith", part:"引言 · 总纲", c:COL.gold, t:"人生首要目的与圣经唯一准则", xref:"index.html#ld1", xlbl:"对照海德堡 LD1",
      b:[["Q1 人生首要目的",["荣耀神，并以祂为乐，直到永远"]],
         ["Q2–3 圣经准则与大纲",["新旧约圣经是唯一无误的准则","两大教导：① 人对神当信的真理（Q4–38）② 神要人当尽的本分（Q39–107）"]]]},
    {id:"w2", q:"Q4–6", p:"faith", part:"第一部 · 神的属性与三一", c:COL.blue, t:"神是怎样的神（独一与三位一体）", xref:"index.html#ld8", xlbl:"对照海德堡 LD8",
      b:[["Q4 神的本性与属性",["神是灵：本性、智慧、权能、圣洁、公义、恩慈、诚实皆无限无量、无始无终、永不改变"]],
         ["Q5–6 独一与三一",["独一无二、又真又活的神","圣父、圣子、圣灵三个位格：同一本体，权能荣耀相等"]]]},
    {id:"w3", q:"Q7–8", p:"faith", part:"第一部 · 预旨创造护理", c:COL.blue, t:"神的永恒预旨与执行", xref:"index.html#ld9", xlbl:"对照海德堡 LD9",
      b:[["Q7 神的预旨",["神从永恒根据自己美意，为自己荣耀，预定一切将要发生之事"]],
         ["Q8 如何执行",["借着「创造之工」与「护理之工」执行祂永恒的预旨"]]]},
    {id:"w4", q:"Q9–10", p:"faith", part:"第一部 · 预旨创造护理", c:COL.blue, t:"神的创造与按神形象造人", xref:"index.html#ld3", xlbl:"对照海德堡 LD3",
      b:[["Q9 创造天地",["神用权能的话语，在六日之内从无造有，且都甚好"]],
         ["Q10 造人",["造男造女，按自己的形象（知识、公义、圣洁），并赐管理受造物的权柄"]]]},
    {id:"w5", q:"Q11–12", p:"faith", part:"第一部 · 预旨创造护理", c:COL.blue, t:"神的护理与行为之约", xref:"index.html#ld10", xlbl:"对照海德堡 LD10",
      b:[["Q11 护理之工",["神极其圣洁、智慧、大能地保护并治理一切受造物及其行动"]],
         ["Q12 特别护理（行为之约）",["与亚当立生命之约，以完全顺服为条件，禁食分别善恶树果，违者必死"]]]},
    {id:"w6", q:"Q13–15", p:"faith", part:"第一部 · 人的堕落", c:COL.rose, t:"始祖犯罪、罪的定义与堕落", xref:"index.html#ld3", xlbl:"对照海德堡 LD3",
      b:[["Q13–14 罪的定义",["始祖滥用自由意志犯罪堕落","罪就是不遵行或违背神的律法"]],
         ["Q15 堕落之罪",["吃了禁果，违背与神所立的生命之约"]]]},
    {id:"w7", q:"Q16–19", p:"faith", part:"第一部 · 人的堕落", c:COL.rose, t:"全人类堕落的后果与愁苦", xref:"index.html#ld4", xlbl:"对照海德堡 LD4",
      b:[["Q16–18 归算与原罪",["亚当为全人类立约代表，众人一同在他里面堕落","陷入罪恶与愁苦：原罪（亚当的罪归算＋丧失原义＋本性全然败坏）与一切本罪"]],
         ["Q19 堕落后的愁苦",["失去与神交通，在神忿怒与咒诅之下，受今生诸苦、死亡及永远地狱之刑"]]]},
    {id:"w8", q:"Q20–22", p:"faith", part:"第一部 · 恩典之约与基督", c:COL.indigo, t:"拣选、恩典之约与救主道成肉身", xref:"index.html#ld6", xlbl:"对照海德堡 LD6",
      b:[["Q20 恩典之约",["神因美意从永恒拣选一些人得永生，立恩典之约借救主拯救他们"]],
         ["Q21–22 唯一救主耶稣基督",["永恒神子降世为人，神人两性分清而联合于一个位格直到永远","取真实身体与理性灵魂，借圣灵在童贞女马利亚腹中成胎，却毫无罪污"]]]},
    {id:"w9", q:"Q23–28", p:"faith", part:"第一部 · 恩典之约与基督", c:COL.indigo, t:"基督三重职分、降卑与升高", xref:"index.html#ld12", xlbl:"对照海德堡 LD12–19",
      b:[["Q23–26 三重职分",["先知：借道与灵启示神救赎旨意","祭司：一次献身赎罪满足公义并代求","君王：征服我们归祂、治理保护并胜过一切仇敌"]],
         ["Q27–28 降卑与升高",["降卑：降生卑微、生在律法下、受今生苦楚与神忿怒、十架受死埋葬暂居死权下","升高：第三日复活、升天、坐父右边、末日再来审判世界"]]]},
    {id:"w10", q:"Q29–31", p:"faith", part:"第一部 · 圣灵实施救赎", c:COL.teal, t:"圣灵的实施与有效恩召", xref:"index.html#ld20", xlbl:"对照海德堡 LD20",
      b:[["Q29–30 借圣灵与基督联合",["圣灵将基督赢回的救赎实施于我们，借所赐信心使我们在有效恩召中与基督联合"]],
         ["Q31 有效恩召",["圣灵使人知罪知苦、光照心智认识基督、更新意志，劝服并赐力凭福音白白接受基督"]]]},
    {id:"w11", q:"Q32–36", p:"faith", part:"第一部 · 圣灵实施救赎", c:COL.teal, t:"今生的救恩益处（称义·收养·成圣）", xref:"index.html#ld23", xlbl:"对照海德堡 LD23–24",
      b:[["Q33–35 三大核心恩典",["称义：白白恩典的作为，赦免诸罪，唯因基督公义归算并借信心领受算为义","收养：白白恩典的作为，收纳归入神儿女名分","成圣：白白恩典的持续工作，按神形象更新全人，向罪死向义活"]],
         ["Q36 伴随的五大福分",["确知神的爱 · 良心平安 · 圣灵中的喜乐 · 恩典加增 · 坚忍到底"]]]},
    {id:"w12", q:"Q37–38", p:"faith", part:"第一部 · 圣灵实施救赎", c:COL.teal, t:"死时与复活时的永恒益处", xref:"index.html#ld22", xlbl:"对照海德堡 LD22",
      b:[["Q37 死时的益处",["灵魂立刻完全圣洁进入荣耀；身体仍与基督联合，在坟墓中安息直到复活"]],
         ["Q38 复活时的益处",["在荣耀中复活，审判日公开蒙认并宣告无罪，永远完全以神为乐"]]]},
    // 第二部分：当尽的本分 (duty)
    {id:"w13", q:"Q39–44", p:"duty", part:"第二部 · 道德律总论", c:COL.green, t:"人当尽的本分、道德律与十诫序言", xref:"index.html#ld34", xlbl:"对照海德堡 LD34",
      b:[["Q39–42 顺服与爱的总纲",["神要人顺服祂显明的旨意；道德律总括在十诫中","十诫总纲：尽心尽性尽力尽意爱主你的神，并爱人如己"]],
         ["Q43–44 十诫序言",["「我是耶和华你的神，曾将你从埃及地为奴之家领出来」→ 神既是主、又是立约救赎主，故我们当守祂一切诫命"]]]},
    {id:"w14", q:"Q45–48", p:"duty", part:"第二部 · 十诫（爱神前四诫）", c:COL.green, t:"第一诫：除我以外不可有别的神", xref:"index.html#ld34", xlbl:"对照海德堡 LD34",
      b:[["吩咐与禁止",["吩咐：认识并承认神是独一真神与我们的神，并照样敬拜荣耀祂","禁止：否认神、不敬拜真神，或将当归真神的敬拜荣耀归给别物"]],
         ["「在我面前」的警醒",["无所不见的神鉴察并极恨恶人心中任何拜别神之罪"]]]},
    {id:"w15", q:"Q49–52", p:"duty", part:"第二部 · 十诫（爱神前四诫）", c:COL.green, t:"第二诫：敬拜的纯正原则（规限原则）", xref:"index.html#ld35", xlbl:"对照海德堡 LD35",
      b:[["吩咐与禁止",["吩咐：领受、遵行并纯全保持神在圣经中所规定的一切敬拜与礼仪","禁止：用任何形像敬拜神，或用圣经所未规定的方法敬拜祂"]],
         ["当守之因",["神在我们身上有主权、我们是祂子民、且祂对纯正敬拜有圣洁的忌邪之心"]]]},
    {id:"w16", q:"Q53–56", p:"duty", part:"第二部 · 十诫（爱神前四诫）", c:COL.green, t:"第三诫：圣洁敬畏地使用神名", xref:"index.html#ld36", xlbl:"对照海德堡 LD36–37",
      b:[["吩咐与禁止",["吩咐：圣洁敬畏地使用神的圣名、称号、属性、礼仪、圣言与作为","禁止：一切亵渎或滥用神借以显明自己之事"]],
         ["当守之因",["干犯者虽或逃脱人罚，主我们的神绝不以他为无罪"]]]},
    {id:"w17", q:"Q57–62", p:"duty", part:"第二部 · 十诫（爱神前四诫）", c:COL.green, t:"第四诫：记念安息日（新约主日）", xref:"index.html#ld38", xlbl:"对照海德堡 LD38",
      b:[["时间与圣守方式",["七日定一日归神为圣；自基督复活起改为七日的第一日（主日）","终日停止世务娱乐，专以公私敬拜为念（除必要与怜悯之工外）"]],
         ["禁止与理由",["禁止忽略、敷衍或以闲散恶行亵渎主日；因神赐六日操作、留第七日归己、以身作则并赐福此日"]]]},
    {id:"w18", q:"Q63–66", p:"duty", part:"第二部 · 十诫（爱人后六诫）", c:COL.green, t:"第五诫：孝敬父母与上下同辈本分", xref:"index.html#ld39", xlbl:"对照海德堡 LD39",
      b:[["吩咐与禁止",["吩咐：维护并履行尊长、卑幼、同辈各自当尽的尊荣与本分","禁止：忽略或违背各人在其位分关系上当尽的尊荣与本分"]],
         ["带应许的诫命",["凡守此诫者，只要荣耀神并有益于己，必蒙长寿与蒙福的应许"]]]},
    {id:"w19", q:"Q67–69", p:"duty", part:"第二部 · 十诫（爱人后六诫）", c:COL.green, t:"第六诫：不可杀人（护卫生命）", xref:"index.html#ld40", xlbl:"对照海德堡 LD40",
      b:[["吩咐",["以一切正当方法竭力保全自己与他人的生命"]],
         ["禁止",["非法夺取自己或他人性命，及一切导致伤残生命之念与行为"]]]},
    {id:"w20", q:"Q70–72", p:"duty", part:"第二部 · 十诫（爱人后六诫）", c:COL.green, t:"第七诫：不可奸淫（保守贞洁）", xref:"index.html#ld41", xlbl:"对照海德堡 LD41",
      b:[["吩咐",["在心志、言语、行为上保守自己与他人的贞洁"]],
         ["禁止",["一切不洁的思想、言语与行为"]]]},
    {id:"w21", q:"Q73–75", p:"duty", part:"第二部 · 十诫（爱人后六诫）", c:COL.green, t:"第八诫：不可偷盗（合法增进财富）", xref:"index.html#ld42", xlbl:"对照海德堡 LD42",
      b:[["吩咐",["正当获取并增进自己与他人的财富及外在产业"]],
         ["禁止",["一切不义妨害自己或他人财富与外在产业之事"]]]},
    {id:"w22", q:"Q76–78", p:"duty", part:"第二部 · 十诫（爱人后六诫）", c:COL.green, t:"第九诫：不可作假见证（维护真理名誉）", xref:"index.html#ld43", xlbl:"对照海德堡 LD43",
      b:[["吩咐",["维护并促进人与人之间的真理，以及自己与他人的好名声（尤在作证时）"]],
         ["禁止",["一切损害真理，或伤害自己与他人好名声的言行"]]]},
    {id:"w23", q:"Q79–81", p:"duty", part:"第二部 · 十诫（爱人后六诫）", c:COL.green, t:"第十诫：不可贪恋（知足与仁爱）", xref:"index.html#ld44", xlbl:"对照海德堡 LD44",
      b:[["吩咐",["完全知足于自己的境遇，并以端正仁爱之心待邻舍及其所有"]],
         ["禁止",["对己境不满、嫉妒或眼红邻舍之福，及对属邻舍之物存任何不正之念"]]]},
    {id:"w24", q:"Q82–84", p:"duty", part:"第二部 · 罪与刑罚", c:COL.rose, t:"人不能全守律法、罪的轻重与刑罚", xref:"index.html#ld44", xlbl:"对照海德堡 LD44",
      b:[["Q82–83 无人全守与罪的轻重",["堕落后无人能今生全守律法，乃日日在意念言语行为上违犯","有些罪因本身或加重情节，在神眼中比他罪更重"]],
         ["Q84 每罪当受之刑",["每一种罪都当受神今生与来世的忿怒与咒诅"]]]},
    {id:"w25", q:"Q85–88", p:"duty", part:"第二部 · 信心悔改与蒙恩之道", c:COL.amber, t:"脱离神忿怒：信心、悔改与蒙恩之道", xref:"index.html#ld7", xlbl:"对照海德堡 LD7 & 33",
      b:[["Q85–87 信心与得生命的悔改",["信靠耶稣基督（唯独按福音所赐接受并倚靠祂得救）","得生命的悔改（真心知罪、领悟神在基督里的怜悯，痛悔恨罪转离归神、立志顺服）"]],
         ["Q88 外在蒙恩之道",["基督借以传递救赎恩惠的常规外在途径：圣道、圣礼与祷告"]]]},
    {id:"w26", q:"Q89–90", p:"duty", part:"第二部 · 信心悔改与蒙恩之道", c:COL.amber, t:"圣道如何成为有效蒙恩之道", xref:"index.html#ld25", xlbl:"对照海德堡 LD25",
      b:[["Q89 圣灵使圣道有效",["神的灵使读经（尤其讲道）成为使罪人知罪归正、在圣洁安慰中借信得救的有效途径"]],
         ["Q90 如何读经听道",["殷勤预备并祷告领受、以信心爱心接受、存记于心并在生活中切实遵行"]]]},
    {id:"w27", q:"Q91–93", p:"duty", part:"第二部 · 信心悔改与蒙恩之道", c:COL.amber, t:"圣礼的本质、功效与新约二礼", xref:"index.html#ld25", xlbl:"对照海德堡 LD25",
      b:[["Q91–92 圣礼功效与定义",["圣礼有效非因礼仪或施礼者本身功德，乃唯独借基督赐福与圣灵在信徒心中作工","基督设立的圣洁礼仪，借可见记号将基督及新约恩惠向信徒表明、印证并实施"]],
         ["Q93 新约两大圣礼",["唯独洗礼与圣餐"]]]},
    {id:"w28", q:"Q94–95", p:"duty", part:"第二部 · 信心悔改与蒙恩之道", c:COL.amber, t:"洗礼的意义与受洗对象", xref:"index.html#ld26", xlbl:"对照海德堡 LD26–27",
      b:[["Q94 洗礼定义",["奉父、子、圣灵的名用水施洗，表征并印证我们接枝于基督、有份于恩典之约并归属主"]],
         ["Q95 受洗对象",["不可施于有形教会之外者（直到他们宣信顺服基督）；有形教会成员的婴孩当受洗"]]]},
    {id:"w29", q:"Q96–97", p:"duty", part:"第二部 · 信心悔改与蒙恩之道", c:COL.amber, t:"圣餐的意义与合宜领受", xref:"index.html#ld28", xlbl:"对照海德堡 LD28–30",
      b:[["Q96 圣餐定义",["按基督吩咐分发领受饼酒，表征祂的受死；合宜领受者借信心而非肉体口腹有份于祂的体血，得属灵喂养"]],
         ["Q97 自我省察",["省察自己分辨主身之知识、以主为粮之信心、悔改、爱心与新顺服，免得吃喝自己的罪"]]]},
    {id:"w30", q:"Q98–99", p:"duty", part:"第二部 · 祷告与主祷文", c:COL.gold, t:"祷告的定义与主祷文指引", xref:"index.html#ld45", xlbl:"对照海德堡 LD45",
      b:[["Q98 祷告定义",["奉基督的名，为合乎神旨意之事向神倾心吐意，承认罪过并感恩领受祂的怜悯"]],
         ["Q99 祷告准则",["全本圣经指引祷告，而基督所教导的主祷文是最特别的典范"]]]},
    {id:"w31", q:"Q100–107", p:"duty", part:"第二部 · 祷告与主祷文", c:COL.gold, t:"主祷文序言、六祈求与结语颂赞", xref:"index.html#ld46", xlbl:"对照海德堡 LD46–52",
      b:[["序言与前三求（神荣耀）",["序言（Q100）：如儿女近有能乐助之天父，且与众人彼此代祷","① 愿尊祢名为圣（Q101） ② 愿祢国降临（Q102） ③ 愿祢旨意行在地上（Q103）"]],
         ["后三求与结语（人需与颂赞）",["④ 日用饮食（Q104） ⑤ 免我们的债（Q105） ⑥ 不叫遇见试探、救脱离凶恶（Q106）","结语（Q107）：唯从神得祷告确据，将国度权柄荣耀归祂；以「阿们」见证切慕与蒙听确信"]]]}
  ];

  /* ── SVG Helper Builders (Guaranteed 0 Text Overlap) ── */
  function esc(s){
    return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  }

  function svgCurve(x1,y1,x2,y2,col){
    const mx = (x1 + x2) / 2;
    const d = "M"+x1+","+y1+" C"+mx+","+y1+" "+mx+","+y2+" "+x2+","+y2;
    return '<path class="t140-flow-solid" d="'+d+'" stroke="'+col+'"/>'
         + '<path class="t140-flow-path" d="'+d+'" stroke="'+col+'"/>';
  }

  function svgNode(x,y,w,h,col,title,sub,actionAttr,isCenter){
    const rx = isCenter ? 18 : 13;
    const fill = isCenter
      ? 'color-mix(in srgb,'+col+' 20%,var(--bg,#fffdf9))'
      : 'color-mix(in srgb,'+col+' 11%,var(--bg,#fffdf9))';
    const cx = x + w/2;
    const ty = sub ? (y + h/2 - 6) : (y + h/2 + 5);
    let out = '<g class="t140-node" role="button" tabindex="0" '+actionAttr+'>'
      + '<rect class="t140-node-rect" x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+rx+'" fill="'+fill+'" stroke="'+col+'" stroke-width="'+(isCenter?2.4:1.7)+'"/>'
      + '<text x="'+cx+'" y="'+ty+'" text-anchor="middle" font-size="'+(isCenter?15.5:13.5)+'" font-weight="800" fill="var(--tx,#1f1a14)">'+esc(title)+'</text>';
    if(sub){
      out += '<text x="'+cx+'" y="'+(y + h/2 + 13)+'" text-anchor="middle" font-size="11.2" font-weight="600" fill="var(--mut,#5a5144)">'+esc(sub)+'</text>';
    }
    out += '</g>';
    return out;
  }

  function buildHcSvg(view){
    if(view === "all"){
      // Hub-and-flow panoramic mind map (viewBox 920 x 390, zero overlap)
      let p = "";
      // Center -> 4 major trunks
      p += svgCurve(224,195, 290,56, COL.gold);
      p += svgCurve(224,195, 290,148, COL.rose);
      p += svgCurve(224,195, 290,242, COL.teal);
      p += svgCurve(224,195, 290,334, COL.green);
      // Trunk -> leaf branches
      p += svgCurve(540,56, 608,42, COL.gold);
      p += svgCurve(540,148, 608,118, COL.rose);
      p += svgCurve(540,242, 608,194, COL.teal);
      p += svgCurve(540,242, 608,262, COL.indigo);
      p += svgCurve(540,334, 608,334, COL.green);

      let n = "";
      n += svgNode(18,142,206,106,COL.gold,"海德堡要理问答","52 主日 · 129 问全景",'data-hc-view="all"',true);
      n += svgNode(290,24,250,64,COL.gold,"① 总纲 · 唯一安慰","主日 1（Q1–2）",'data-hc-view="p1"',false);
      n += svgNode(290,116,250,64,COL.rose,"② 第一部 · 罪恶与愁苦","主日 2–4（Q3–11）",'data-hc-view="p1"',false);
      n += svgNode(290,210,250,64,COL.teal,"③ 第二部 · 我们的救赎","主日 5–31（Q12–85）",'data-hc-view="p2"',false);
      n += svgNode(290,302,250,64,COL.green,"④ 第三部 · 我们的感恩","主日 32–52（Q86–129）",'data-hc-view="p3"',false);

      n += svgNode(608,14,294,56,COL.gold,"生死属基督 · 必知三件事","三一神保守与永生确据",'data-hc-ld="1"',false);
      n += svgNode(608,90,294,56,COL.rose,"律法显罪 · 堕落 · 神公义","人全然败坏，需完全中保",'data-hc-ld="2"',false);
      n += svgNode(608,166,294,56,COL.teal,"中保真信 · 使徒信经三一","LD5–22：父造 · 子赎 · 灵成圣",'data-hc-ld="8"',false);
      n += svgNode(608,234,294,56,COL.indigo,"因信称义 · 真道圣礼钥匙","LD23–31：洗礼 · 圣餐 · 钥匙",'data-hc-ld="23"',false);
      n += svgNode(608,306,294,56,COL.green,"悔改善行 · 十诫 · 主祷文","LD32–44 十诫 · LD45–52 祷告",'data-hc-ld="32"',false);

      return '<svg class="t140-svg" viewBox="0 0 920 390" role="img" aria-label="海德堡要理问答52主日全景思维导图">'+p+n+'</svg>';
    }
    if(view === "p1"){
      let p = "";
      p += svgCurve(210,105, 250,105, COL.gold);
      p += svgCurve(440,105, 480,105, COL.rose);
      p += svgCurve(670,105, 710,105, COL.rose);
      let n = "";
      n += svgNode(20,55,190,100,COL.gold,"主日 1（Q1–2）","唯一安慰 · 必知三件事",'data-hc-ld="1"',true);
      n += svgNode(250,55,190,100,COL.rose,"主日 2（Q3–5）","律法显罪 · 爱的总纲",'data-hc-ld="2"',false);
      n += svgNode(480,55,190,100,COL.rose,"主日 3（Q6–8）","神形象 · 堕落 · 败坏",'data-hc-ld="3"',false);
      n += svgNode(710,55,190,100,COL.rose,"主日 4（Q9–11）","神公义 · 刑罚 · 怜悯",'data-hc-ld="4"',false);
      return '<svg class="t140-svg" viewBox="0 0 920 210" role="img" aria-label="总纲与愁苦流程图（主日1至4）">'+p+n+'</svg>';
    }
    if(view === "p2"){
      // 2-row 6-stage flowchart (920 x 250)
      let p = "";
      p += svgCurve(285,62, 330,62, COL.teal);
      p += svgCurve(595,62, 640,62, COL.blue);
      p += svgCurve(765,102, 160,148, COL.indigo);
      p += svgCurve(285,188, 330,188, COL.blue);
      p += svgCurve(595,188, 640,188, COL.teal);
      let n = "";
      n += svgNode(25,22,260,80,COL.teal,"① 中保与真信心","主日 5–7（Q12–23）",'data-hc-ld="5"',false);
      n += svgNode(330,22,265,80,COL.blue,"② 信经与圣父创造护理","主日 8–10（Q24–28）",'data-hc-ld="8"',false);
      n += svgNode(640,22,255,80,COL.indigo,"③ 圣子降卑与升高","主日 11–19（Q29–52）",'data-hc-ld="12"',false);
      n += svgNode(25,148,260,80,COL.blue,"④ 圣灵、教会与永生","主日 20–22（Q53–58）",'data-hc-ld="20"',false);
      n += svgNode(330,148,265,80,COL.teal,"⑤ 因信称义与善行果子","主日 23–24（Q59–64）",'data-hc-ld="23"',false);
      n += svgNode(640,148,255,80,COL.blue,"⑥ 真道、圣礼与天国钥匙","主日 25–31（Q65–85）",'data-hc-ld="25"',false);
      return '<svg class="t140-svg" viewBox="0 0 920 250" role="img" aria-label="第二部救赎六阶段流程图（主日5至31）">'+p+n+'</svg>';
    }
    // p3: Gratitude 4 stages
    let p = "";
    p += svgCurve(215,105, 250,105, COL.green);
    p += svgCurve(445,105, 480,105, COL.green);
    p += svgCurve(675,105, 710,105, COL.amber);
    let n = "";
    n += svgNode(20,55,195,100,COL.green,"① 悔改与真善行","主日 32–33（Q86–91）",'data-hc-ld="32"',false);
    n += svgNode(250,55,195,100,COL.green,"② 爱神前四诫","主日 34–38（Q92–103）",'data-hc-ld="34"',false);
    n += svgNode(480,55,195,100,COL.green,"③ 爱人后六诫","主日 39–44（Q104–115）",'data-hc-ld="39"',false);
    n += svgNode(710,55,190,100,COL.amber,"④ 祷告与主祷文","主日 45–52（Q116–129）",'data-hc-ld="45"',false);
    return '<svg class="t140-svg" viewBox="0 0 920 210" role="img" aria-label="第三部感恩流程图（主日32至52）">'+p+n+'</svg>';
  }

  function buildWscSvg(view){
    if(view === "all"){
      let p = "";
      p += svgCurve(226,188, 290,56, COL.gold);
      p += svgCurve(226,188, 290,188, COL.blue);
      p += svgCurve(226,188, 290,320, COL.green);

      p += svgCurve(540,56, 608,46, COL.gold);
      p += svgCurve(540,188, 608,128, COL.blue);
      p += svgCurve(540,188, 608,196, COL.indigo);
      p += svgCurve(540,320, 608,268, COL.green);
      p += svgCurve(540,320, 608,336, COL.amber);

      let n = "";
      n += svgNode(18,136,208,104,COL.gold,"威敏小要理问答","107 问 · 1647 全景",'data-wsc-view="all"',true);
      n += svgNode(290,24,250,64,COL.gold,"🌟 引言 · 总纲","Q1–3：目的与圣经准则",'data-wsc-view="faith"',false);
      n += svgNode(290,156,250,64,COL.blue,"📖 第一部 · 当信真理","Q4–38：神、堕落与救赎",'data-wsc-view="faith"',false);
      n += svgNode(290,288,250,64,COL.green,"⚖️ 第二部 · 当尽本分","Q39–107：律法与蒙恩之道",'data-wsc-view="duty"',false);

      n += svgNode(608,18,294,56,COL.gold,"荣耀神以祂为乐 · 唯独圣经","Q1–3 人生目的与两部大纲",'data-wsc-id="w1"',false);
      n += svgNode(608,100,294,56,COL.blue,"神性三一 · 预旨创造护理 · 堕落","Q4–19 神论、行为之约与原罪",'data-wsc-id="w2"',false);
      n += svgNode(608,168,294,56,COL.indigo,"恩典之约 · 基督三职 · 圣灵实施","Q20–38 称义收养成圣与永恒福乐",'data-wsc-id="w8"',false);
      n += svgNode(608,240,294,56,COL.green,"道德律总论 · 十诫逐条 · 罪刑","Q39–84 爱神爱人与违律刑罚",'data-wsc-id="w13"',false);
      n += svgNode(608,308,294,56,COL.amber,"信悔 · 圣道圣礼 · 祷告主祷文","Q85–107 洗礼圣餐与六祈求",'data-wsc-id="w25"',false);

      return '<svg class="t140-svg" viewBox="0 0 920 385" role="img" aria-label="威斯敏斯特小要理问答107问全景思维导图">'+p+n+'</svg>';
    }
    if(view === "faith"){
      let p = "";
      p += svgCurve(285,62, 330,62, COL.gold);
      p += svgCurve(595,62, 640,62, COL.blue);
      p += svgCurve(765,102, 160,148, COL.rose);
      p += svgCurve(285,188, 330,188, COL.indigo);
      p += svgCurve(595,188, 640,188, COL.teal);
      let n = "";
      n += svgNode(25,22,260,80,COL.gold,"① 引言：目的与圣经","Q1–3 荣耀神 · 唯一准则",'data-wsc-id="w1"',false);
      n += svgNode(330,22,265,80,COL.blue,"② 神的属性、三一与预旨","Q4–8 独一真神 · 永恒预旨",'data-wsc-id="w2"',false);
      n += svgNode(640,22,255,80,COL.blue,"③ 创造、护理与行为之约","Q9–12 六日创造 · 特别护理",'data-wsc-id="w4"',false);
      n += svgNode(25,148,260,80,COL.rose,"④ 人的堕落与罪的后果","Q13–19 原罪本罪与愁苦",'data-wsc-id="w6"',false);
      n += svgNode(330,148,265,80,COL.indigo,"⑤ 恩典之约与基督中保","Q20–28 三重职分 · 降卑升高",'data-wsc-id="w8"',false);
      n += svgNode(640,148,255,80,COL.teal,"⑥ 圣灵实施与今生/来生益处","Q29–38 恩召称义收养成圣",'data-wsc-id="w10"',false);
      return '<svg class="t140-svg" viewBox="0 0 920 250" role="img" aria-label="威斯敏斯特小要理问答信仰篇流程图（Q1至38）">'+p+n+'</svg>';
    }
    // duty (Q39-107)
    let p = "";
    p += svgCurve(285,62, 330,62, COL.green);
    p += svgCurve(595,62, 640,62, COL.green);
    p += svgCurve(765,102, 160,148, COL.rose);
    p += svgCurve(285,188, 330,188, COL.amber);
    p += svgCurve(595,188, 640,188, COL.gold);
    let n = "";
    n += svgNode(25,22,260,80,COL.green,"① 本分总论与十诫序言","Q39–44 道德律与爱的总纲",'data-wsc-id="w13"',false);
    n += svgNode(330,22,265,80,COL.green,"② 爱神前四诫","Q45–62 对象·方式·圣名·主日",'data-wsc-id="w14"',false);
    n += svgNode(640,22,255,80,COL.green,"③ 爱人后六诫","Q63–81 权柄·生命·贞洁·诚实",'data-wsc-id="w18"',false);
    n += svgNode(25,148,260,80,COL.rose,"④ 违背律法与罪的刑罚","Q82–84 无人全守 · 当受忿怒",'data-wsc-id="w24"',false);
    n += svgNode(330,148,265,80,COL.amber,"⑤ 信心悔改与圣道圣礼","Q85–97 圣经 · 洗礼 · 圣餐",'data-wsc-id="w25"',false);
    n += svgNode(640,148,255,80,COL.gold,"⑥ 祷告与主祷文六祈求","Q98–107 序言 · 六求 · 颂赞",'data-wsc-id="w30"',false);
    return '<svg class="t140-svg" viewBox="0 0 920 250" role="img" aria-label="威斯敏斯特小要理问答责任篇流程图（Q39至107）">'+p+n+'</svg>';
  }

  /* ── Mount Heidelberg Interactive Mind Map ── */
  function mountHC(root){
    let view = "all";
    let activeLd = 1;

    function render(){
      const items = view === "all" ? HC_LDS : HC_LDS.filter(x => x.p === view);
      if(!items.some(x => x.ld === activeLd)) activeLd = items[0].ld;
      const cur = HC_LDS.find(x => x.ld === activeLd) || HC_LDS[0];

      const tabsHtml = [
        ["all","🌌 全景总览（52 主日）"],
        ["p1","😢 总纲与愁苦（LD1–4）"],
        ["p2","✝️ 救赎：信经·称义·圣礼（LD5–31）"],
        ["p3","🙏 感恩：十诫与主祷文（LD32–52）"]
      ].map(([k,lbl]) =>
        '<button type="button" class="t140-tab'+(view===k?" active":"")+'" data-hc-tab="'+k+'">'+lbl+'</button>'
      ).join("");

      const chipsHtml = items.map(it =>
        '<button type="button" class="t140-chip'+(it.ld===activeLd?" active":"")+'" style="--chip-c:'+it.c+'" data-hc-chip="'+it.ld+'">'
        + '<span class="t140-chip-k">主日 '+it.ld+' · '+it.q+'</span>'
        + '<span class="t140-chip-t">'+esc(it.t)+'</span></button>'
      ).join("");

      const branchesHtml = cur.b.map(([bh, blist]) =>
        '<div class="t140-branch"><div class="t140-bhead">◈ '+esc(bh)+'</div>'
        + '<ul class="t140-blist">'+blist.map(x => '<li>'+esc(x)+'</li>').join("")+'</ul></div>'
      ).join("");

      root.innerHTML =
        '<div class="t140-head">'
        + '<span class="t140-badge">🗺️ 交互动态思维导图 · 52 主日 / 129 问</span>'
        + '<div class="t140-tabs" role="tablist">'+tabsHtml+'</div></div>'
        + '<div class="t140-stage">'+buildHcSvg(view)+'</div>'
        + '<div class="t140-hint"><span>💡 点击上方导图节点或下方任一主日卡片，即刻展开该主日「主题—要点—概况」结构图谱，并可一键直达 1.1 原文。</span><span>当前视图：'+items.length+' 个主日</span></div>'
        + '<div class="t140-detail" style="--detail-c:'+cur.c+'">'
        +   '<div class="t140-dhead">'
        +     '<div><span class="t140-dtag">'+esc(cur.part)+' · 主日 '+cur.ld+'（'+cur.q+'）</span>'
        +     '<div class="t140-dtitle">'+esc(cur.t)+'</div></div>'
        +     '<a class="t140-djump" href="index.html#ld'+cur.ld+'">前往 1.1 原文第 '+cur.ld+' 主日 →</a>'
        +   '</div>'
        +   '<div class="t140-tree">'+branchesHtml+'</div>'
        + '</div>'
        + '<div class="t140-grid-label">📚 点击选择主日展开逻辑分支（共 '+items.length+' 个主日）：</div>'
        + '<div class="t140-chips">'+chipsHtml+'</div>';

      bind();
    }

    function bind(){
      root.querySelectorAll("[data-hc-tab]").forEach(b => b.addEventListener("click", () => { view = b.dataset.hcTab; render(); }));
      root.querySelectorAll("[data-hc-view]").forEach(el => {
        const fn = () => { view = el.getAttribute("data-hc-view"); render(); };
        el.addEventListener("click", fn);
        el.addEventListener("keydown", e => { if(e.key==="Enter"||e.key===" "){e.preventDefault();fn();} });
      });
      root.querySelectorAll("[data-hc-ld],[data-hc-chip]").forEach(el => {
        const fn = () => {
          const ld = parseInt(el.getAttribute("data-hc-ld") || el.getAttribute("data-hc-chip"), 10);
          if(ld){ activeLd = ld; render(); }
        };
        el.addEventListener("click", fn);
        el.addEventListener("keydown", e => { if(e.key==="Enter"||e.key===" "){e.preventDefault();fn();} });
      });
    }
    render();
  }

  /* ── Mount Westminster Shorter Catechism Interactive Mind Map ── */
  function mountWSC(root){
    let view = "all";
    let activeId = "w1";

    function render(){
      const items = view === "all" ? WSC_GROUPS : WSC_GROUPS.filter(x => x.p === view);
      if(!items.some(x => x.id === activeId)) activeId = items[0].id;
      const cur = WSC_GROUPS.find(x => x.id === activeId) || WSC_GROUPS[0];

      const tabsHtml = [
        ["all","🌌 全景总览（107 问 · 31 组）"],
        ["faith","📖 信仰篇（Q1–38：神·堕落·基督·救恩）"],
        ["duty","⚖️ 责任篇（Q39–107：十诫·蒙恩之道·主祷文）"]
      ].map(([k,lbl]) =>
        '<button type="button" class="t140-tab'+(view===k?" active":"")+'" data-wsc-tab="'+k+'">'+lbl+'</button>'
      ).join("");

      const chipsHtml = items.map(it =>
        '<button type="button" class="t140-chip'+(it.id===activeId?" active":"")+'" style="--chip-c:'+it.c+'" data-wsc-chip="'+it.id+'">'
        + '<span class="t140-chip-k">'+it.q+'</span>'
        + '<span class="t140-chip-t">'+esc(it.t)+'</span></button>'
      ).join("");

      const branchesHtml = cur.b.map(([bh, blist]) =>
        '<div class="t140-branch"><div class="t140-bhead">◈ '+esc(bh)+'</div>'
        + '<ul class="t140-blist">'+blist.map(x => '<li>'+esc(x)+'</li>').join("")+'</ul></div>'
      ).join("");

      root.innerHTML =
        '<div class="t140-head">'
        + '<span class="t140-badge">🧭 交互动态思维导图 · 107 问 / 31 专题单元</span>'
        + '<div class="t140-tabs" role="tablist">'+tabsHtml+'</div></div>'
        + '<div class="t140-stage">'+buildWscSvg(view)+'</div>'
        + '<div class="t140-hint"><span>💡 点击上方导图节点或下方任一问答单元，即刻展开「问—主题—概况」逻辑树，并与海德堡要理问答双向对照。</span><span>当前视图：'+items.length+' 组</span></div>'
        + '<div class="t140-detail" style="--detail-c:'+cur.c+'">'
        +   '<div class="t140-dhead">'
        +     '<div><span class="t140-dtag">'+esc(cur.part)+' · '+cur.q+'</span>'
        +     '<div class="t140-dtitle">'+esc(cur.t)+'</div></div>'
        +     '<a class="t140-djump" href="'+cur.xref+'">'+esc(cur.xlbl)+' →</a>'
        +   '</div>'
        +   '<div class="t140-tree">'+branchesHtml+'</div>'
        + '</div>'
        + '<div class="t140-grid-label">📚 点击选择问答单元展开逻辑分支（共 '+items.length+' 组）：</div>'
        + '<div class="t140-chips">'+chipsHtml+'</div>';

      bind();
    }

    function bind(){
      root.querySelectorAll("[data-wsc-tab]").forEach(b => b.addEventListener("click", () => { view = b.dataset.wscTab; render(); }));
      root.querySelectorAll("[data-wsc-view]").forEach(el => {
        const fn = () => { view = el.getAttribute("data-wsc-view"); render(); };
        el.addEventListener("click", fn);
        el.addEventListener("keydown", e => { if(e.key==="Enter"||e.key===" "){e.preventDefault();fn();} });
      });
      root.querySelectorAll("[data-wsc-id],[data-wsc-chip]").forEach(el => {
        const fn = () => {
          const id = el.getAttribute("data-wsc-id") || el.getAttribute("data-wsc-chip");
          if(id){ activeId = id; render(); }
        };
        el.addEventListener("click", fn);
        el.addEventListener("keydown", e => { if(e.key==="Enter"||e.key===" "){e.preventDefault();fn();} });
      });
    }
    render();
  }

  function init(){
    const hcEl = document.getElementById("t140-hc-app");
    if(hcEl) mountHC(hcEl);
    const wscEl = document.getElementById("t140-wsc-app");
    if(wscEl) mountWSC(wscEl);
  }
  if(document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();

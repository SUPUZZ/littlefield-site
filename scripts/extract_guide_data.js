// 从 SUPUZZ-Garden 游戏源码提取图鉴权威数据（三语名称/描述/造价/分类）。
// 用法：node scripts/extract_guide_data.js [游戏源码目录]
// 输出：scripts/guide_data.json —— gen_guide_pages.py 的唯一数据源。
// 绝不手抄数值：直接从 core.js / planning.js 的运行时导出读取。
const path = require('path');
const GAME = process.argv[2] || '/Users/owant/Web/SUPUZZ-Garden/little-field';
const OUT = path.join(__dirname, 'guide_data.json');

process.chdir(GAME);
require(path.join(GAME, 'i18n.js'));
const core = require(path.join(GAME, 'core.js'));
const P = core.PLANNING;
const LF = require(path.join(GAME, 'locales/zh-CN.js')); // 仅为确保 bundle 载入
require(path.join(GAME, 'locales/en.js'));
require(path.join(GAME, 'locales/ja.js'));

const codes = { zh: 'zh-CN', en: 'en', ja: 'ja' };
const bundles = globalThis.LF_LOCALES;
const map = (key) => {
  const out = {};
  for (const [c, code] of Object.entries(codes)) {
    out[c] = (bundles[code] && bundles[code][key]) || '';
  }
  return out;
};

// 描述词条可能不存在，返回空串时标注，便于人工检查。
function pick(keyGroup) {
  return map(keyGroup);
}

const items = [];
const seen = new Set();
function add(key, category, names, descs, cost, extra = {}) {
  // 1.97 起风车/菜摊/水井同时出现在 EXTRAS 和 BUILDINGS，按 key 去重只保留一项。
  if (seen.has(key)) return;
  seen.add(key);
  items.push({ key, category, name: names, desc: descs, cost, ...extra });
}

// 1) 作物：CROPS 里 name 是默认语言词条文本，需要用 key 反查三语。
// core.js 把 name 直接存成词条值（LF_T('core.0xx')），所以按已知 key 映射。
const cropKeys = { carrot: 'core.093', wheat: 'core.079', cabbage: 'core.095', pumpkin: 'core.094' };
for (const [key, c] of Object.entries(core.CROPS)) {
  add(key, 'crops', map(cropKeys[key]), { zh: '', en: '', ja: '' }, c.cost, {
    price: c.price, duration: c.duration,
  });
}

// 2) 菜田 / 树木 / 装饰 / 宠物 / 铁轨：来自 planning.EXTRAS
// EXTRAS 的 name/description 是 LF_T 结果（默认语言文本），我们改用 key 映射。
// 用 name 文本在 zh bundle 里反查 key，再取三语。
const zhBundle = bundles['zh-CN'];
const reverse = (text) => {
  for (const [k, v] of Object.entries(zhBundle)) if (v === text) return k;
  return null;
};
for (const [key, def] of Object.entries(P.EXTRAS)) {
  // 恐龙蛋的名称与描述由模板拼出（"{0}蛋" / "{0} egg" / "{0}の卵"），
  // 不能按中文全文反查词条，否则英文/日文页面会回退成中文。
  if (P.isDinoEgg(key)) {
    const species = P.DINO_EGGS[key], names = {}, descs = {};
    for (const [c, code] of Object.entries(codes)) {
      const bundle = bundles[code] || zhBundle;
      const base = bundle['planning.' + species] ?? zhBundle['planning.' + species];
      names[c] = (bundle['planning.dinoEggName'] ?? zhBundle['planning.dinoEggName']).replace('{0}', base);
      descs[c] = (bundle['planning.dinoEggDescription'] ?? zhBundle['planning.dinoEggDescription'])
        .replace('{0}', P.DINO_HATCH_REWARD).replace('{1}', P.DINO_HATCH_SECONDS);
    }
    add(key, def.category, names, descs, def.cost, { tier: def.tier, w: def.w, d: def.d, nameKey: 'planning.dinoEggName', descKey: 'planning.dinoEggDescription' });
    continue;
  }
  const nk = reverse(def.name);
  const dk = reverse(def.description);
  const names = nk ? map(nk) : { zh: def.name, en: def.name, ja: def.name };
  const descs = dk ? map(dk) : { zh: def.description, en: def.description, ja: def.description };
  add(key, def.category, names, descs, def.cost, { tier: def.tier, w: def.w, d: def.d, nameKey: nk, descKey: dk });
}

// 3) 建筑：core.BUILDINGS，同样按名称文本反查 key
// tier 来自 evolution 的高级建筑表；cottage/barn/well 与渔场建筑为 tier 0/专属。
const E = require(path.join(GAME, 'evolution.js'));
for (const [key, def] of Object.entries(core.BUILDINGS)) {
  const nk = reverse(def.name);
  const dk = reverse(def.description);
  const names = nk ? map(nk) : { zh: def.name, en: def.name, ja: def.name };
  const descs = dk ? map(dk) : { zh: def.description, en: def.description, ja: def.description };
  const adv = E.ADVANCED_BUILDINGS[key];
  let tier = adv ? adv.tier : 0;
  if (key === 'boathouse' || key === 'fishmarket') tier = 'fishery';
  add(key, 'buildings', names, descs, def.cost, { tier, nameKey: nk, descKey: dk });
}

const data = {
  source: 'SUPUZZ-Garden/little-field core.js + planning.js',
  extractedAt: new Date().toISOString().slice(0, 10),
  categories: ['crops', 'fields', 'buildings', 'trees', 'decor', 'pets', 'rails'],
  items,
};

require('fs').writeFileSync(OUT, JSON.stringify(data, null, 2), 'utf8');
console.log('导出', items.length, '项 ->', OUT);
const byCat = {};
for (const it of items) byCat[it.category] = (byCat[it.category] || 0) + 1;
console.log('分类统计:', JSON.stringify(byCat));
const missingName = items.filter(i => !i.name.zh || !i.name.en || !i.name.ja);
if (missingName.length) console.log('缺名称:', missingName.map(i => i.key).join(', '));
const missingDesc = items.filter(i => !i.desc.zh || !i.desc.en || !i.desc.ja);
if (missingDesc.length) console.log('缺描述:', missingDesc.map(i => i.key + '(' + (i.descKey||'-') + ')').join(', '));

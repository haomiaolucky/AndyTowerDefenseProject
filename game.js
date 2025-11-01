// Tower Defense Game Core

// DOM elements
const startScreen = document.getElementById('start-screen');
const diffButtons = document.querySelectorAll('.diff-btn');
const crateButtons = document.querySelectorAll('.crate-btn');
const gameScreen = document.getElementById('game-screen');
const crateBasicScreen = document.getElementById('crate-basic-screen');
const crateAdvancedScreen = document.getElementById('crate-advanced-screen');
const crateEliteScreen = document.getElementById('crate-elite-screen');
const inventoryScreen = document.getElementById('inventory-screen');
const unitsCountEl = document.getElementById('unitsCount');
const getUnitsBtn = document.getElementById('getUnitsBtn');
const lastUnitEl = document.getElementById('lastUnit');
const unitLogEl = document.getElementById('unitLog');
const inventoryBtn = document.getElementById('inventoryBtn');
const inventoryListEl = document.getElementById('inventoryList');
const backButtons = document.querySelectorAll('.backBtn');
const hud = document.getElementById('hud');
const diffLabel = document.getElementById('diffLabel');
const livesDisplay = document.getElementById('livesDisplay');
const moneyDisplay = document.getElementById('moneyDisplay');
const menuBtn = document.getElementById('menuBtn');
const sidebar = document.getElementById('sidebar');
const overlay = document.getElementById('overlay');
const endTitle = document.getElementById('endTitle');
const playAgainBtn = document.getElementById('playAgainBtn');
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const getUnits10Btn = document.getElementById('getUnits10Btn');
const getUnits100Btn = document.getElementById('getUnits100Btn');
const advOpenBtn = document.getElementById('advOpenBtn');
const advOpen10Btn = document.getElementById('advOpen10Btn');
const advOpen100Btn = document.getElementById('advOpen100Btn');
const eliteOpen10Btn = document.getElementById('eliteOpen10Btn');
const startWaveBtn = document.getElementById('startWaveBtn');
const speed1Btn = document.getElementById('speed1Btn');
const speed2Btn = document.getElementById('speed2Btn');
const speed3Btn = document.getElementById('speed3Btn');
const skipWaveBtn = document.getElementById('skipWaveBtn');

const W = canvas.width;
const H = canvas.height;

// Game state
let units = 0;
let difficulty = null;
let lives = 0;
let money = 0;
let wave = 0;
let enemies = [];
let towers = [];
let projectiles = [];
let placingTowerType = null;
let running = false;
let lastTime = 0;
let spawnTimer = 0;
let waveInProgress = false;
let nextEnemyId = 1;
let bossSpawnedThisWave = false;
let waveElapsed = 0;
let waveTimeLimit = 30;
const rewardedWaves = new Set();
let speedFactor = 1;
let spawnsComplete = false;
let currentWaveSize = 0;
let simTime = 0; // simulation time in ms (scaled by speedFactor)
let bees = []; // Array to store bee entities
let nextBeeId = 1;

/* Finalize a wave only after:
   - waveInProgress still true
   - all planned spawns dispatched (or spawn phase timed out) => spawnsComplete
   - no enemies remain on the field
   Then grant reward and possibly auto-start next wave. */
function finalizeIfReady() {
  if (!waveInProgress) return;
  if (!spawnsComplete) return;
  if (enemies.length > 0) return;
  waveInProgress = false;
  grantWaveReward(wave);
  updateWaveButton();
  checkAutoStartNextWave();
}

function grantWaveReward(w) {
  if (rewardedWaves.has(w)) return;
  const reward = 100 + (w - 1) * 25;
  money += reward;
  rewardedWaves.add(w);
  updateHUD();
}

// Difficulty configuration (paths swapped per user: shorter = harder)
const DIFFICULTIES = {
  easy: {
    lives: 30,
    money: 150,
    enemyHPBase: 50,
    enemySpeed: 55,
    spawnInterval: 1400,
    waves: 20,
    path: [ // longest path for easy
      { x: 0, y: 100 },
      { x: 120, y: 100 },
      { x: 120, y: 560 },
      { x: 280, y: 560 },
      { x: 280, y: 60 },
      { x: 480, y: 60 },
      { x: 480, y: 560 },
      { x: 650, y: 560 },
      { x: 650, y: 100 },
      { x: 820, y: 100 },
      { x: 820, y: 450 },
      { x: 900, y: 450 }
    ]
  },
  medium: {
    lives: 25,
    money: 130,
    enemyHPBase: 100,
    enemySpeed: 65,
    spawnInterval: 1100,
    waves: 30,
    path: [
      { x: 0, y: 200 },
      { x: 150, y: 200 },
      { x: 150, y: 520 },
      { x: 350, y: 520 },
      { x: 350, y: 80 },
      { x: 620, y: 80 },
      { x: 620, y: 420 },
      { x: 760, y: 420 },
      { x: 760, y: 250 },
      { x: 900, y: 250 }
    ]
  },
  hard: {
    lives: 20,
    money: 120,
    enemyHPBase: 150,
    enemySpeed: 75,
    spawnInterval: 900,
    waves: 40,
    path: [ // shortest path for hard
      { x: 0, y: 300 },
      { x: 180, y: 300 },
      { x: 180, y: 120 },
      { x: 400, y: 120 },
      { x: 400, y: 480 },
      { x: 700, y: 480 },
      { x: 700, y: 250 },
      { x: 900, y: 250 }
    ]
  },
  insane: {
    lives: 15,
    money: 100,
    enemyHPBase: 250,
    enemySpeed: 85,
    spawnInterval: 700,
    waves: 50,
    path: [
      { x: 0, y: 150 },
      { x: 200, y: 150 },
      { x: 200, y: 450 },
      { x: 500, y: 450 },
      { x: 500, y: 100 },
      { x: 750, y: 100 },
      { x: 750, y: 350 },
      { x: 900, y: 350 }
    ]
  },
  impossible: {
    lives: 10,
    money: 80,
    enemyHPBase: 400,
    enemySpeed: 95,
    spawnInterval: 500,
    waves: 60,
    path: [
      { x: 0, y: 250 },
      { x: 300, y: 250 },
      { x: 300, y: 400 },
      { x: 600, y: 400 },
      { x: 600, y: 150 },
      { x: 900, y: 150 }
    ]
  }
};

/* Enemy type definitions */
const ENEMY_TYPES = {
  cockroach: { hp: 1.0, speed: 1.6, color: '#c68c53', radius: 10 },
  grasshopper: { hp: 1.6, speed: 1.0, color: '#64c258', radius: 14 },
  ladybug: { hp: 3.5, speed: 0.6, color: '#d94141', radius: 16 },
  rat: { hp: 18.0, speed: 0.9, color: '#888888', radius: 24, boss: true }
};

// Basic crate probability table
const BASIC_CRATE_TABLE = [
  { name: 'tomato', chance: 30, rarity: 'common' },
  { name: 'cactus', chance: 25, rarity: 'common' },
  { name: 'bamboo', chance: 19.9, rarity: 'uncommon' },
  { name: 'money tree', chance: 10, rarity: 'uncommon' },
  { name: 'carrot', chance: 10, rarity: 'uncommon' },
  { name: 'blueberry', chance: 5, rarity: 'rare' },
  { name: 'watermelon', chance: 1, rarity: 'epic' },
  { name: 'sunflower', chance: 1, rarity: 'epic' },
  { name: 'lazer plant', chance: 1, rarity: 'epic' },
  { name: 'Bloodvine', chance: 0.1, rarity: 'godly' }
];
const BASIC_CRATE_TOTAL = BASIC_CRATE_TABLE.reduce((a, b) => a + b.chance, 0);

// Advanced crate probability table
const ADVANCED_CRATE_TABLE = [
  { name: 'pomegranate', chance: 30, rarity: 'common' },
  { name: 'rose trap', chance: 20, rarity: 'uncommon' },
  { name: 'pumpkin', chance: 20, rarity: 'uncommon' },
  { name: 'venus fly trap', chance: 13, rarity: 'uncommon' },
  { name: 'durian', chance: 10, rarity: 'uncommon' },
  { name: 'daisy', chance: 5, rarity: 'rare' },
  { name: 'potshade', chance: 1, rarity: 'epic' },
  { name: 'garden mirror', chance: 0.85, rarity: 'epic' },
  { name: 'lucky clover', chance: 0.1, rarity: 'godly' },
  { name: 'beehive', chance: 0.05, rarity: 'godly' }
];
const ADVANCED_CRATE_TOTAL = ADVANCED_CRATE_TABLE.reduce((a, b) => a + b.chance, 0);

// Unit stats (price, damage, rate/sec, range; special flags)
const UNIT_STATS = {
  'tomato': { price: 100, damage: 20, rate: 1, range: 15 },
  'cactus': { price: 125, damage: 7, rate: 3, range: 17 },
  'bamboo': { price: 175, damage: 10, rate: 1, range: 25, aoe: true },
  'money tree': { price: 400, income: 20 },
  'carrot': { price: 250, damage: 3, rate: 20, range: 10 },
  'blueberry': { price: 400, damage: 60, rate: 1, range: 15 },
  'watermelon': { price: 2000, damage: 5, rate: 50, range: 20 },
  'sunflower': { price: 2500, damage: 250, rate: 1, range: 30 },
  'lazer plant': { price: 3000, damage: 6, rate: 100, range: 25 },
  'Bloodvine': { price: 10000, damage: 50, rate: 50, range: 25 },
  // Advanced crate units
  'pomegranate': { price: 200, damage: 50, rate: 1, range: 15 },
  'rose trap': { price: 500, damage: 2500, rate: 0, range: 0, trap: 'single', pathPlace: true },
  'pumpkin': { price: 500, damage: 150, rate: 1, range: 15 },
  'venus fly trap': { price: 1000, damage: 500, rate: 1/3, range: 3, trap: 'multi', pathPlace: true },
  'durian': { price: 500, damage: 4, rate: 10, range: 15, aoe: true },
  'daisy': { price: 500, damage: 10, rate: 1, range: 15, damageAmp: 5 },
  'potshade': { price: 2000, damage: 150, rate: 1, range: 15, slow: 15 },
  'garden mirror': { price: 2500, damage: 0, rate: 1, range: 30, mimic: true },
  'lucky clover': { price: 5000, damage: 0, rate: 0, range: 30, luck: true },
  'beehive': { price: 12500, damage: 500, rate: 4, range: 999, summon: 'bee' }
};

// Placement limits
const PLACEMENT_LIMITS = {
  'tomato': 10,
  'cactus': 7,
  'bamboo': 10,
  'money tree': 6,
  'carrot': 8,
  'blueberry': 6,
  'watermelon': 8,
  'sunflower': 5,
  'lazer plant': 3,
  'Bloodvine': 5,
  // Advanced crate limits
  'pomegranate': 10,
  'rose trap': 999, // unlimited (disappears after use)
  'pumpkin': 10,
  'venus fly trap': 5,
  'durian': 10,
  'daisy': 5,
  'potshade': 5,
  'garden mirror': 3,
  'lucky clover': 15,
  'beehive': 3
};
let placedCounts = {};

// Selected units (player picks 5 in inventory)
const selectedUnits = new Set();
const MAX_SELECTION = 5;

// Rarity order for sorting inventory (higher priority first)
const RARITY_ORDER = {
  godly: 0,
  epic: 1,
  rare: 2,
  uncommon: 3,
  common: 4
};

// Towers definition dynamically built from selection
let TOWER_TYPES = {}; // will be filled after selection

const RANGE_SCALE = 8; // scale small ranges to gameplay space
const PROJECTILE_SPEED = 1400; // lowered to reduce tunneling / pass-through

function buildTowerTypesFromSelection() {
  TOWER_TYPES = {};
  placedCounts = {};
  for (const name of selectedUnits) {
    const stats = UNIT_STATS[name];
    if (!stats) continue;
    placedCounts[name] = 0;
    if (stats.income) {
      // income tower (no attack)
      TOWER_TYPES[name] = {
        cost: stats.price,
        range: 0,
        damage: 0,
        fireDelay: 1000, // unused
        income: stats.income
      };
    } else {
      TOWER_TYPES[name] = {
        cost: stats.price,
        range: stats.range * RANGE_SCALE,
        damage: stats.damage,
        fireDelay: 1000 / Math.max(0.0001, stats.rate),
        splashRadius: stats.aoe ? 50 : 0,
        aoe: !!stats.aoe
      };
    }
  }
}

// Replace sidebar tower buttons with selected units
function renderSelectedTowerButtons() {
  if (!sidebar) return;
  sidebar.innerHTML = '<h3>Towers</h3>';
  for (const name of selectedUnits) {
    const stats = UNIT_STATS[name];
    const limit = PLACEMENT_LIMITS[name] ?? '?';
    const rarity = BASIC_CRATE_TABLE.find(e => e.name === name)?.rarity;
    const btn = document.createElement('button');
    btn.className = 'tower-btn rarity-' + rarity;
    btn.dataset.type = name;
    const statsText = stats.income
      ? `${name} (${stats.price}) $${stats.income}/s Limit ${limit}`
      : `${name} (${stats.price}) D${stats.damage} R${stats.range} Rt${stats.rate}/s Limit ${limit}` + (stats.aoe ? ' AOE' : '');
    btn.textContent = statsText;
    btn.addEventListener('click', () => {
      const type = btn.dataset.type;
      if (!TOWER_TYPES[type]) return;
      if (placingTowerType === type) {
        placingTowerType = null;
        btn.classList.remove('selected');
      } else {
        placingTowerType = type;
        sidebar.querySelectorAll('.tower-btn').forEach(b => b.classList.remove('selected'));
        btn.classList.add('selected');
      }
    });
    sidebar.appendChild(btn);
  }
  const p = document.createElement('p');
  p.textContent = 'Click a tower button, then click map (not path) to place.';
  sidebar.appendChild(p);
}

// Crate rolling
function rollBasicCrate() {
  let r = Math.random() * BASIC_CRATE_TOTAL;
  for (const entry of BASIC_CRATE_TABLE) {
    if (r < entry.chance) return entry;
    r -= entry.chance;
  }
  return BASIC_CRATE_TABLE[BASIC_CRATE_TABLE.length - 1];
}

function rollBasicCrateMultiple(n){
  const arr = [];
  for (let i=0;i<n;i++){
    arr.push(rollBasicCrate());
  }
  return arr;
}

function rollAdvancedCrate() {
  let r = Math.random() * ADVANCED_CRATE_TOTAL;
  for (const entry of ADVANCED_CRATE_TABLE) {
    if (r < entry.chance) return entry;
    r -= entry.chance;
  }
  return ADVANCED_CRATE_TABLE[ADVANCED_CRATE_TABLE.length - 1];
}

function rollAdvancedCrateMultiple(n){
  const arr = [];
  for (let i=0;i<n;i++){
    arr.push(rollAdvancedCrate());
  }
  return arr;
}

// Utility
function formatMoney(v) { return Math.floor(v); }
function updateHUD() {
  livesDisplay.textContent = lives;
  moneyDisplay.textContent = formatMoney(money);
  diffLabel.textContent = difficulty || '';
}
function updateUnitsDisplay() {
  if (unitsCountEl) unitsCountEl.textContent = units;
}

function updateWaveButton() {
  if (!startWaveBtn) return;
  if (!difficulty || !running) {
    startWaveBtn.disabled = true;
    startWaveBtn.textContent = 'Start Wave';
    if (skipWaveBtn) { skipWaveBtn.disabled = true; skipWaveBtn.style.display = 'none'; }
    return;
  }
  if (wave >= DIFFICULTIES[difficulty].waves) {
    startWaveBtn.disabled = true;
    startWaveBtn.textContent = 'All Waves Done';
    if (skipWaveBtn) { skipWaveBtn.disabled = true; }
    return;
  }
  const canStart = !waveInProgress; // allow next wave even if enemies/enemies from prior waves remain
  startWaveBtn.disabled = !canStart;
  if (waveInProgress) {
    const remain = Math.max(0, Math.ceil(waveTimeLimit - waveElapsed));
    startWaveBtn.textContent = `Wave ${wave} (${remain}s)`;
    if (skipWaveBtn) {
      skipWaveBtn.style.display = 'inline-block';
      if (waveElapsed >= 20) {
        skipWaveBtn.disabled = false;
        skipWaveBtn.textContent = 'Skip';
      } else {
        skipWaveBtn.disabled = true;
        skipWaveBtn.textContent = `Skip (${Math.max(0, Math.ceil(20 - waveElapsed))}s)`;
      }
    }
  } else {
    startWaveBtn.textContent = `Start Wave ${wave + 1}`;
    if (skipWaveBtn) {
      skipWaveBtn.disabled = true;
      skipWaveBtn.textContent = 'Skip';
    }
  }
}

function checkAutoStartNextWave() {
  if (!running) return;
  if (!difficulty) return;
  if (waveInProgress) return; // only after a wave has formally ended
  if (enemies.length > 0) return;
  // Not beyond final wave
  if (wave >= DIFFICULTIES[difficulty].waves) return;
  // Start next wave automatically
  startNextWave();
}

/* Inventory (unique units collected) */
const inventorySet = new Set();

function formatUnitStats(name, s) {
  if (!s) return name;
  if (s.income) {
    return `${name} - ${s.price}c | Income $${s.income}/s`;
  }
  return `${name} - ${s.price}c | Dmg ${s.damage} | Rate ${s.rate}/s | Rng ${s.range}` + (s.aoe ? ' AOE' : '');
}

function refreshInventory() {
  if (!inventoryListEl) return;
  inventoryListEl.innerHTML = '';
  const sorted = Array.from(inventorySet).sort((a, b) => {
    const ra = BASIC_CRATE_TABLE.find(e => e.name === a)?.rarity || ADVANCED_CRATE_TABLE.find(e => e.name === a)?.rarity;
    const rb = BASIC_CRATE_TABLE.find(e => e.name === b)?.rarity || ADVANCED_CRATE_TABLE.find(e => e.name === b)?.rarity;
    const oa = RARITY_ORDER[ra] ?? 999;
    const ob = RARITY_ORDER[rb] ?? 999;
    if (oa !== ob) return oa - ob;
    return a.localeCompare(b);
  });
  for (const name of sorted) {
    const entry = BASIC_CRATE_TABLE.find(e => e.name === name) || ADVANCED_CRATE_TABLE.find(e => e.name === name);
    const stats = UNIT_STATS[name];
    const li = document.createElement('li');
    if (entry) li.className = 'rarity-' + entry.rarity;
    li.dataset.unitName = name;

    const cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.className = 'inv-equip';
    cb.value = name;
    cb.checked = selectedUnits.has(name);
    // Disable unchecked boxes if limit reached
    if (!cb.checked && selectedUnits.size >= MAX_SELECTION) {
      cb.disabled = true;
    }

    const span = document.createElement('span');
    span.textContent = formatUnitStats(name, stats);

    li.appendChild(cb);
    li.appendChild(span);

    inventoryListEl.appendChild(li);
  }
  updateSelectionStatus();
}

function updateSelectionStatus() {
  // Ensure a status element exists
  let statusEl = inventoryScreen.querySelector('#selectionStatus');
  if (!statusEl) {
    statusEl = document.createElement('p');
    statusEl.id = 'selectionStatus';
    statusEl.style.fontSize = '12px';
    statusEl.style.opacity = '0.8';
    inventoryScreen.appendChild(statusEl);
  }
  statusEl.textContent = `Selected ${selectedUnits.size} / ${MAX_SELECTION} (click to toggle)`;
}

// Path rendering
const PATH_WIDTH = 56;
function drawPath() {
  const path = DIFFICULTIES[difficulty].path;
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  ctx.strokeStyle = '#4f3d1a';
  ctx.lineWidth = PATH_WIDTH;
  ctx.beginPath();
  ctx.moveTo(path[0].x, path[0].y);
  for (let i = 1; i < path.length; i++) ctx.lineTo(path[i].x, path[i].y);
  ctx.stroke();
  ctx.strokeStyle = '#6b5528';
  ctx.lineWidth = PATH_WIDTH - 24;
  ctx.beginPath();
  ctx.moveTo(path[0].x, path[0].y);
  for (let i = 1; i < path.length; i++) ctx.lineTo(path[i].x, path[i].y);
  ctx.stroke();
}

function pointSegmentDistance(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const l2 = dx * dx + dy * dy;
  if (l2 === 0) return Math.hypot(px - ax, py - ay);
  let t = ((px - ax) * dx + (py - ay) * dy) / l2;
  t = Math.max(0, Math.min(1, t));
  const cx = ax + t * dx;
  const cy = ay + t * dy;
  return Math.hypot(px - cx, py - cy);
}

function pointNearPath(px, py, margin) {
  const path = DIFFICULTIES[difficulty].path;
  for (let i = 0; i < path.length - 1; i++) {
    const a = path[i], b = path[i + 1];
    if (pointSegmentDistance(px, py, a.x, a.y, b.x, b.y) <= (PATH_WIDTH / 2 + margin)) return true;
  }
  return false;
}

// Enemies
function spawnEnemy(forceType) {
  const config = DIFFICULTIES[difficulty];
  const difficultyScale = (difficulty === 'easy') ? 1.0 : (difficulty === 'medium') ? 1.4 : 1.9;
  // Adjusted scaling: wave 1 => scale 1.0 (easier start), then ramp
  const hpScale = (1 + (wave - 1) * 0.35) * difficultyScale;
  let type = forceType;
  if (!type) {
    const r = Math.random();
    if (r < 0.5) type = 'cockroach';
    else if (r < 0.85) type = 'grasshopper';
    else type = 'ladybug';
  }
  const tdef = ENEMY_TYPES[type] || ENEMY_TYPES.grasshopper;
  const hp = config.enemyHPBase * hpScale * tdef.hp;
  enemies.push({
    id: nextEnemyId++,
    x: config.path[0].x,
    y: config.path[0].y,
    hp,
    maxHp: hp,
    speed: config.enemySpeed * tdef.speed,
    segment: 0,
    slowUntil: 0,
    type,
    radius: tdef.radius || 14
  });
}

function updateEnemies(dt) {
  const path = DIFFICULTIES[difficulty].path;
  for (let e of enemies) {
    while (e.segment < path.length - 1) {
      const a = path[e.segment], b = path[e.segment + 1];
      const dx = b.x - a.x, dy = b.y - a.y;
      const segLen = Math.hypot(dx, dy);
      if (segLen < 1) { e.segment++; continue; }
      const speed = e.speed * (e.slowUntil > performance.now() ? 0.5 : 1);
      const move = speed * dt;
      const dirx = dx / segLen, diry = dy / segLen;
      const distToEnd = Math.hypot(b.x - e.x, b.y - e.y);
      if (move >= distToEnd) {
        e.x = b.x; e.y = b.y; e.segment++;
      } else {
        e.x += dirx * move;
        e.y += diry * move;
        break;
      }
    }
  }
  enemies = enemies.filter(e => {
    if (e.segment >= path.length - 1) {
      lives--;
      if (lives <= 0) endGame(false);
      return false;
    }
    return true;
  });
  if (enemies.length === 0) { finalizeIfReady(); }
}

// Towers
function placeTower(x, y, type) {
  const tdef = TOWER_TYPES[type];
  if (!tdef) return;
  if (money < tdef.cost) return;
  // placement limits
  if (PLACEMENT_LIMITS[type] !== undefined) {
    if (placedCounts[type] >= PLACEMENT_LIMITS[type]) return;
  }
  if (pointNearPath(x, y, 8)) return;
  for (const t of towers) {
    if (Math.hypot(t.x - x, t.y - y) < 36) return;
  }
  const tower = {
    x, y, type,
    nextFire: 0,
    created: performance.now()
  };
  
  // Special handling for beehive - spawn 3 bees
  if (type === 'beehive') {
    tower.bees = [];
    for (let i = 0; i < 3; i++) {
      const angle = (i * Math.PI * 2) / 3; // Spread bees in circle
      const bee = {
        id: nextBeeId++,
        x: x + Math.cos(angle) * 30,
        y: y + Math.sin(angle) * 30,
        homeX: x,
        homeY: y,
        targetId: null,
        nextFire: 0,
        hoverTarget: null,
        mode: 'patrol' // patrol, attack, returning
      };
      bees.push(bee);
      tower.bees.push(bee.id);
    }
  }
  
  towers.push(tower);
  placedCounts[type] = (placedCounts[type] || 0) + 1;
  money -= tdef.cost;
  updateHUD();
}

function towerFireLogic() {
  const now = simTime;
  for (const t of towers) {
    const def = TOWER_TYPES[t.type];
    if (!def) continue;
    if (def.income) continue; // income tower does not fire
    if (now < t.nextFire) continue;
    let target = null;
    let furthestSegment = -1;
    for (const e of enemies) {
      const d = Math.hypot(e.x - t.x, e.y - t.y);
      if (d <= def.range) {
        if (e.segment > furthestSegment) {
          furthestSegment = e.segment;
          target = e;
        }
      }
    }
    if (!target) continue;
    t.nextFire = now + def.fireDelay;
    if (def.aoe) {
      // AOE projectile (instant)
      projectiles.push({
        x: t.x,
        y: t.y,
        tx: target.x,
        ty: target.y,
        vx: 0,
        vy: 0,
        speed: 0,
        damage: def.damage,
        type: 'aoe',
        splash: def.splashRadius,
        created: now
      });
    } else {
      const dx = target.x - t.x;
      const dy = target.y - t.y;
      const dist = Math.hypot(dx, dy);
      const speed = PROJECTILE_SPEED;
      const vx = (dx / dist) * speed;
      const vy = (dy / dist) * speed;
      projectiles.push({
        x: t.x,
        y: t.y,
        prevX: t.x,
        prevY: t.y,
        vx,
        vy,
        speed,
        damage: def.damage,
        targetId: target.id,
        type: t.type
      });
    }
  }
}

// Income towers
function applyIncome(dt) {
  for (const t of towers) {
    const def = TOWER_TYPES[t.type];
    if (def && def.income) {
      money += def.income * dt;
    }
  }
}

// Projectiles
function updateProjectiles(dt) {
  // Helper for segment-circle intersection
  function segmentCircleHit(x1, y1, x2, y2, cx, cy, r) {
    const dx = x2 - x1;
    const dy = y2 - y1;
    const fx = x1 - cx;
    const fy = y1 - cy;
    const a = dx * dx + dy * dy;
    const b = 2 * (fx * dx + fy * dy);
    const c = fx * fx + fy * fy - r * r;
    let disc = b * b - 4 * a * c;
    if (disc < 0) return false;
    disc = Math.sqrt(disc);
    const t1 = (-b - disc) / (2 * a);
    const t2 = (-b + disc) / (2 * a);
    return (t1 >= 0 && t1 <= 1) || (t2 >= 0 && t2 <= 1);
  }

  function damageEnemy(e, dmg) {
    e.hp -= dmg;
    if (e.hp <= 0) {
      money += 10;
      updateHUD();
      enemies = enemies.filter(en => en.id !== e.id);
      if (enemies.length === 0) {
        finalizeIfReady();
        if (wave >= DIFFICULTIES[difficulty].waves && !waveInProgress) endGame(true);
      }
    }
  }

  projectiles = projectiles.filter(p => {
    if (p.type === 'aoe') {
      applyAOE(p.x, p.y, p.damage, p.splash);
      return false;
    }
    // Store previous position
    if (p.prevX === undefined) { p.prevX = p.x; p.prevY = p.y; }
    const startX = p.x;
    const startY = p.y;
    p.prevX = startX;
    p.prevY = startY;

    p.x += p.vx * dt;
    p.y += p.vy * dt;

    const target = enemies.find(e => e.id === p.targetId);
    if (!target) return false;

    const hitRadius = (target.radius || 14) + 6; // slightly generous hitbox
    // Direct distance check at new position
    let dNow = Math.hypot(target.x - p.x, target.y - p.y);
    let hit = dNow <= hitRadius;

    // If not direct hit, check if path between prev and new intersects target circle (anti-tunneling)
    if (!hit && segmentCircleHit(startX, startY, p.x, p.y, target.x, target.y, hitRadius)) {
      hit = true;
    }

    if (hit) {
      damageEnemy(target, p.damage);
      return false;
    }

    if (p.x < -50 || p.y < -50 || p.x > W + 50 || p.y > H + 50) return false;
    return true;
  });
}

function applyAOE(x, y, damage, radius) {
  for (const e of enemies) {
    const d = Math.hypot(e.x - x, e.y - y);
    if (d <= radius) {
      e.hp -= damage;
      if (e.hp <= 0) {
        money += 10;
        updateHUD();
      }
    }
  }
  enemies = enemies.filter(e => e.hp > 0);
  if (enemies.length === 0) {
    finalizeIfReady();
    if (wave >= DIFFICULTIES[difficulty].waves && !waveInProgress) endGame(true);
  }
}

// Waves & spawning
function startNextWave() {
  wave++;
  if (wave > DIFFICULTIES[difficulty].waves) {
    updateWaveButton();
    return;
  }
  waveInProgress = true;
  spawnsComplete = false;
  spawnTimer = 0;
  bossSpawnedThisWave = false;
  waveElapsed = 0;
  waveTimeLimit = (wave % 10 === 0) ? 45 : 30;
  if (!window._waveSpawned) window._waveSpawned = {};
  window._waveSpawned[wave] = 0;

  // Expanded wave size: base + growth, milestone surges (every 5 waves +20, boss waves ensure >=50)
  const base = (difficulty === 'easy') ? 10 : (difficulty === 'medium') ? 14 : 18;
  const growthMult = (difficulty === 'easy') ? 1.5 : (difficulty === 'medium') ? 2.0 : 2.5;
  currentWaveSize = base + Math.floor(wave * growthMult);
  if (wave % 5 === 0) currentWaveSize += 20;          // surge every 5th wave
  if (wave % 10 === 0) currentWaveSize = Math.max(currentWaveSize, 50); // boss milestone minimum
  if (wave % 10 === 0) currentWaveSize++; // extra slot for boss enemy

  // Immediate first spawn
  if (wave % 10 === 0) {
    spawnEnemy('rat');
    bossSpawnedThisWave = true;
  } else {
    spawnEnemy();
  }
  window._waveSpawned[wave] = 1;
  if (startWaveBtn) startWaveBtn.disabled = true;
  updateWaveButton();
}

function updateSpawning(dt) {
  if (!waveInProgress) return;
  waveElapsed += dt;

  // Timeout: stop spawning; treat as spawn complete and finalize when cleared
  if (waveElapsed >= waveTimeLimit) {
    spawnsComplete = true;
    finalizeIfReady();
    return;
  }

  const config = DIFFICULTIES[difficulty];
  spawnTimer += dt;
  const interval = config.spawnInterval
    * Math.max(0.25, 1 - wave * 0.02)               // stronger ramp down
    * (currentWaveSize > 40 ? 0.6 : 1);             // faster dispatch for very large waves
  if (!window._waveSpawned) window._waveSpawned = {};
  if (!window._waveSpawned[wave]) window._waveSpawned[wave] = 0;

  if (!spawnsComplete && spawnTimer >= interval) {
    spawnTimer = 0;
    if (!bossSpawnedThisWave && wave % 10 === 0 && window._waveSpawned[wave] === 0) {
      spawnEnemy('rat');
      bossSpawnedThisWave = true;
    } else {
      spawnEnemy();
    }
    window._waveSpawned[wave]++;
    if (window._waveSpawned[wave] >= currentWaveSize) {
      spawnsComplete = true;
      finalizeIfReady(); // may immediately end if field already clear
    }
  }
}

// Rendering
function drawEnemies() {
  for (const e of enemies) {
    const pct = e.hp / e.maxHp;
    const tdef = ENEMY_TYPES[e.type] || {};
    const radius = e.radius || 14;
    ctx.fillStyle = tdef.color || '#58d657';
    ctx.beginPath();
    ctx.arc(e.x, e.y, radius, 0, Math.PI * 2);
    ctx.fill();
    if (tdef.boss) {
      ctx.strokeStyle = '#ffd700';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(e.x, e.y, radius + 4, 0, Math.PI * 2);
      ctx.stroke();
    }
    const barW = Math.max(32, radius * 2 + 4);
    ctx.fillStyle = '#222';
    ctx.fillRect(e.x - barW / 2, e.y - radius - 12, barW, 5);
    ctx.fillStyle = pct < 0.3 ? '#ff4545' : (pct < 0.6 ? '#ffcc45' : '#48d860');
    ctx.fillRect(e.x - barW / 2, e.y - radius - 12, barW * pct, 5);
    // HP numeric overlay
    const hpText = `${Math.ceil(e.hp)}/${Math.ceil(e.maxHp)}`;
    ctx.font = '10px system-ui';
    ctx.textAlign = 'center';
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 3;
    ctx.strokeText(hpText, e.x, e.y - radius - 15);
    ctx.fillStyle = '#fff';
    ctx.fillText(hpText, e.x, e.y - radius - 15);
    ctx.textAlign = 'start';
  }
}

function drawTowers() {
  for (const t of towers) {
    const def = TOWER_TYPES[t.type];
    if (!def) continue;
    if (def.range > 0) {
      ctx.strokeStyle = def.aoe ? '#ff7d3d' : '#ffc84d';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(t.x, t.y, def.range, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.fillStyle = def.income ? '#6bd65f' : (def.aoe ? '#ff5e18' : '#ffb228');
    ctx.beginPath();
    ctx.arc(t.x, t.y, 16, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawProjectiles() {
  for (const p of projectiles) {
    ctx.fillStyle = p.type === 'aoe' ? '#ff6e2a' : '#ffe284';
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.type === 'aoe' ? 18 : 6, 0, Math.PI * 2);
    ctx.fill();
    if (p.type === 'aoe') {
      ctx.strokeStyle = 'rgba(255,110,42,0.35)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(p.x, p.y, 50, 0, Math.PI * 2);
      ctx.stroke();
    }
  }
}

function drawWaveInfo() {
  ctx.fillStyle = '#e2e2e2';
  ctx.font = '14px system-ui';
  ctx.fillText(`Wave: ${Math.min(wave, DIFFICULTIES[difficulty].waves)} / ${DIFFICULTIES[difficulty].waves}`, 14, 22);
  ctx.fillText(`Money: ${formatMoney(money)}`, 14, 40);
}

// Bee AI and Combat System
function updateBees(dt) {
  const BEE_SPEED = 120;
  const BEE_RANGE = 100;
  const BEE_DAMAGE = 150;
  const BEE_FIRE_RATE = 2; // shots per second
  
  bees.forEach(bee => {
    // Find closest enemy
    let closestEnemy = null;
    let closestDist = Infinity;
    
    enemies.forEach(enemy => {
      const dist = Math.hypot(enemy.x - bee.x, enemy.y - bee.y);
      if (dist < closestDist && dist <= BEE_RANGE) {
        closestDist = dist;
        closestEnemy = enemy;
      }
    });
    
    if (closestEnemy) {
      // Attack mode - move toward enemy and hover near it
      bee.mode = 'attack';
      bee.hoverTarget = closestEnemy.id;
      
      // Move toward enemy but maintain some distance for hovering
      const targetDist = 40; // hover distance
      const dx = closestEnemy.x - bee.x;
      const dy = closestEnemy.y - bee.y;
      const dist = Math.hypot(dx, dy);
      
      if (dist > targetDist) {
        const moveSpeed = BEE_SPEED * dt;
        bee.x += (dx / dist) * moveSpeed;
        bee.y += (dy / dist) * moveSpeed;
      } else {
        // Hover around the enemy in a small circle
        const time = simTime * 0.003;
        const hoverRadius = 35;
        const angle = time + bee.id * 0.5; // Different phase for each bee
        bee.x = closestEnemy.x + Math.cos(angle) * hoverRadius;
        bee.y = closestEnemy.y + Math.sin(angle) * hoverRadius;
      }
      
      // Fire at enemy
      if (simTime >= bee.nextFire) {
        bee.nextFire = simTime + (1000 / BEE_FIRE_RATE);
        // Create bee projectile
        const dx = closestEnemy.x - bee.x;
        const dy = closestEnemy.y - bee.y;
        const dist = Math.hypot(dx, dy);
        const speed = PROJECTILE_SPEED * 0.8; // Slightly slower bee bullets
        projectiles.push({
          x: bee.x,
          y: bee.y,
          prevX: bee.x,
          prevY: bee.y,
          vx: (dx / dist) * speed,
          vy: (dy / dist) * speed,
          speed,
          damage: BEE_DAMAGE,
          targetId: closestEnemy.id,
          type: 'bee',
          fromBee: true
        });
      }
    } else {
      // Patrol mode - return to home position
      bee.mode = 'patrol';
      const dx = bee.homeX - bee.x;
      const dy = bee.homeY - bee.y;
      const dist = Math.hypot(dx, dy);
      
      if (dist > 5) {
        const moveSpeed = BEE_SPEED * dt;
        bee.x += (dx / dist) * moveSpeed;
        bee.y += (dy / dist) * moveSpeed;
      } else {
        // Patrol around home in a small circle
        const time = simTime * 0.002;
        const patrolRadius = 25;
        const angle = time + bee.id * 1.2;
        bee.x = bee.homeX + Math.cos(angle) * patrolRadius;
        bee.y = bee.homeY + Math.sin(angle) * patrolRadius;
      }
    }
  });
}

function drawBees() {
  bees.forEach(bee => {
    // Draw bee body (yellow circle)
    ctx.fillStyle = '#FFD700';
    ctx.beginPath();
    ctx.arc(bee.x, bee.y, 4, 0, Math.PI * 2);
    ctx.fill();
    
    // Draw bee stripes (black)
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(bee.x, bee.y, 4, 0, Math.PI * 2);
    ctx.stroke();
    
    // Draw wings (white, semi-transparent)
    ctx.fillStyle = 'rgba(255, 255, 255, 0.6)';
    ctx.beginPath();
    ctx.ellipse(bee.x - 3, bee.y - 2, 2, 1, -0.3, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(bee.x + 3, bee.y - 2, 2, 1, 0.3, 0, Math.PI * 2);
    ctx.fill();
  });
}

// Main loop
function loop(timestamp) {
  if (!running) return;
  const dt = ((timestamp - lastTime) / 1000) * speedFactor;
  lastTime = timestamp;
  simTime += dt * 1000;

  updateSpawning(dt);
  updateEnemies(dt);
  updateBees(dt);
  towerFireLogic();
  applyIncome(dt);
  updateProjectiles(dt);
  updateWaveButton();

  ctx.clearRect(0, 0, W, H);
  drawPath();
  drawEnemies();
  drawTowers();
  drawBees();
  drawProjectiles();
  drawWaveInfo();

  requestAnimationFrame(loop);
}

// Game control
function startGame(diff) {
  if (selectedUnits.size !== MAX_SELECTION) {
    alert(`Select exactly ${MAX_SELECTION} plants in Inventory before starting a match.`);
    return;
  }
  difficulty = diff;
  const config = DIFFICULTIES[diff];
  lives = config.lives;
  money = config.money;
  wave = 0;
  enemies = [];
  towers = [];
  projectiles = [];
  bees = []; // Clear bees when starting new game
  placingTowerType = null;
  waveInProgress = false;
  window._waveSpawned = {};
  buildTowerTypesFromSelection();
  renderSelectedTowerButtons();
  startScreen.classList.add('hidden');
  gameScreen.classList.remove('hidden');
  overlay.classList.add('hidden');
  endTitle.textContent = '';
  running = true;
  updateHUD();
  lastTime = performance.now();
  simTime = 0;
  updateWaveButton();
  requestAnimationFrame(loop);
}

function endGame(won) {
  running = false;
  overlay.classList.remove('hidden');
  endTitle.textContent = won ? 'Victory!' : 'Defeat';
}

function returnToMenu() {
  running = false;
  gameScreen.classList.add('hidden');
  crateBasicScreen.classList.add('hidden');
  crateAdvancedScreen.classList.add('hidden');
  crateEliteScreen.classList.add('hidden');
  if (inventoryScreen) inventoryScreen.classList.add('hidden');
  overlay.classList.add('hidden');
  startScreen.classList.remove('hidden');
  placingTowerType = null;
}

// Events
diffButtons.forEach(btn => {
  btn.addEventListener('click', () => startGame(btn.dataset.diff));
});

// Start wave (allow even if enemies from previous waves remain)
if (startWaveBtn) {
  startWaveBtn.addEventListener('click', () => {
    if (!running || waveInProgress || !difficulty) return;
    if (wave >= DIFFICULTIES[difficulty].waves) return;
    startNextWave();
  });
}
// Skip wave (after 20s elapsed)
if (skipWaveBtn) {
  skipWaveBtn.addEventListener('click', () => {
    if (!running || !waveInProgress) return;
    if (waveElapsed < 20) return;
    waveInProgress = false;           // end current wave early
    grantWaveReward(wave);            // grant reward (if not already)
    updateWaveButton();
    if (wave < DIFFICULTIES[difficulty].waves) {
      startNextWave();                // auto-start next wave, keep existing enemies
    }
  });
}

// Speed controls
function setSpeed(f) {
  speedFactor = f;
  [speed1Btn, speed2Btn, speed3Btn].forEach(b => { if (b) b.classList.remove('active'); });
  if (f === 1 && speed1Btn) speed1Btn.classList.add('active');
  if (f === 2 && speed2Btn) speed2Btn.classList.add('active');
  if (f === 3 && speed3Btn) speed3Btn.classList.add('active');
}
if (speed1Btn) speed1Btn.addEventListener('click', () => setSpeed(1));
if (speed2Btn) speed2Btn.addEventListener('click', () => setSpeed(2));
if (speed3Btn) speed3Btn.addEventListener('click', () => setSpeed(3));

crateButtons.forEach(btn => {
  btn.addEventListener('click', () => {
    const crate = btn.dataset.crate;
    startScreen.classList.add('hidden');
    crateBasicScreen.classList.add('hidden');
    crateAdvancedScreen.classList.add('hidden');
    crateEliteScreen.classList.add('hidden');
    if (inventoryScreen) inventoryScreen.classList.add('hidden');
    if (crate === 'basic') crateBasicScreen.classList.remove('hidden');
    else if (crate === 'advanced') crateAdvancedScreen.classList.remove('hidden');
    else if (crate === 'elite') crateEliteScreen.classList.remove('hidden');
  });
});

if (inventoryBtn) {
  inventoryBtn.addEventListener('click', () => {
    startScreen.classList.add('hidden');
    crateBasicScreen.classList.add('hidden');
    crateAdvancedScreen.classList.add('hidden');
    crateEliteScreen.classList.add('hidden');
    inventoryScreen.classList.remove('hidden');
    refreshInventory();
  });
}

backButtons.forEach(b => {
  b.addEventListener('click', () => {
    crateBasicScreen.classList.add('hidden');
    crateAdvancedScreen.classList.add('hidden');
    crateEliteScreen.classList.add('hidden');
    if (inventoryScreen) inventoryScreen.classList.add('hidden');
    startScreen.classList.remove('hidden');
  });
});

// Inventory selection via checkbox
if (inventoryListEl) {
  inventoryListEl.addEventListener('change', e => {
    if (!(e.target instanceof HTMLInputElement)) return;
    if (!e.target.classList.contains('inv-equip')) return;
    const name = e.target.value;
    if (!inventorySet.has(name)) return;
    if (e.target.checked) {
      if (selectedUnits.size >= MAX_SELECTION) {
        e.target.checked = false;
        return;
      }
      selectedUnits.add(name);
    } else {
      selectedUnits.delete(name);
    }
    refreshInventory();
  });
}

if (getUnitsBtn) {
  getUnitsBtn.addEventListener('click', () => {
    const roll = rollBasicCrate();
    units += 1;
    updateUnitsDisplay();
    if (lastUnitEl) {
      lastUnitEl.className = 'rarity-' + roll.rarity;
      lastUnitEl.textContent = roll.name;
    }
    if (!inventorySet.has(roll.name)) {
      inventorySet.add(roll.name);
      refreshInventory();
    }
    if (unitLogEl) {
      const li = document.createElement('li');
      li.className = 'rarity-' + roll.rarity;
      li.textContent = roll.name;
      unitLogEl.prepend(li);
      while (unitLogEl.children.length > 25) unitLogEl.lastChild.remove();
    }
    if (roll.rarity === 'godly' || roll.rarity === 'exclusive') {
      const notifyArea = document.getElementById('notifyArea');
      if (notifyArea) {
        notifyArea.innerHTML = '';
        const toast = document.createElement('div');
        toast.className = 'crate-toast' + (roll.rarity === 'exclusive' ? ' exclusive' : '');
        toast.textContent = (roll.rarity === 'godly' ? 'GODLY FIND: ' : 'EXCLUSIVE FIND: ') + roll.name;
        notifyArea.appendChild(toast);
      }
    }
  });
}

if (getUnits10Btn){
  getUnits10Btn.addEventListener('click', () => {
    const rolls = rollBasicCrateMultiple(10);
    let rareHits = [];
    rolls.forEach(r => {
      units += 1;
      if (!inventorySet.has(r.name)) {
        inventorySet.add(r.name);
      }
      if (unitLogEl){
        const li = document.createElement('li');
        li.className = 'rarity-' + r.rarity;
        li.textContent = r.name;
        unitLogEl.prepend(li);
      }
      if (r.rarity === 'godly' || r.rarity === 'exclusive') rareHits.push(r);
    });
    // Trim log
    if (unitLogEl){
      while (unitLogEl.children.length > 25) unitLogEl.lastChild.remove();
    }
    updateUnitsDisplay();
    refreshInventory();
    const last = rolls[rolls.length -1];
    if (lastUnitEl){
      lastUnitEl.className = 'rarity-' + last.rarity;
      lastUnitEl.textContent = last.name;
    }
    if (rareHits.length){
      const notifyArea = document.getElementById('notifyArea');
      if (notifyArea){
        // Group hits by rarity
        const godlyHits = rareHits.filter(hit => hit.rarity === 'godly');
        const exclusiveHits = rareHits.filter(hit => hit.rarity === 'exclusive');
        
        // Create godly notifications
        godlyHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast godly';
          toast.textContent = 'GODLY FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px'; // Stack vertically
          toast.style.left = '50%';
          toast.style.transform = 'translateX(-50%)';
          notifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
        
        // Create exclusive notifications (offset to the right)
        exclusiveHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast exclusive';
          toast.textContent = 'EXCLUSIVE FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px';
          toast.style.left = 'calc(50% + 150px)'; // Offset to avoid overlap
          toast.style.transform = 'translateX(-50%)';
          notifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
      }
    }
  });
}

if (getUnits100Btn){
  getUnits100Btn.addEventListener('click', () => {
    const rolls = rollBasicCrateMultiple(100);
    let rareHits = [];
    rolls.forEach(r => {
      units += 1;
      if (!inventorySet.has(r.name)) {
        inventorySet.add(r.name);
      }
      if (unitLogEl){
        const li = document.createElement('li');
        li.className = 'rarity-' + r.rarity;
        li.textContent = r.name;
        unitLogEl.prepend(li);
      }
      if (r.rarity === 'godly' || r.rarity === 'exclusive') rareHits.push(r);
    });
    // Trim log
    if (unitLogEl){
      while (unitLogEl.children.length > 25) unitLogEl.lastChild.remove();
    }
    updateUnitsDisplay();
    refreshInventory();
    const last = rolls[rolls.length -1];
    if (lastUnitEl){
      lastUnitEl.className = 'rarity-' + last.rarity;
      lastUnitEl.textContent = last.name;
    }
    if (rareHits.length){
      const notifyArea = document.getElementById('notifyArea');
      if (notifyArea){
        // Group hits by rarity
        const godlyHits = rareHits.filter(hit => hit.rarity === 'godly');
        const exclusiveHits = rareHits.filter(hit => hit.rarity === 'exclusive');
        
        // Create godly notifications
        godlyHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast godly';
          toast.textContent = 'GODLY FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px'; // Stack vertically
          toast.style.left = '50%';
          toast.style.transform = 'translateX(-50%)';
          notifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
        
        // Create exclusive notifications (offset to the right)
        exclusiveHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast exclusive';
          toast.textContent = 'EXCLUSIVE FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px';
          toast.style.left = 'calc(50% + 150px)'; // Offset to avoid overlap
          toast.style.transform = 'translateX(-50%)';
          notifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
      }
    }
  });
}

// Advanced crate handlers
if (advOpenBtn) {
  advOpenBtn.addEventListener('click', () => {
    const roll = rollAdvancedCrate();
    units += 1;
    updateUnitsDisplay();
    const advLastUnitEl = document.getElementById('advLastUnit');
    if (advLastUnitEl) {
      advLastUnitEl.className = 'rarity-' + roll.rarity;
      advLastUnitEl.textContent = roll.name;
    }
    if (!inventorySet.has(roll.name)) {
      inventorySet.add(roll.name);
      refreshInventory();
    }
    const advUnitLogEl = document.getElementById('advUnitLog');
    if (advUnitLogEl) {
      const li = document.createElement('li');
      li.className = 'rarity-' + roll.rarity;
      li.textContent = roll.name;
      advUnitLogEl.prepend(li);
      while (advUnitLogEl.children.length > 25) advUnitLogEl.lastChild.remove();
    }
    if (roll.rarity === 'godly' || roll.rarity === 'epic') {
      const advNotifyArea = document.getElementById('advNotifyArea');
      if (advNotifyArea) {
        advNotifyArea.innerHTML = '';
        const toast = document.createElement('div');
        toast.className = 'crate-toast' + (roll.rarity === 'godly' ? ' godly' : ' epic');
        toast.textContent = (roll.rarity === 'godly' ? 'GODLY FIND: ' : 'EPIC FIND: ') + roll.name;
        advNotifyArea.appendChild(toast);
      }
    }
  });
}

if (advOpen10Btn){
  advOpen10Btn.addEventListener('click', () => {
    const rolls = rollAdvancedCrateMultiple(10);
    let rareHits = [];
    rolls.forEach(r => {
      units += 1;
      if (!inventorySet.has(r.name)) {
        inventorySet.add(r.name);
      }
      const advUnitLogEl = document.getElementById('advUnitLog');
      if (advUnitLogEl){
        const li = document.createElement('li');
        li.className = 'rarity-' + r.rarity;
        li.textContent = r.name;
        advUnitLogEl.prepend(li);
      }
      if (r.rarity === 'godly' || r.rarity === 'epic') rareHits.push(r);
    });
    // Trim log
    const advUnitLogEl = document.getElementById('advUnitLog');
    if (advUnitLogEl){
      while (advUnitLogEl.children.length > 25) advUnitLogEl.lastChild.remove();
    }
    updateUnitsDisplay();
    refreshInventory();
    const last = rolls[rolls.length -1];
    const advLastUnitEl = document.getElementById('advLastUnit');
    if (advLastUnitEl){
      advLastUnitEl.className = 'rarity-' + last.rarity;
      advLastUnitEl.textContent = last.name;
    }
    if (rareHits.length){
      const advNotifyArea = document.getElementById('advNotifyArea');
      if (advNotifyArea){
        // Group hits by rarity
        const godlyHits = rareHits.filter(hit => hit.rarity === 'godly');
        const epicHits = rareHits.filter(hit => hit.rarity === 'epic');
        
        // Create godly notifications
        godlyHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast godly';
          toast.textContent = 'GODLY FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px'; // Stack vertically
          toast.style.left = '50%';
          toast.style.transform = 'translateX(-50%)';
          advNotifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
        
        // Create epic notifications (offset to the right)
        epicHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast epic';
          toast.textContent = 'EPIC FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px';
          toast.style.left = 'calc(50% + 150px)'; // Offset to avoid overlap
          toast.style.transform = 'translateX(-50%)';
          advNotifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
      }
    }
  });
}

if (advOpen100Btn){
  advOpen100Btn.addEventListener('click', () => {
    const rolls = rollAdvancedCrateMultiple(100);
    let rareHits = [];
    rolls.forEach(r => {
      units += 1;
      if (!inventorySet.has(r.name)) {
        inventorySet.add(r.name);
      }
      const advUnitLogEl = document.getElementById('advUnitLog');
      if (advUnitLogEl){
        const li = document.createElement('li');
        li.className = 'rarity-' + r.rarity;
        li.textContent = r.name;
        advUnitLogEl.prepend(li);
      }
      if (r.rarity === 'godly' || r.rarity === 'epic') rareHits.push(r);
    });
    // Trim log
    const advUnitLogEl = document.getElementById('advUnitLog');
    if (advUnitLogEl){
      while (advUnitLogEl.children.length > 25) advUnitLogEl.lastChild.remove();
    }
    updateUnitsDisplay();
    refreshInventory();
    const last = rolls[rolls.length -1];
    const advLastUnitEl = document.getElementById('advLastUnit');
    if (advLastUnitEl){
      advLastUnitEl.className = 'rarity-' + last.rarity;
      advLastUnitEl.textContent = last.name;
    }
    if (rareHits.length){
      const advNotifyArea = document.getElementById('advNotifyArea');
      if (advNotifyArea){
        // Group hits by rarity
        const godlyHits = rareHits.filter(hit => hit.rarity === 'godly');
        const epicHits = rareHits.filter(hit => hit.rarity === 'epic');
        
        // Create godly notifications
        godlyHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast godly';
          toast.textContent = 'GODLY FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px'; // Stack vertically
          toast.style.left = '50%';
          toast.style.transform = 'translateX(-50%)';
          advNotifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
        
        // Create epic notifications (offset to the right)
        epicHits.forEach((hit, index) => {
          const toast = document.createElement('div');
          toast.className = 'crate-toast epic';
          toast.textContent = 'EPIC FIND: ' + hit.name;
          toast.style.top = (index * 40) + 'px';
          toast.style.left = 'calc(50% + 150px)'; // Offset to avoid overlap
          toast.style.transform = 'translateX(-50%)';
          advNotifyArea.appendChild(toast);
          
          // Remove after animation
          setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
          }, 3200);
        });
      }
    }
  });
}

// Elite still uses basic for now
if (eliteOpen10Btn){
  eliteOpen10Btn.addEventListener('click', () => {
    const rolls = rollBasicCrateMultiple(10);
    let rare = [];
    rolls.forEach(r => {
      units += 1;
      if (!inventorySet.has(r.name)) inventorySet.add(r.name);
      if (r.rarity === 'godly' || r.rarity === 'exclusive') rare.push(r.name);
    });
    updateUnitsDisplay();
    refreshInventory();
    if (rare.length){
      alert('Rare pulls: ' + rare.join(', '));
    }
  });
}

menuBtn.addEventListener('click', returnToMenu);
playAgainBtn.addEventListener('click', () => { if (difficulty) startGame(difficulty); });

canvas.addEventListener('click', e => {
  if (!placingTowerType || !running) return;
  const rect = canvas.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;
  placeTower(x, y, placingTowerType);
});

// Right-click (context menu) to sell tower for half cost
canvas.addEventListener('contextmenu', e => {
  if (!running) return;
  e.preventDefault();
  const rect = canvas.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;
  // Find topmost tower under cursor
  for (let i = towers.length - 1; i >= 0; i--) {
    const t = towers[i];
    if (Math.hypot(t.x - x, t.y - y) <= 18) {
      const def = TOWER_TYPES[t.type];
      if (def) {
        const refund = Math.floor(def.cost * 0.5);
        money += refund;
        placedCounts[t.type] = Math.max(0, (placedCounts[t.type] || 0) - 1);
        updateHUD();
      }
      towers.splice(i, 1);
      break;
    }
  }
});

window.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    placingTowerType = null;
    // remove selection highlight
    sidebar.querySelectorAll('.tower-btn').forEach(b => b.classList.remove('selected'));
  }
});

// Initial state
updateHUD();

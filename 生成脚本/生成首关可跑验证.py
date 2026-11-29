# -*- coding: utf-8 -*-
"""
生成《首关可跑验证.html》
首关完整路线、碰撞格点、图集、机关和音频索引打包进可直接打开的试玩页。
数据全部内联，不依赖本地 http 服务（file:// 下 fetch 会被拦）。
"""
import json
import os
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "首关关卡", "首关可跑验证.html")

SCENES = {
    "01-实验舱苏醒": "实验舱",
    "02-实验室安全教学": "实验室",
    "03B-医院出口街道中景": "医院外街",
    "03C-废街与商场入口": "商场外",
    "04-商场补给与员工通道": "商场",
    "05-商场机房恢复供电": "机房",
    "06-地铁检修门与第三声": "检修通道",
    "07-藻类站台撤离": "地铁站台",
    "08A-安全区空椅": "安全区",
}

# 01 器械台上的三份可读档案（坐标落在桌面上，玩家站在桌边按 E 触发）
NOTES = {
    "01-实验舱苏醒": [
        dict(x=516, y=414, at=[452, 397], tag="ACC-001",
             title="受试者档案 · 001",
             voice="05_echo", sub="零零一，代号回声。这名字不是我取的。", dur=6.7,
             voice2="06_six", sub2="第六次……那我前五次，走到哪儿了？", dur2=6.7,
             lines=["编号：001　　投放代号：回声",
                    "登记年龄 24，第 4 次体检结果 19。",
                    "本页记录截止第 6 次投放。",
                    "备注：受试者在第 3 次投放中，",
                    "自行念出了未录入的实验口令。"]),
        dict(x=516, y=456, at=[452, 465], tag="PROTO-07",
             title="循环协议 · 摘要",
             voice="07_three", sub="每次多走三步……谁在替我数？", dur=4.6,
             lines=["每次生命体征终止后，样本重置",
                    "至区域安全点。威胁还原，档案保留。",
                    "记忆清除率：98%。",
                    "残留 2% 会以肌肉记忆保留。",
                    "结论：001 每次都比上一次多走三步。"]),
        dict(x=646, y=467, at=[643, 548], tag="ANOMALY-03",
             title="异常记录 · 03",
             voice="08_door", sub="自己开的门。我不记得我会开门。", dur=4.6,
             lines=["时间：第 5 次投放　03:14",
                    "001 在无人引导下自行打开了走廊门。",
                    "监控于该时刻出现 12 秒空档。",
                    "评测员备注：非预期行为，",
                    "建议延长观察，暂不执行终止。"]),
    ],
    "04-商场补给与员工通道": [
        dict(x=1160, y=392, at=[1168, 493], tag="C1", title="货架背面的回钩箭头",
             lines=["回钩指向右侧的员工门。",
                    "沿货架后面绕行，可以避开正面的巡逻。"]),
    ],
    "05-商场机房恢复供电": [
        dict(x=1030, y=432, at=[1037, 501], tag="C2", title="被划掉的错误支路",
             lines=["线路图上写着：先隔离旧支路，再接通主供电，最后合上检修门。",
                    "旧支路的合闸位置被划掉了。"]),
    ],
    "06-地铁检修门与第三声": [
        dict(x=1260, y=342, at=[1260, 394], tag="C3", title="检修门内侧的刻字",
             lines=["「听见第三声，再走。」",
                    "没听清时，看闸机面板。三盏灯全部点亮时就能通过。"]),
    ],
    "07-藻类站台撤离": [
        dict(x=456, y=570, at=[450, 566], tag="GIFT", title="物资箱里的便签",
             lines=["「如果你也到了这里，先把身后的门关上。」",
                    "字的末尾，有一个熟悉的回钩。"]),
    ],
}

OBJECTS = {
    "02-实验室安全教学": [
        dict(id="pipe", x=464, y=565, label="拾取钢管"),
    ],
    "03B-医院出口街道中景": [
        dict(id="med", x=515, y=692, at=[572, 692], label="使用急救包"),
    ],
    "04-商场补给与员工通道": [
        dict(id="water", x=723, y=625, at=[729, 708], label="拿取瓶装水"),
        dict(id="food", x=981, y=626, at=[985, 721], label="拿取罐头"),
    ],
    "05-商场机房恢复供电": [
        dict(id="power", x=778, y=420, at=[786, 506], label="操作配电柜"),
    ],
    "08A-安全区空椅": [
        dict(id="finish", x=842, y=464, at=[844, 527], label="查看撤离记录"),
    ],
}

ENEMIES = {
    "02-实验室安全教学": [
        dict(x=820, y=595, patrol=95, speed=43, chase=0, hp=2),
    ],
    "03C-废街与商场入口": [
        dict(x=846, y=477, patrol=0, speed=0, chase=0, hp=4, kind="plant"),
    ],
    "04-商场补给与员工通道": [
        dict(x=468, y=555, patrol=100, speed=51, chase=140, hp=3),
        dict(x=1360, y=550, patrol=52, speed=57, chase=145, hp=3),
    ],
    "07-藻类站台撤离": [
        dict(x=813, y=507, patrol=80, speed=85, chase=215, hp=3, kind="beast"),
        dict(x=1250, y=498, patrol=68, speed=90, chase=195, hp=3, kind="beast"),
    ],
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HOLLOW</title>
<style>
  html,body{margin:0;height:100%;background:#0b0f0c;overflow:hidden}
  canvas{display:block;width:100vw;height:100vh;image-rendering:pixelated}
  #err{position:fixed;left:0;top:0;right:0;padding:12px;background:#5a1010;color:#ffd9d9;
       font:14px/1.5 Consolas,monospace;white-space:pre-wrap;display:none;z-index:9}
  #gate,#panel{position:fixed;inset:0;color:#dfe7d8;z-index:10;
               font-family:"Microsoft YaHei",sans-serif;box-sizing:border-box}
  #panel{display:flex;background:#030806c9;
        flex-direction:column;align-items:center;justify-content:center;gap:12px;z-index:10;
        padding:20px}
  #gate[hidden],#gate [hidden],#panel[hidden],button[hidden]{display:none}
  #panel.cut{background-size:cover;background-position:center}
  #err{z-index:12}
  #card{width:min(530px,100%);max-height:100%;box-sizing:border-box;overflow:auto;
        background:#101813;border:1px solid #55745d;padding:clamp(18px,5vw,34px)}
  #card h2{margin:0 0 18px;font-size:25px;color:#e9f2df}
  #card p{line-height:1.55;margin:0 0 8px}
  #actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
  #status{min-height:1.55em;color:#ffc48a;margin-top:12px}
  button{font:inherit;color:#d6f7db;background:#1b2a20;border:1px solid #739c7c;
         cursor:pointer;padding:9px 16px;text-align:left}
  button:hover,button:focus-visible{background:#304a36;outline:2px solid #a3e2ac;outline-offset:2px}
  button:disabled{opacity:.48;cursor:default}
  #gate{display:grid;place-items:center;overflow:auto;background:#0e1415}
  #cover-stage{position:relative;width:min(100%, calc(100vh * 1672 / 941));
               width:min(100%, calc(100dvh * 1672 / 941))}
  #cover-art{display:block;width:100%;height:auto;aspect-ratio:1672 / 941;color:#e4e8d7;background:#171c1c}
  #cover-menu{position:absolute;left:6%;top:45%;width:clamp(210px,26%,330px)}
  #gate-main,#gate-choice{display:grid;gap:9px}
  #cover-menu button{display:flex;justify-content:space-between;align-items:center;gap:10px;
                     width:100%;min-height:44px;padding:9px 14px;border-radius:2px;
                     color:#edf1e5;background:#151f1bea;border-color:#788773;font-weight:600}
  #cover-menu button:hover,#cover-menu button:focus-visible{background:#293b2c}
  #cover-menu #new{color:#162412;background:#cee591;border-color:#cee591}
  #cover-menu #new:hover,#cover-menu #new:focus-visible{background:#e0efa9}
  #cover-menu button span{font-size:12px;font-weight:400;color:#b6c7b3}
  #cover-menu #gate-back{width:max-content;min-height:38px;color:#c9d8c3}
  #ability-title,#save-status{margin:0;color:#edf1e5;font-size:14px;line-height:1.5}
  #save-status{margin-top:10px;color:#ccd9c5}
  #save-status:empty{display:none}
  @media (max-aspect-ratio: 4 / 3), (max-height: 450px){
    #gate{display:flex;flex-direction:column;align-items:center;justify-content:safe center}
    #cover-stage{width:min(100%,900px);flex:none}
    #cover-menu{position:relative;top:auto;left:auto;width:min(330px,calc(100% - 40px));
                margin:24px auto 32px}
  }
  #prologue{position:fixed;inset:0;display:grid;place-items:center;background:#000;z-index:11;
            font-family:"Microsoft YaHei",sans-serif}
  #prologue[hidden],#prologue [hidden]{display:none}
  #prologue-frame{position:relative;width:min(100vw, calc(100vh * 16 / 9));
                  width:min(100vw, calc(100dvh * 16 / 9));aspect-ratio:16 / 9}
  #prologue video,#prologue-still{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
  #prologue-trigger{position:absolute;left:58.44%;top:62.43%;width:13.6%;height:20.2%;
                    transform:translate(-50%,-50%);padding:0;border:0;border-radius:50%;
                    background:transparent}
  #prologue-trigger:hover,#prologue-trigger:focus-visible{background:#aaff9b19;
                    outline:2px solid #bdf7a9;outline-offset:-2px;box-shadow:0 0 20px #94ff8780}
  #prologue-trigger:active{background:#0a371e59}
  #prologue-hint{position:absolute;bottom:5%;left:50%;transform:translateX(-50%);
                 width:max-content;max-width:90%;margin:0;padding:6px 12px;color:#f1faed;
                 background:#0c1510bc;font-size:clamp(12px,1.5vw,18px);pointer-events:none}
  #prologue-recovery{position:absolute;inset:0;display:grid;place-content:center;text-align:center;
                     background:#090c0bea;color:#e9f2df;padding:20px}
  #prologue-recovery button{text-align:center}
</style>
</head>
<body>
<canvas id="cv"></canvas>
<div id="err"></div>
<main id="gate" aria-label="HOLLOW">
  <div id="cover-stage">
    <img id="cover-art" src="HOLLOW-封面.webp" alt="HOLLOW" width="1672" height="941" fetchpriority="high">
    <div id="cover-menu">
      <div id="gate-main">
        <button id="new" disabled>正在载入</button>
        <button id="continue" hidden>继续游戏</button>
      </div>
      <div id="gate-choice" hidden role="group" aria-labelledby="ability-title">
        <p id="ability-title">选择初始异能</p>
        <button data-ability="push">击退 <span>推开前方威胁</span></button>
        <button data-ability="dash">短距位移 <span>朝面向滑步</span></button>
        <button id="gate-back">返回</button>
      </div>
      <p id="save-status" role="status"></p>
    </div>
  </div>
</main>
<div id="prologue" hidden aria-label="开场剧情">
  <div id="prologue-frame">
    <video id="prologue-video" preload="none" playsinline src="序幕/开场剧情.mp4"></video>
    <img id="prologue-still" src="序幕/绿色按钮.png" alt="" hidden>
    <button id="prologue-trigger" aria-label="按下绿色按钮，开始游戏" hidden></button>
    <p id="prologue-hint" hidden>按下绿色按钮</p>
  </div>
  <div id="prologue-recovery" hidden>
    <p id="prologue-error" role="status"></p>
    <button id="prologue-retry">播放开场</button>
    <button id="prologue-back">返回标题</button>
  </div>
</div>
<div id="panel" hidden role="dialog" aria-modal="true" aria-labelledby="panel-title">
  <div id="card">
    <h2 id="panel-title"></h2>
    <div id="panel-lines"></div>
    <p id="status" aria-live="polite"></p>
    <div id="actions"></div>
  </div>
</div>
<script>
const DATA = __DATA__;

window.onerror = (m, s, l, c) => {
  const e = document.getElementById('err');
  e.style.display = 'block';
  e.textContent += m + ' @' + s + ':' + l + ':' + c + '\n';
};

const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');
let VW = 0, VH = 0;
function resize() {
  VW = cv.width = window.innerWidth;
  VH = cv.height = window.innerHeight;
  ctx.imageSmoothingEnabled = false;
}
window.addEventListener('resize', resize); resize();

/* ---------------- 资源 ---------------- */
const IMG = {};
const PENDING = Object.create(null);
function loadImg(key, src) {
  if (IMG[key]) return Promise.resolve(IMG[key]);
  if (PENDING[key]) return PENDING[key];
  PENDING[key] = new Promise(res => {
    const im = new Image();
    im.decoding = 'async';
    im.onload = () => { IMG[key] = im; delete PENDING[key]; res(im); };
    im.onerror = () => { IMG[key] = null; delete PENDING[key]; res(null); };
    im.src = encodeURI(src);
  });
  return PENDING[key];
}
/* 场景底图按需加载：先进场景再补图，避免开场一次性吞下所有底图 */
function ensureBg(key) { return loadImg('bg_' + key, DATA.scenes[key].img); }

/* ---------------- 音频 ---------------- */
let audioOn = false;
const AUD = { sfx: {}, voice: {} };
let voiceEl = null, ambEl = null, gameAudio = null;
function mkAudio(src) { const a = new Audio(encodeURI(src)); a.preload = 'metadata'; return a; }

function sfx(name, vol) {
  if (!audioOn) return;
  const proto = AUD.sfx[name];
  if (!proto) return;
  const a = proto.cloneNode();
  a.volume = Math.max(0, Math.min(1, (vol === undefined ? 1 : vol)));
  const p = a.play();
  if (p && p.catch) p.catch(() => {});
}
function playVoice(id, vol) {
  if (!audioOn) return;
  const a = AUD.voice[id];
  if (!a) return;
  try { if (voiceEl) voiceEl.pause(); } catch (e) {}
  voiceEl = a;
  a.volume = vol === undefined ? 0.95 : vol;
  try { a.currentTime = 0; } catch (e) {}
  const p = a.play();
  if (p && p.catch) p.catch(() => {});
}
function stopVoice() {
  if (voiceEl) voiceEl.pause();
  voiceEl = null;
}

/* ---------------- 字幕与对白序列 ---------------- */
let sub = null;   // { who, text, dur, t }
function showSub(who, text, dur) { sub = { who: who || '', text: text || '', dur: dur || 3.2, t: 0 }; }
function clearSub() { sub = null; }

let seqQueue = [], seqTimer = null, seqBusy = false;
function playSeq(list) {
  clearTimeout(seqTimer); stopVoice(); seqQueue = list.slice(); seqBusy = true; nextSeq();
}
function nextSeq() {
  clearSub(); stopVoice();
  const it = seqQueue.shift();
  if (!it) {
    seqBusy = false;
    return;
  }
  if (it.sfx) sfx(it.sfx, it.vol);
  if (it.sub) showSub(it.who, it.sub, it.dur || 3.2);
  if (it.voice) playVoice(it.voice, 0.95);
  seqTimer = setTimeout(nextSeq, (it.dur || 3.2) * 1000);
}
function skipSeq() {
  clearTimeout(seqTimer); seqQueue = []; seqBusy = false; clearSub(); stopVoice();
}

function once(key, fn) { if (run.beats[key]) return; run.beats[key] = true; fn(); }

let keys = {};
let zoom = 1.2;
let debug = false;
const SPRITE_K = 3.2;

/* ---------------- 动画 ---------------- */
function makeAnim(atlas, name) { return { atlas, name, t: 0, i: 0, done: false }; }
function animFrames(a) { return a.atlas.animations[a.name].frames; }
function animLoop(a) { return a.atlas.animations[a.name].loop; }
function setAnim(a, name) {
  if (a.name === name && !a.done) return;
  if (!a.atlas.animations[name]) name = a.atlas.animations['down_idle'] ? 'down_idle' : Object.keys(a.atlas.animations)[0];
  a.name = name; a.t = 0; a.i = 0; a.done = false;
}
function updateAnim(a, dt) {
  if (a.done) return;
  const list = animFrames(a);
  const loop = animLoop(a);
  a.t += dt * 1000;
  let guard = 0;
  while (a.t >= a.atlas.frames[list[a.i]].durationMs && guard++ < 8) {
    a.t -= a.atlas.frames[list[a.i]].durationMs;
    a.i++;
    if (a.i >= list.length) {
      if (loop) a.i = 0;
      else { a.i = list.length - 1; a.done = true; break; }
    }
  }
}
function drawAnim(a, x, y, alpha) {
  const f = a.atlas.frames[animFrames(a)[a.i]];
  const pv = a.atlas.pivotPx;
  ctx.globalAlpha = alpha === undefined ? 1 : alpha;
  ctx.drawImage(IMG[a.atlas.key], f.x, f.y, f.w, f.h,
                Math.round(x - pv[0] * SPRITE_K), Math.round(y - pv[1] * SPRITE_K),
                f.w * SPRITE_K, f.h * SPRITE_K);
  ctx.globalAlpha = 1;
}

/* ---------------- 场景与碰撞 ---------------- */
let scene, sc;
const player = { x: 0, y: 0, dir: 'down', anim: null, hitDone: false, speed: 148,
                 hp: 3, maxHp: 3, inv: 0, flash: 0, state: 'play', dead: 0, abilityCd: 0 };
const feet = { w: 20, h: 16, top: 2 };      // 玩家脚部碰撞盒（世界像素）
const efeet = { w: 20, h: 14, top: 2 };     // 敌人脚部碰撞盒
let stepAcc = 0.30, stepAlt = 0;
const SAVE_KEY = 'sample001.chapter1.v1';
const ABILITIES = { push: '击退', dash: '短距位移' };
const DIRECTIONS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const gate = document.getElementById('gate');
const titleMenu = document.getElementById('gate-main');
const abilityMenu = document.getElementById('gate-choice');
const prologue = document.getElementById('prologue');
const prologueVideo = document.getElementById('prologue-video');
const prologueStill = document.getElementById('prologue-still');
const prologueTrigger = document.getElementById('prologue-trigger');
const prologueHint = document.getElementById('prologue-hint');
const prologueRecovery = document.getElementById('prologue-recovery');
const prologueRetry = document.getElementById('prologue-retry');
const panel = document.getElementById('panel');
const statusEl = document.getElementById('status');
let screen = 'title', modal = '', saveEnabled = true, testMode = false;
let saved = null, run = null, pendingAbility = null;
let powerStep = 0, powerRetry = 0, gateTime = 0, lastBeat = -1, gateRetry = 0;

function newRun(ability) {
  return { ability, loopNo: 1, items: [], notes: [], power: false, passedGate: false,
    complete: false, beats: {}, cleared: {}, deaths: [], powerWait: 0, triedPower: false };
}
function readSave() {
  try {
    const value = JSON.parse(localStorage.getItem(SAVE_KEY));
    if (value && Object.hasOwn(DATA.scenes, value.scene) && Number.isInteger(value.hp) &&
        value.hp >= 1 && value.hp <= player.maxHp && Object.hasOwn(ABILITIES, value.run?.ability) &&
        Number.isInteger(value.run.loopNo) && value.run.loopNo > 0 &&
        ['items', 'notes', 'deaths'].every(key => Array.isArray(value.run[key])) &&
        value.run.beats && value.run.cleared) return value;
  } catch (_) { saveEnabled = false; }
  return null;
}
function saveRun() {
  if (testMode) return;
  saved = { scene, hp: player.hp, run: JSON.parse(JSON.stringify(run)) };
  if (!saveEnabled) return;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(saved)); }
  catch (_) {
    saveEnabled = false;
    say('浏览器限制了本地存档，本次打开期间仍可继续。');
  }
}
function hasItem(id) { return run.items.includes(id); }

function openPanel(kind, title, lines, buttons) {
  modal = kind;
  keys = {};
  mapOpen = false;
  panel.hidden = false;
  document.getElementById('panel-title').textContent = title;
  document.getElementById('panel-lines').replaceChildren(...lines.map(line => {
    const p = document.createElement('p');
    p.textContent = line;
    return p;
  }));
  statusEl.textContent = '';
  const actions = document.getElementById('actions');
  actions.replaceChildren();
  for (const [label, action] of buttons) {
    const button = document.createElement('button');
    button.textContent = label;
    button.onclick = action;
    actions.append(button);
  }
  actions.firstElementChild?.focus();
}
function closePanel() {
  if (modal === 'note') { sfx('paper', 0.45); skipSeq(); }
  if (modal === 'power') powerStep = 0;
  modal = '';
  panel.hidden = true;
  panel.classList.remove('cut');
  keys = {};
}

function boxBlocked(x, y, w, h, top) {
  const hw = w / 2, y0 = y + top, y1 = y + top + h;
  return blockedAt(x - hw, y0) || blockedAt(x + hw, y0) ||
         blockedAt(x - hw, y1) || blockedAt(x + hw, y1) ||
         blockedAt(x, y1) || blockedAt(x, y0);
}
function feetBlocked(x, y) { return boxBlocked(x, y, feet.w, feet.h, feet.top); }

function loadScene(key, from = null) {
  sc = DATA.scenes[key];
  scene = key;
  ensureBg(key);
  const arrival = sc.exits.find(ex => ex.to === from)?.arrival || sc.spawn;
  [player.x, player.y] = arrival;
  player.dir = 'down';
  player.state = 'play';
  player.inv = 0; player.flash = 0;
  player.hitDone = false;
  player.anim = makeAnim(DATA.player, 'down_idle');
  setPlayerPose('idle');
  cam.x = player.x; cam.y = player.y;
  spawnEnemies();
  floats.length = 0;
  stepAcc = 0.3;
  gateTime = 0; lastBeat = -1; gateRetry = 0; powerStep = 0; powerRetry = 0;
  clampCam(true);
}

function tileAt(x, y) {
  if (x < 0 || y < 0 || x >= sc.size[0] || y >= sc.size[1]) return '1';
  const c = Math.floor(x / sc.cell), r = Math.floor(y / sc.cell);
  if (c < 0 || r < 0 || c >= sc.cols || r >= sc.rows) return '1';
  return sc.grid[r][c];
}
function blockedAt(x, y) { return tileAt(x, y) === '1'; }
function clearLine(x, y, tx, ty) {
  const count = Math.ceil(Math.hypot(tx - x, ty - y) / 8);
  for (let i = 1; i < count; i++) {
    if (blockedAt(x + (tx - x) * i / count, y + (ty - y) * i / count)) return false;
  }
  return true;
}
function inPlantFootprint(plant, x, y) {
  return Math.abs(x - plant.x) < 44 && Math.abs(y - plant.y) < 24;
}
function moveAxis(dx, dy, who) {
  const o = who || player;
  const plant = !who && enemies.find(e => e.kind === 'plant' && e.alive && !e.pushed);
  const steps = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) / 3));
  for (let i = 0; i < steps; i++) {
    const nx = o.x + dx / steps, ny = o.y + dy / steps;
    const bad = who ? boxBlocked(nx, ny, efeet.w, efeet.h, efeet.top) : feetBlocked(nx, ny);
    const plantBlock = plant && inPlantFootprint(plant, nx, ny);
    if (!bad && !plantBlock) { o.x = nx; o.y = ny; }
    else return false;
  }
  return true;
}

/* ---------------- 相机 ---------------- */
const cam = { x: 0, y: 0 };
function clampCam(snap) {
  const wv = VW / zoom, hv = VH / zoom;
  const tx = sc.size[0] <= wv ? sc.size[0] / 2 : player.x;
  const ty = sc.size[1] <= hv ? sc.size[1] / 2 : player.y;
  const cx = sc.size[0] <= wv ? 0 : Math.max(0, Math.min(sc.size[0] - wv, tx - wv / 2));
  const cy = sc.size[1] <= hv ? 0 : Math.max(0, Math.min(sc.size[1] - hv, ty - hv / 2));
  if (snap) { cam.x = cx; cam.y = cy; }
  else { cam.x += (cx - cam.x) * 0.22; cam.y += (cy - cam.y) * 0.22; }
}

/* ---------------- 敌人 ---------------- */
let enemies = [];

function spawnEnemies() {
  enemies = [];
  for (const [index, cfg] of sc.enemies.entries()) {
    if (run.cleared[scene]?.includes(index)) continue;
    const kind = cfg.kind || 'mutant';
    const e = {
      index, kind, x: cfg.x, y: cfg.y, dir: 'left',
      anim: makeAnim(DATA.enemies[kind], 'left_idle'),
      hp: cfg.hp, maxHp: cfg.hp, alive: true, fade: 1,
      patrol: cfg.patrol, speed: cfg.speed, chase: cfg.chase,
      homeX: cfg.x, homeY: cfg.y, x0: cfg.x - cfg.patrol, x1: cfg.x + cfg.patrol, patrolDir: -1,
      alert: false, atkCd: 0.45, flash: 0, kbx: 0, kby: 0, hitDone: false, pushed: 0
    };
    enemies.push(e);
  }
}

function drawHpBar(e) {
  if (!e.alive || e.hp >= e.maxHp) return;
  const w = 44, h = 5, x = e.x - w / 2, y = e.y - 62;
  ctx.fillStyle = 'rgba(0,0,0,0.65)'; ctx.fillRect(x - 1, y - 1, w + 2, h + 2);
  ctx.fillStyle = '#ff5a5a'; ctx.fillRect(x, y, w * (e.hp / e.maxHp), h);
}

function canHit(attacker, target, reach, width) {
  const dx = target.x - attacker.x, dy = target.y - attacker.y;
  const [fx, fy] = DIRECTIONS[attacker.dir];
  const forward = dx * fx + dy * fy;
  return forward >= -8 && forward <= reach && Math.abs(dx * fy - dy * fx) <= width &&
         clearLine(attacker.x, attacker.y + 5, target.x, target.y + 5);
}

function hitEnemies(reach, width, damage, knockback) {
  const [dx, dy] = DIRECTIONS[player.dir];
  for (const e of enemies) {
    if (!e.alive || !canHit(player, e, reach, width)) continue;
    e.hp -= damage; e.flash = 0.18;
    if (e.kind === 'plant') {
      if (knockback > 20) e.pushed = 6;
    } else {
      e.kbx = dx * knockback;
      e.kby = dy * knockback;
    }
    e.atkCd = Math.max(e.atkCd, 0.45);
    setAnim(e.anim, e.dir + '_idle');
    addFloat(e.x, e.y - 48, damage ? '-' + damage : '击退', '#ffe0a0');
    sfx('hit', 0.65);
    if (e.hp <= 0) {
      e.alive = false;
      (run.cleared[scene] ||= []).push(e.index);
      setAnim(e.anim, e.dir + '_death');
      addFloat(e.x, e.y - 54, '击倒', '#9dffb7');
      sfx('die', 0.45);
    }
  }
}

const floats = [];
function addFloat(x, y, text, color) { floats.push({ x, y, text, color: color || '#ffd9a0', t: 0, life: 0.9 }); }

/* ---------------- 输入 ---------------- */
const movement = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down',
                   KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right' };
let inputOrder = 0, mapOpen = false;
function controlsLocked() {
  return screen !== 'play' || modal || player.state !== 'play' || fade.dir !== 0;
}
window.addEventListener('keydown', e => {
  if (screen !== 'play') return;
  const key = e.code;
  if (modal) {
    if ((!e.repeat && key === 'Escape' && modal !== 'results') ||
        (!e.repeat && key === 'KeyE' && modal === 'note')) {
      e.preventDefault();
      closePanel();
    }
    return;
  }
  if (movement[key] || ['Space', 'Tab'].includes(key)) e.preventDefault();
  if (e.repeat) return;
  if (controlsLocked()) return;
  if (movement[key]) {
    keys[key] = ++inputOrder;
    if (!playerAttacking()) player.dir = movement[key];
  }
  if (key === 'KeyE' && !mapOpen) interact();
  if (key === 'Space' || key === 'KeyJ') startAttack();
  if (key === 'ShiftLeft' || key === 'ShiftRight') useAbility();
  if (key === 'KeyQ') openJournal();
  if (key === 'Escape') pauseGame();
  if (key === 'Tab') { keys = {}; mapOpen = !mapOpen; }
  if (key === 'F2') { e.preventDefault(); debug = !debug; }
  if (key === 'BracketLeft') zoom = Math.max(0.8, zoom - 0.2);
  if (key === 'BracketRight') zoom = Math.min(2.4, zoom + 0.2);
});
window.addEventListener('keyup', e => { delete keys[e.code]; });
window.addEventListener('blur', () => {
  keys = {};
  if (!controlsLocked() && !testMode) pauseGame();
});

function setPlayerPose(pose) {
  const armed = hasItem('pipe');
  const atlas = pose === 'death' || pose === 'attack' ? DATA.combat : armed ? DATA.pipe : DATA.player;
  if (player.anim.atlas !== atlas) player.anim = makeAnim(atlas, Object.keys(atlas.animations)[0]);
  let action = pose;
  if (pose === 'attack') action = armed ? 'pipe_swing' : 'punch';
  if (armed && (pose === 'idle' || pose === 'walk')) action = 'pipe_' + pose;
  setAnim(player.anim, player.dir + '_' + action);
}
function playerAttacking() {
  return /_(punch|pipe_swing)$/.test(player.anim.name) && !player.anim.done;
}

function startAttack() {
  if (controlsLocked() || mapOpen || playerAttacking()) return;
  setPlayerPose('attack');
  player.hitDone = false;
  sfx('attack', 0.55);
}
function useAbility() {
  if (controlsLocked() || mapOpen || playerAttacking() || player.abilityCd > 0) return;
  player.abilityCd = 3;
  if (run.ability === 'dash') {
    const [dx, dy] = DIRECTIONS[player.dir];
    moveAxis(dx * 110, dy * 110);
  } else {
    hitEnemies(116, 54, 0, 76);
  }
  sfx('attack', 0.65);
}

/* ---------------- 剧情 ---------------- */
function wakeUp() {
  fade = { a: 1, dir: -1, next: null };
  sfx('wake', 0.75);
  playSeq([
    { who: '系统', sub: '本次唤醒编号，零零一。', dur: 3.6, voice: '01_sys' },
    { who: '系统', sub: '外部空气毒性偏高。任务已下发：携带水与食物，前往地铁尽头安全区。',
      dur: 5.2, sfx: 'alert', vol: 0.4 }
  ]);
}

function updateBeats() {
  if (seqBusy || controlsLocked()) return;
  if (scene === '01-实验舱苏醒') {
    const dC = Math.hypot(player.x - 860, player.y - 470);
    if (dC < 250 && dC > 60) once('pillar', () => {
      playSeq([{ who: '001', sub: '头很沉。像睡了很久，久到骨头都记住了床的形状。', dur: 8.2, voice: '04_head' }]);
    });
  }
  if (scene === '02-实验室安全教学') {
    let near = 1e9;
    for (const e of enemies) if (e.alive) near = Math.min(near, Math.hypot(e.x - player.x, e.y - player.y));
    if (near < 240) once('02_go', () => {
      sfx('alert', 0.55);
      playSeq([{ who: '001', sub: '别挡路。我不想再重来一次。', dur: 4.2, voice: '09_go' }]);
    });
    const ex = sc.exits.find(exit => exit.to === DATA.sceneOrder[2]);
    if (!seqBusy && ex && Math.hypot(player.x - ex.x, player.y - ex.y) < 220) once('02_out', () => {
      playSeq([{ who: '001', sub: '广播说，地铁尽头。那就先走出去。', dur: 5.4, voice: '10_out' }]);
    });
  }
}

/* ---------------- 交互与任务 ---------------- */
let toast = '', toastT = 0;
function say(t) { toast = t; toastT = 3.2; }

function interaction() {
  let best = null, distance = Infinity;
  for (const target of sc.targets) {
    if (hasItem(target.id)) continue;
    const d = Math.hypot(player.x - target.x, player.y - target.y);
    if (d <= target.radius && d < distance &&
        clearLine(player.x, player.y + 5, target.x, target.y + 5)) {
      best = target; distance = d;
    }
  }
  return best;
}
function openNote(n) {
  if (!run.notes.includes(n.tag)) { run.notes.push(n.tag); saveRun(); }
  openPanel('note', n.title, n.lines, [['返回游戏', closePanel]]);
  sfx('paper', 0.7);
  if (n.voice) {
    const lines = [{ who: '001', sub: n.sub, dur: n.dur, voice: n.voice }];
    if (n.voice2) lines.push({ who: '001', sub: n.sub2, dur: n.dur2, voice: n.voice2 });
    playSeq(lines);
  }
}
function openJournal() {
  if (controlsLocked()) return;
  skipSeq();
  const entries = Object.values(DATA.scenes).flatMap(room => room.targets)
    .filter(target => run.notes.includes(target.tag));
  openPanel('journal', '档案', entries.length ? [] : ['走近标记后按 E，读过的线索会留在这里。'],
    [...entries.map(n => [n.title, () => openPanel('journal', n.title, n.lines, [['返回档案', () => {
      closePanel(); openJournal();
    }]])]), ['返回游戏', closePanel]]);
}
function pauseGame() {
  skipSeq();
  openPanel('pause', '已暂停', [], [['继续游戏', closePanel], ['返回标题', showTitle]]);
}
function showTitle() {
  skipSeq();
  closePanel();
  fade = { a: 0, dir: 0, next: null };
  screen = 'title';
  pendingAbility = null;
  prologueVideo.pause();
  prologue.hidden = true;
  gate.hidden = false;
  if (ambEl) ambEl.pause();
  const resume = document.getElementById('continue');
  resume.hidden = !saved;
  resume.textContent = saved?.run.complete ? '查看撤离记录' : '继续游戏';
  document.getElementById('save-status').textContent =
    saveEnabled ? '' : '本地存档不可用，关闭页面前仍可继续本次游戏。';
  abilityMenu.hidden = true;
  titleMenu.hidden = false;
  document.getElementById('new').focus();
}
function showPrologueError() {
  if (screen !== 'prologue') return;
  document.getElementById('prologue-error').textContent =
    prologueVideo.error ? '开场视频无法载入，请检查「序幕」目录并重试。' : '浏览器需要再次点击才能播放开场。';
  prologueRecovery.hidden = false;
  prologueRetry.focus();
}
function playPrologue() {
  prologueRecovery.hidden = true;
  if (prologueVideo.error) prologueVideo.load();
  prologueVideo.play().catch(showPrologueError);
}
function openPrologue(ability) {
  pendingAbility = ability;
  screen = 'prologue';
  gate.hidden = true;
  prologue.hidden = false;
  prologueVideo.hidden = false;
  prologueVideo.currentTime = 0;
  prologueStill.hidden = true;
  prologueTrigger.hidden = true;
  prologueHint.hidden = true;
  playPrologue();
}
prologueVideo.addEventListener('error', showPrologueError);
prologueVideo.addEventListener('ended', () => {
  if (screen !== 'prologue' || !prologueVideo.ended) return;
  if (prologueStill.naturalWidth > 0) {
    prologueStill.hidden = false;
    prologueVideo.hidden = true;
  }
  prologueTrigger.hidden = false;
  prologueHint.hidden = false;
  prologueTrigger.focus();
});
prologueRetry.onclick = playPrologue;
document.getElementById('prologue-back').onclick = showTitle;
prologueTrigger.onclick = () => {
  if (screen !== 'prologue' || !prologueVideo.ended || prologueTrigger.hidden || !pendingAbility) return;
  const ability = pendingAbility;
  pendingAbility = null;
  prologueTrigger.hidden = true;
  startSession(ability);
};
function startSession(ability) {
  gate.hidden = true;
  prologue.hidden = true;
  screen = 'play';
  audioOn = !testMode;
  if (audioOn) {
    ambEl.play().catch(() => {});
    if (!gameAudio && typeof AudioContext !== 'undefined') gameAudio = new AudioContext();
    if (gameAudio) gameAudio.resume().catch(() => {});
  }
  run = ability ? newRun(ability) : JSON.parse(JSON.stringify(saved.run));
  player.hp = ability ? player.maxHp : saved.hp;
  player.abilityCd = 0;
  keys = {};
  loadScene(ability ? DATA.sceneOrder[0] : saved.scene);
  if (ability) { saveRun(); wakeUp(); }
  else if (run.complete) showResults();
}
function chooseAbility() {
  titleMenu.hidden = true;
  abilityMenu.hidden = false;
  if (saved) document.getElementById('save-status').textContent = '按下剧情末尾的绿色按钮后，将创建新档并覆盖当前进度。';
  abilityMenu.querySelector('button').focus();
}

const POWER_SEQUENCE = ['旧支路', '主供电', '检修门'];
function openPower() {
  if (run.power) { say('检修门已通电'); return; }
  if (powerRetry > 0) { say('保护开关复位中，还剩 ' + Math.ceil(powerRetry) + ' 秒'); return; }
  skipSeq();
  if (!run.triedPower) run.triedPower = true;
  powerStep = 0;
  const hint = run.notes.includes('C2')
    ? '线路图：隔离旧支路 → 接通主供电 → 合上检修门。'
    : '线路图贴在配电柜右侧，可以先回去查看。';
  openPanel('power', '配电柜', [hint], [
    ['接通主供电', () => operatePower('主供电')],
    ['合上检修门', () => operatePower('检修门')],
    ['隔离旧支路', () => operatePower('旧支路')],
    ['接通旧支路', () => operatePower('错误')],
    ['离开', closePanel]
  ]);
  statusEl.textContent = '已完成 0 / 3';
}
function operatePower(id) {
  if (modal !== 'power' || powerRetry > 0) return;
  if (id !== POWER_SEQUENCE[powerStep]) {
    powerStep = 0;
    powerRetry = 8;
    sfx('alert', 0.8);
    powerFeedback();
    return;
  }
  powerStep++;
  sfx('door', 0.35);
  statusEl.textContent = '已完成 ' + powerStep + ' / 3';
  if (powerStep === POWER_SEQUENCE.length) {
    run.power = true;
    saveRun();
    closePanel();
    say('供电恢复，机房后门已解锁。');
  }
}
function powerFeedback() {
  const locked = powerRetry > 0;
  statusEl.textContent = locked ? '触发短路保护，' + Math.ceil(powerRetry) + ' 秒后可重试。' : '保护已复位，已完成 0 / 3';
  for (const button of document.querySelectorAll('#actions button:not(:last-child)')) button.disabled = locked;
}
const GATE_PERIOD = 6.5, GATE_OPEN = 3.6, GATE_CLOSE = 4.8;
function suppliesMissing() {
  return [['water', '瓶装水'], ['food', '罐头']].filter(([id]) => !hasItem(id)).map(([, name]) => name);
}
function interact() {
  if (controlsLocked() || mapOpen || playerAttacking()) return;
  const target = interaction();
  if (!target) return;
  if (target.to) { useExit(target); return; }
  if (target.tag) { openNote(target); return; }
  if (target.id === 'power') { openPower(); return; }
  if (target.id === 'finish') { finishChapter(); return; }
  if (target.id === 'med' && player.hp === player.maxHp) { say('生命已满，急救包留在原处。'); return; }
  run.items.push(target.id);
  if (target.id === 'med') player.hp = player.maxHp;
  if (target.id === 'pipe') setPlayerPose('idle');
  sfx('paper', 0.55);
  say({ med: '已使用急救包，生命恢复。', pipe: '已装备钢管', water: '已拿到瓶装水', food: '已拿到罐头' }[target.id]);
  saveRun();
}
function useExit(ex) {
  if (scene === DATA.sceneOrder[4] && ex.to === DATA.sceneOrder[5] && suppliesMissing().length) {
    say('广播要求携带补给。还缺' + suppliesMissing().join('、') + '。');
    return;
  }
  if (scene === DATA.sceneOrder[5] && ex.to === DATA.sceneOrder[6] && !run.power) {
    say('门还未通电，先修好配电柜。');
    return;
  }
  if (scene === DATA.sceneOrder[6] && ex.to === DATA.sceneOrder[7] && !run.passedGate) {
    if (gateRetry > 0) return;
    if (gateTime < GATE_OPEN || gateTime >= GATE_CLOSE) {
      gateRetry = 5; lastBeat = -1; gateTime = 0;
      say('闸机停转。复位后等三盏灯同时亮再按 E。');
      sfx('alert', 0.33);
      return;
    }
    run.passedGate = true;
  }
  skipSeq(); keys = {};
  fade = { a: 0, dir: 1, next: ex.to };
}
function finishChapter() {
  skipSeq();
  run.complete = true;
  saveRun();
  openPanel('cut', '安全区 · 终端记录', ['本轮完成首次撤离。'], [['查看结算', showResults]]);
  panel.classList.add('cut');
}
function showResults() {
  panel.classList.remove('cut');
  const lastDeath = run.deaths.at(-1);
  openPanel('results', '首关 · 撤离成功', [
    '已交付瓶装水和罐头 · 使用异能「' + ABILITIES[run.ability] + '」',
    '实验编号 ' + String(run.loopNo).padStart(3, '0') + ' · 重构 ' + run.deaths.length + ' 次',
    lastDeath ? '最近倒下位置：' + DATA.scenes[lastDeath.scene].name : '本轮没有倒下',
    '首次操作配电柜前经过 ' + Math.floor(run.powerWait) + ' 秒',
    '已归档 ' + run.notes.length + ' 份记录'
  ], [['重玩首关', () => { showTitle(); chooseAbility(); }], ['返回标题', showTitle]]);
}

/* ---------------- 受伤与重构 ---------------- */
function damagePlayer(n) {
  if (controlsLocked() || player.inv > 0) return;
  player.hp = Math.max(0, player.hp - n);
  player.inv = 1.15; player.flash = 0.45;
  addFloat(player.x, player.y - 54, '-' + n, '#ff7b7b');
  sfx('hurt', 0.85);
  if (player.hp === 0) {
    keys = {};
    mapOpen = false;
    player.state = 'dying';
    player.dead = 1.7;
    run.deaths.push({ scene, x: Math.round(player.x), y: Math.round(player.y) });
    setPlayerPose('death');
    say('生命体征终止');
    sfx('die', 0.9);
    playSeq([{ who: '001', sub: '……又是这里。', dur: 1.7, voice: '11_die' }]);
  }
}
function resetSample() {
  delete run.cleared[scene];
  loadScene(scene);
  player.hp = player.maxHp;
  player.inv = 1.8;
  player.abilityCd = 0;
  run.loopNo++;
  fade = { a: 1, dir: -1, next: null };
  say('编号 ' + String(run.loopNo).padStart(3, '0') + ' · 已在区域安全点重构');
  saveRun();
}

let fade = { a: 0, dir: 0, next: null };

/* ---------------- 主循环 ---------------- */
let last = performance.now(), fps = 0, fpsT = 0, frames = 0;

function facing(dx, dy) {
  if (Math.abs(dx) > Math.abs(dy)) return dx > 0 ? 'right' : 'left';
  return dy > 0 ? 'down' : 'up';
}
function enemyReach(e) { return e.kind === 'plant' ? 91 : e.kind === 'beast' ? 72 : 60; }
function updateEnemy(e, dt) {
  if (!e.alive) {
    e.fade -= dt * 0.51;
    updateAnim(e.anim, dt);
    return;
  }
  e.flash = Math.max(0, e.flash - dt);
  e.atkCd = Math.max(0, e.atkCd - dt);
  if (e.pushed > 0) {
    const minimum = inPlantFootprint(e, player.x, player.y) ? 0.01 : 0;
    e.pushed = Math.max(minimum, e.pushed - dt);
    return;
  }
  if (e.kbx || e.kby) {
    const sx = Math.sign(e.kbx) * Math.min(Math.abs(e.kbx), 210 * dt);
    const sy = Math.sign(e.kby) * Math.min(Math.abs(e.kby), 210 * dt);
    e.kbx = moveAxis(sx, 0, e) ? e.kbx - sx : 0;
    e.kby = moveAxis(0, sy, e) ? e.kby - sy : 0;
    updateAnim(e.anim, dt);
    return;
  }
  if (e.anim.name.endsWith('_attack') && !e.anim.done) {
    const hitFrame = e.anim.atlas.animations[e.anim.name].impactFrame;
    updateAnim(e.anim, dt);
    if (!e.hitDone && e.anim.i >= hitFrame) {
      e.hitDone = true;
      if (e.kind === 'beast') {
        const [fx, fy] = DIRECTIONS[e.dir];
        moveAxis(fx * 20, fy * 20, e);
      }
      if (canHit(e, player, enemyReach(e), 31)) damagePlayer(1);
    }
    return;
  }

  const dx = player.x - e.x, dy = player.y - e.y;
  const dist = Math.hypot(dx, dy);
  const visible = clearLine(e.x, e.y + 5, player.x, player.y + 5);
  if (dist < enemyReach(e) + 2 && visible && e.atkCd <= 0) {
    e.dir = facing(dx, dy);
    if (canHit(e, player, enemyReach(e), 34)) {
      setAnim(e.anim, e.dir + '_attack');
      e.hitDone = false;
      e.atkCd = e.kind === 'beast' ? 1.05 : 1.35;
      return;
    }
  }
  e.alert = Boolean(e.chase && visible && dist < e.chase * (e.alert ? 1.2 : 1) &&
                    Math.hypot(e.x - e.homeX, e.y - e.homeY) < e.chase * 1.35);
  let vx = 0, vy = 0;
  if (e.alert) {
    if (dist > 36) {
      vx = dx / dist * e.speed * 1.25;
      vy = dy / dist * e.speed * 1.25;
    }
  } else if (e.patrol) {
    const homeDy = e.homeY - e.y;
    if (Math.abs(homeDy) > 3) {
      vy = Math.sign(homeDy) * e.speed;
      if (boxBlocked(e.x, e.y + vy * dt, efeet.w, efeet.h, efeet.top)) {
        vx = e.patrolDir * e.speed;
        vy = 0;
      }
    } else {
      if (e.x < e.x0 || e.x > e.x1) e.patrolDir = e.x < e.x0 ? 1 : -1;
      vx = e.patrolDir * e.speed;
    }
  }
  const oldX = e.x, oldY = e.y;
  if (vx && !moveAxis(vx * dt, 0, e) && !e.alert) e.patrolDir *= -1;
  if (vy) moveAxis(0, vy * dt, e);
  const moved = e.x !== oldX || e.y !== oldY;
  if (moved) e.dir = facing(e.x - oldX, e.y - oldY);
  setAnim(e.anim, e.dir + (moved ? '_walk' : '_idle'));
  updateAnim(e.anim, dt);
}

function gateSignals() {
  return gateRetry > 0 || gateTime >= GATE_CLOSE ? 0 : gateTime >= GATE_OPEN ? 3 : gateTime >= 1.4 ? 2 : 1;
}
function updateGate(dt) {
  if (scene !== DATA.sceneOrder[6] || run.passedGate) return;
  if (gateRetry > 0) { gateRetry = Math.max(0, gateRetry - dt); return; }
  gateTime = (gateTime + dt) % GATE_PERIOD;
  const beat = gateTime < GATE_CLOSE ? gateSignals() : 0;
  if (beat && beat !== lastBeat) playGateBeat(beat);
  lastBeat = beat;
}
function playGateBeat(beat) {
  if (!audioOn || !gameAudio || gameAudio.state !== 'running') return;
  const cue = gameAudio.createOscillator(), volume = gameAudio.createGain();
  const now = gameAudio.currentTime;
  cue.frequency.value = beat === 3 ? 780 : 560;
  volume.gain.setValueAtTime(0.055, now);
  volume.gain.exponentialRampToValueAtTime(0.001, now + 0.15);
  cue.connect(volume).connect(gameAudio.destination);
  cue.start(now); cue.stop(now + 0.15);
}

function update(dt) {
  if (screen !== 'play' || !player.anim) return;
  if (toastT > 0) toastT -= dt;
  if (sub) { sub.t += dt; if (sub.t > sub.dur) clearSub(); }

  if (fade.dir === 1) {
    fade.a = Math.min(1, fade.a + dt * 3.2);
    if (fade.a >= 1) {
      const from = scene;
      sfx('door', 0.7);
      loadScene(fade.next, from);
      fade.dir = -1;
      saveRun();
    }
  } else if (fade.dir === -1) {
    fade.a = Math.max(0, fade.a - dt * 3.2);
    if (!fade.a) fade.dir = 0;
  }
  if (player.state === 'dying') {
    updateAnim(player.anim, dt);
    player.dead -= dt;
    if (player.dead <= 0) resetSample();
    return;
  }
  if (powerRetry > 0 && !mapOpen && (!modal || modal === 'power')) {
    const previous = Math.ceil(powerRetry);
    powerRetry = Math.max(0, powerRetry - dt);
    if (modal === 'power' && previous !== Math.ceil(powerRetry)) powerFeedback();
  }
  if (controlsLocked() || mapOpen) return;

  const attacking = playerAttacking();
  if (attacking) {
    updateAnim(player.anim, dt);
    if (!player.hitDone && player.anim.i >= player.anim.atlas.animations[player.anim.name].impactFrame) {
      player.hitDone = true;
      hitEnemies(hasItem('pipe') ? 100 : 66, 34, hasItem('pipe') ? 2 : 1, 16);
    }
    if (player.anim.done) setPlayerPose('idle');
  } else {
    const key = Object.keys(keys).reduce((latest, k) => !latest || keys[k] > keys[latest] ? k : latest, null);
    const oldX = player.x, oldY = player.y;
    if (key) {
      player.dir = movement[key];
      const [dx, dy] = DIRECTIONS[player.dir];
      moveAxis(dx * player.speed * dt, dy * player.speed * dt);
    }
    const moved = player.x !== oldX || player.y !== oldY;
    setPlayerPose(moved ? 'walk' : 'idle');
    updateAnim(player.anim, dt);
    if (moved) {
      stepAcc += dt;
      if (stepAcc >= 0.30) {
        stepAcc = 0;
        stepAlt = (stepAlt + 1) % 3;
        sfx('step' + (stepAlt + 1), 0.42);
      }
    } else stepAcc = 0.30;
  }
  player.inv = Math.max(0, player.inv - dt);
  player.flash = Math.max(0, player.flash - dt);
  player.abilityCd = Math.max(0, player.abilityCd - dt);
  if (scene === DATA.sceneOrder[5] && !run.triedPower) run.powerWait += dt;
  for (const e of enemies) {
    updateEnemy(e, dt);
    if (player.state === 'dying') break;
  }
  enemies = enemies.filter(e => e.alive || e.fade > 0);
  for (const f of floats) { f.t += dt; f.y -= 30 * dt; }
  while (floats.length && floats[0].t > floats[0].life) floats.shift();
  updateGate(dt);
  updateBeats();
  clampCam(false);
}

function render() {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, VW, VH);
  ctx.fillStyle = '#0b0f0c'; ctx.fillRect(0, 0, VW, VH);
  if (screen !== 'play' || !player.anim) return;

  ctx.save();
  ctx.scale(zoom, zoom);
  ctx.translate(-cam.x, -cam.y);
  if (IMG['bg_' + scene]) ctx.drawImage(IMG['bg_' + scene], 0, 0);
  else { ctx.fillStyle = '#1d2a20'; ctx.fillRect(0, 0, sc.size[0], sc.size[1]); }

  if (debug) drawDebug();

  // 影子
  const sh = (x, y, w) => {
    ctx.fillStyle = 'rgba(0,0,0,0.30)';
    ctx.beginPath(); ctx.ellipse(x, y, w, w * 0.42, 0, 0, Math.PI * 2); ctx.fill();
  };
  for (const e of enemies) if (e.alive) sh(e.x, e.y + 4, 32);
  if (player.state === 'play' || player.state === 'dying') sh(player.x, player.y + 6, 32);

  const drawOrder = [...enemies, player].sort((a, b) => a.y - b.y);
  for (const e of drawOrder) {
    if (e === player) {
      const invAlpha = player.inv > 0 && Math.floor(player.inv * 12) % 2 === 0 ? 0.48 : 1;
      drawAnim(player.anim, player.x, player.y, player.state === 'play' ? invAlpha : 1);
      continue;
    }
    if (e.flash > 0) ctx.filter = 'brightness(2.4) saturate(0.15)';
    drawAnim(e.anim, e.x, e.y, e.alive ? (e.pushed ? 0.36 : 1) : Math.max(0, e.fade));
    ctx.filter = 'none';
    drawHpBar(e);
    if (e.alive && e.anim.name.endsWith('_attack') && !e.hitDone) {
      ctx.fillStyle = '#ff7962';
      ctx.fillRect(e.x - 3, e.y - (e.kind === 'plant' ? 112 : 74), 6, 12);
    }
  }

  const near = interaction();
  for (const target of sc.targets) {
    if (hasItem(target.id)) continue;
    const { x, y } = target;
    const door = Boolean(target.to);
    const collected = target.tag && run.notes.includes(target.tag);
    ctx.fillStyle = door ? '#8bc9d5' : collected ? '#93a49a' : '#f0d696';
    if (target.id === 'pipe') {
      const pipe = IMG.pickup;
      ctx.drawImage(pipe, x - 26, y - 26, 52, 52);
    }
    ctx.beginPath();
    ctx.moveTo(x, y - 11); ctx.lineTo(x + 8, y - 3);
    ctx.lineTo(x, y + 5); ctx.lineTo(x - 8, y - 3);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = '#09120e'; ctx.lineWidth = 2; ctx.stroke();
    if (near === target) {
      ctx.strokeStyle = '#fff1bc';
      ctx.beginPath(); ctx.arc(x, y - 3, 12, 0, Math.PI * 2); ctx.stroke();
    }
  }

  // 世界内浮字
  ctx.save();
  ctx.font = 'bold 13px "Microsoft YaHei"'; ctx.textAlign = 'center';
  for (const f of floats) { ctx.fillStyle = f.color; ctx.fillText(f.text, f.x, f.y); }
  ctx.textAlign = 'left';
  ctx.restore();

  ctx.restore();

  // 受伤红晕
  if (player.flash > 0 || (player.state === 'dying')) {
    const a = player.state === 'dying' ? 0.34 : Math.max(0, player.flash) * 0.5;
    const g = ctx.createRadialGradient(VW / 2, VH / 2, VH * 0.25, VW / 2, VH / 2, VH * 0.78);
    g.addColorStop(0, 'rgba(120,0,0,0)');
    g.addColorStop(1, 'rgba(150,10,10,' + a + ')');
    ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
  }

  drawHUD();
  if (mapOpen) drawMap();
  if (fade.a > 0) { ctx.fillStyle = 'rgba(0,0,0,' + fade.a + ')'; ctx.fillRect(0, 0, VW, VH); }
  drawSub();
  if (selftest) drawSelftest();
}

function drawDebug() {
  ctx.save();
  ctx.fillStyle = 'rgba(220,60,60,0.34)';
  for (let r = 0; r < sc.rows; r++) {
    const row = sc.grid[r];
    let c0 = -1;
    for (let c = 0; c <= sc.cols; c++) {
      const b = c < sc.cols && row[c] === '1';
      if (b && c0 < 0) c0 = c;
      if (!b && c0 >= 0) {
        ctx.fillRect(c0 * sc.cell, r * sc.cell, (c - c0) * sc.cell, sc.cell);
        c0 = -1;
      }
    }
  }
  ctx.strokeStyle = 'rgba(120,200,150,0.16)'; ctx.lineWidth = 1 / zoom;
  for (let x = 0; x <= sc.size[0]; x += sc.cell * 4) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, sc.size[1]); ctx.stroke();
  }
  for (let y = 0; y <= sc.size[1]; y += sc.cell * 4) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(sc.size[0], y); ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(90,180,255,0.95)'; ctx.lineWidth = 2 / zoom;
  for (const ex of sc.exits) ctx.strokeRect(ex.x0, ex.y0, ex.x1 - ex.x0, ex.y1 - ex.y0);
  // 敌人巡逻区间
  ctx.strokeStyle = 'rgba(255,200,80,0.7)'; ctx.lineWidth = 1.5 / zoom;
  for (const e of enemies) {
    ctx.beginPath(); ctx.moveTo(e.x0, e.y); ctx.lineTo(e.x1, e.y); ctx.stroke();
  }
  const fx = player.x - feet.w / 2, fy = player.y + feet.top;
  ctx.strokeStyle = feetBlocked(player.x, player.y) ? '#ff5050' : '#5cff9a';
  ctx.lineWidth = 1.5 / zoom;
  ctx.strokeRect(fx, fy, feet.w, feet.h);
  ctx.restore();
}

function drawHeart(x, y, s, filled) {
  ctx.beginPath();
  ctx.arc(x - s * 0.22, y - s * 0.1, s * 0.26, Math.PI, 0);
  ctx.arc(x + s * 0.22, y - s * 0.1, s * 0.26, Math.PI, 0);
  ctx.lineTo(x, y + s * 0.48);
  ctx.closePath();
  ctx.fillStyle = filled ? '#ff6b6b' : 'rgba(255,107,107,0.22)';
  ctx.fill();
}

function drawSub() {
  if (!sub || !sub.text) return;
  const a = Math.min(1, sub.t * 3.2) * Math.min(1, (sub.dur - sub.t) * 2.2);
  const text = sub.text;
  ctx.save();
  ctx.globalAlpha = Math.max(0, Math.min(1, a));
  ctx.font = '20px "Microsoft YaHei"';
  const tw = ctx.measureText(text).width;
  const w = Math.min(VW - 120, tw + 64);
  const h = 78;
  const X = (VW - w) / 2, Y = VH - h - 96;
  ctx.fillStyle = 'rgba(6,9,7,0.86)';
  ctx.fillRect(X, Y, w, h);
  ctx.strokeStyle = 'rgba(120,180,130,0.35)'; ctx.lineWidth = 1;
  ctx.strokeRect(X, Y, w, h);
  if (sub.who) {
    ctx.font = '12px Consolas,monospace';
    ctx.fillStyle = sub.who === '系统' ? '#8fd8ff' : '#9dffb7';
    ctx.fillText(sub.who === '系统' ? 'SYS' : '001', X + 21, Y + 25);
  }
  ctx.font = '20px "Microsoft YaHei"';
  ctx.fillStyle = '#eef4e6';
  ctx.fillText(text, X + 20, Y + 60);
  ctx.restore();
}

function objective() {
  const index = DATA.sceneOrder.indexOf(scene);
  return [
    '离开实验舱，前往走廊', '穿过实验室，找到双开安全门',
    '沿街前往商场', '绕开巨植，进入商场',
    suppliesMissing().length ? '寻找补给 · 还缺 ' + suppliesMissing().join('、') : '补给齐全，前往员工通道',
    run.power ? '前往机房后门' : '查看线路图，恢复检修门供电',
    run.passedGate ? '穿过闸机，前往站台' : '观察灯光或声音，在第三声时按 E',
    '穿过站台，抵达安全区', '到空椅旁查看撤离记录'
  ][index];
}
function drawHUD() {
  ctx.save();
  ctx.fillStyle = 'rgba(8,12,9,0.85)';
  ctx.fillRect(0, 0, VW, 66);
  ctx.fillRect(0, VH - 29, VW, 29);
  ctx.font = '15px "Microsoft YaHei"';
  ctx.fillStyle = '#9fd8a6';
  ctx.fillText(sc.name + '　样本 ' + String(run.loopNo).padStart(3, '0'), 14, 25, VW - 92);
  for (let i = 0; i < player.maxHp; i++) drawHeart(VW - 63 + i * 21, 20, 20, i < player.hp);
  ctx.fillStyle = '#e7f0dd';
  ctx.fillText(objective(), 14, 51, VW - 28);

  ctx.font = '13px "Microsoft YaHei"';
  ctx.fillStyle = '#c0d6ba';
  const ability = ABILITIES[run.ability] + (player.abilityCd > 0 ? ' ' + player.abilityCd.toFixed(1) + 's' : '');
  ctx.fillText('WASD 移动　空格 攻击　E 交互　Shift ' + ability +
               '　Q 档案　Tab 地图　Esc 暂停', 14, VH - 9, VW - 28);

  const target = !controlsLocked() && !mapOpen && interaction();
  if (target) {
    let tip = target.to ? 'E  ' + target.label : 'E  ' + (target.label || '查看' + target.title);
    if (target.to === DATA.sceneOrder[7] && scene === DATA.sceneOrder[6] && !run.passedGate) {
      tip = gateRetry > 0 ? '闸机复位 ' + Math.ceil(gateRetry) + ' 秒'
        : 'E  穿过闸机   ' + Array.from({ length: 3 }, (_, i) => i < gateSignals() ? '●' : '○').join(' ');
    }
    ctx.font = '15px "Microsoft YaHei"';
    const w = Math.min(VW - 32, ctx.measureText(tip).width + 32);
    ctx.fillStyle = 'rgba(10,16,12,0.92)';
    ctx.fillRect((VW - w) / 2, VH - 82, w, 35);
    ctx.strokeStyle = '#90b695'; ctx.strokeRect((VW - w) / 2, VH - 82, w, 35);
    ctx.fillStyle = '#e4f9d8';
    ctx.textAlign = 'center';
    ctx.fillText(tip, VW / 2, VH - 59, w - 16);
    ctx.textAlign = 'left';
  }
  if (toastT > 0) {
    ctx.font = '15px "Microsoft YaHei"';
    const w = Math.min(VW - 28, ctx.measureText(toast).width + 30);
    ctx.fillStyle = 'rgba(30,20,8,0.94)';
    ctx.fillRect((VW - w) / 2, 76, w, 34);
    ctx.fillStyle = '#ffd9a0';
    ctx.textAlign = 'center';
    ctx.fillText(toast, VW / 2, 99, w - 16);
    ctx.textAlign = 'left';
  }
  if (debug) {
    ctx.font = '13px Consolas,monospace';
    ctx.fillStyle = '#99e0b0';
    ctx.fillText(player.x.toFixed(0) + ',' + player.y.toFixed(0) + '  ' + fps.toFixed(0) + ' fps', 14, 130);
  }
  ctx.restore();
}

function drawMap() {
  const w = Math.min(VW - 64, 528, Math.max(110, VH - 190) * sc.size[0] / sc.size[1]);
  const scale = w / sc.size[0], h = sc.size[1] * scale;
  const x = (VW - w) / 2, y = (VH - h) / 2;
  ctx.fillStyle = 'rgba(3,8,6,0.88)'; ctx.fillRect(0, 66, VW, VH - 95);
  ctx.fillStyle = '#101c16'; ctx.fillRect(x, y, w, h);
  ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale);
  ctx.fillStyle = '#355442';
  for (let r = 0; r < sc.rows; r++) {
    for (let c = 0; c < sc.cols; c++) {
      if (sc.grid[r][c] === '0') ctx.fillRect(c * sc.cell, r * sc.cell, sc.cell, sc.cell);
    }
  }
  for (const target of sc.targets) {
    if (hasItem(target.id)) continue;
    ctx.fillStyle = target.to ? '#8bc9d5' : '#e6c789';
    ctx.fillRect(target.x - 12, target.y - 12, 24, 24);
  }
  ctx.fillStyle = '#f6fff4';
  ctx.beginPath(); ctx.arc(player.x, player.y, 17, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  ctx.font = '14px "Microsoft YaHei"';
  ctx.fillStyle = '#d6eadd';
  ctx.fillText('白点 当前位置　蓝点 出口　黄点 可交互　Tab 关闭', x, y + h + 24, w);
}

/* ---------------- 试玩自检 ---------------- */
let selftest = null;
function runSelftest() {
  const checks = [];
  const check = (name, pass) => checks.push({ name, pass: Boolean(pass) });
  const step = seconds => { for (let i = 0; i < Math.ceil(seconds * 60); i++) update(1 / 60); };
  const approach = target => { player.x = target.x; player.y = target.y; interact(); };
  const room = index => loadScene(DATA.sceneOrder[index]);
  const door = index => sc.exits.find(ex => ex.to === DATA.sceneOrder[index]);
  const object = id => sc.targets.find(target => (target.id || target.tag) === id);
  const travel = index => { approach(door(index)); step(0.75); return scene === DATA.sceneOrder[index]; };
  const begin = ability => { startSession(ability); skipSeq(); step(0.4); };

  begin('push');
  const initialY = player.y;
  keys.KeyW = 1; step(1); keys = {};
  check('治疗舱实体阻挡', initialY - player.y < 90 && !feetBlocked(player.x, player.y));
  const initialX = player.x;
  keys.KeyD = 1; step(0.6); keys = {};
  check('地面可以移动', player.x > initialX + 42);
  approach(object('ACC-001'));
  check('档案阅读与归档', modal === 'note' && run.notes.includes('ACC-001'));
  closePanel();
  const leftLab = travel(1);
  const here = door(0);
  check('双向开门与门边落点', leftLab && player.x === here.arrival[0] &&
    player.y === here.arrival[1] && travel(0) && travel(1));

  const mutant = enemies[0];
  player.x = mutant.x - 48; player.y = mutant.y; player.dir = 'right';
  startAttack(); step(0.53);
  check('一次普通攻击只扣一格敌人血量', mutant.hp === mutant.maxHp - 1);
  player.x = mutant.x - 43; player.y = mutant.y; player.inv = 0;
  const before = player.hp;
  pauseGame(); step(2.2);
  check('暂停冻结敌人和伤害', player.hp === before);
  closePanel(); step(1.6);
  check('敌人恢复行动并能命中', player.hp < before);
  const streets = travel(2) && travel(3) && travel(4);
  check('从实验室经废街进入商场', streets);
  check('补给不足时保留补收路线', !travel(5) && suppliesMissing().length === 2);
  approach(object('water')); approach(object('food'));
  check('拿齐补给后进入机房', suppliesMissing().length === 0 && travel(5));
  check('未送电时机房后门保持锁定', !travel(6));
  approach(object('C2')); closePanel();
  approach(object('power')); operatePower('错误');
  check('错误操作锁定并回到起始步骤', powerRetry > 7 && powerStep === 0);
  step(8.1);
  for (const id of POWER_SEQUENCE) operatePower(id);
  check('正确顺序供电后进入检修通道', run.power && run.notes.includes('C2') && travel(6));
  gateTime = 1.5;
  check('提前触发闸机进入可重试状态', !travel(7) && gateRetry > 0);
  step(5.2);
  gateTime = 3.6;
  check('第三声打开闸机并进入站台', gateSignals() === 3 && travel(7) && run.passedGate);
  player.hp = 1; player.inv = 0;
  damagePlayer(1); step(2.2);
  check('重构回血并保留机关、档案和补给',
    run.loopNo === 2 && player.hp === 3 && player.x === sc.spawn[0] && player.y === sc.spawn[1] &&
    run.power && run.passedGate && suppliesMissing().length === 0 && run.notes.includes('C2'));
  const reachedSafety = travel(8);
  approach(object('finish')); showResults();
  check('首次撤离进入结算', reachedSafety && run.complete && modal === 'results');
  closePanel(); showTitle(); begin('dash');
  player.dir = 'up'; useAbility(); step(0.03);
  check('短距位移不穿墙且新轮次独立', !feetBlocked(player.x, player.y) &&
    player.y < initialY && player.y > initialY - 90 && !run.power && run.loopNo === 1);
  closePanel();
  selftest = checks;
  document.body.dataset.selftest = checks.every(row => row.pass) ? 'pass' : 'fail';
  console.table(checks);
}
function drawSelftest() {
  const maxRows = Math.max(1, Math.floor((VH - 110) / 22));
  const columnWidth = Math.min(350, (VW - 24) / Math.ceil(selftest.length / maxRows));
  ctx.font = '13px "Microsoft YaHei"';
  for (const [i, row] of selftest.entries()) {
    const x = 12 + Math.floor(i / maxRows) * columnWidth, y = 74 + i % maxRows * 22;
    ctx.fillStyle = '#09110d'; ctx.fillRect(x, y, columnWidth - 3, 20);
    ctx.fillStyle = row.pass ? '#9ce0ad' : '#ff7d72';
    ctx.fillText((row.pass ? '通过 · ' : '失败 · ') + row.name, x + 5, y + 15, columnWidth - 12);
  }
}

function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  frames++; fpsT += dt;
  if (fpsT >= 0.5) { fps = frames / fpsT; frames = 0; fpsT = 0; }
  update(dt);
  render();
  requestAnimationFrame(loop);
}

(async function boot() {
  const first = DATA.sceneOrder[0];
  const jobs = [ensureBg(first), loadImg('pickup', DATA.pickup), loadImg('cut', DATA.cut)];
  for (const atlas of [DATA.player, DATA.combat, DATA.pipe, ...Object.values(DATA.enemies)]) {
    jobs.push(loadImg(atlas.key, atlas.img));
  }
  await Promise.all(jobs);
  // 自检模式要把所有场景都拿到，正常模式先只等首场景，其余排队预热
  if (location.hash.indexOf('selftest') >= 0) {
    await Promise.all(DATA.sceneOrder.map(ensureBg));
  }
  const coreKeys = ['pickup', 'cut', DATA.player.key, DATA.combat.key, DATA.pipe.key,
                    ...Object.values(DATA.enemies).map(a => a.key)];
  const missing = coreKeys.filter(key => !IMG[key]);
  if (missing.length) {
    document.getElementById('new').textContent = '缺少游戏图片';
    document.getElementById('save-status').textContent = '请保留试玩页与「游戏图片」的目录结构。';
    return;
  }
  const cutStyle = document.createElement('style');
  cutStyle.textContent = '#panel.cut{background-image:linear-gradient(#050a0870,#050a08a0),url("' +
                         encodeURI(DATA.cut) + '")}';
  document.head.append(cutStyle);

  for (const n of DATA.sfxIds) AUD.sfx[n] = mkAudio('音频/sfx/' + n + '.wav');
  for (const id of DATA.voiceIds) AUD.voice[id] = mkAudio('音频/voice/' + id + '.wav');
  ambEl = mkAudio('音频/sfx/amb.wav');
  ambEl.loop = true; ambEl.volume = 0.15;

  // 后台顺序预热其余场景底图，间隔 260ms，不跟首屏抢带宽
  let prefetchIndex = 1;
  const prefetchNext = () => {
    if (prefetchIndex >= DATA.sceneOrder.length) return;
    ensureBg(DATA.sceneOrder[prefetchIndex++]).then(() => setTimeout(prefetchNext, 260));
  };
  if (location.hash.indexOf('selftest') < 0) setTimeout(prefetchNext, 300);

  const h = new URLSearchParams(location.hash.slice(1));
  testMode = h.has('selftest');
  debug = h.has('debug');
  if (testMode) runSelftest();
  else {
    saved = readSave();
    const newButton = document.getElementById('new');
    newButton.textContent = '开始新游戏';
    newButton.disabled = false;
    newButton.onclick = chooseAbility;
    document.getElementById('continue').onclick = () => startSession();
    document.getElementById('gate-back').onclick = showTitle;
    for (const button of abilityMenu.querySelectorAll('[data-ability]')) {
      button.onclick = () => openPrologue(button.dataset.ability);
    }
    showTitle();
  }
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

IMG_DIR = "../游戏图片"


def rel(p):
    return p.replace(os.sep, "/")


def read_json(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as source:
        return json.load(source)


def walkable(cj, x, y):
    cell = cj["cell"]
    width, height = cj["size"]
    return all(
        0 <= px < width and 0 <= py < height
        and cj["grid"][py // cell][px // cell] == "0"
        for px in (x - 10, x, x + 10) for py in (y + 2, y + 18)
    )


def nearest(points, x, y):
    return min(points, key=lambda p: ((p[0] - x) ** 2 + (p[1] - y) ** 2, p))


def walkable_region(cj):
    cell = cj["cell"]
    points = {
        (col * cell + cell // 2, row * cell + cell // 2 - 4)
        for row in range(cj["rows"]) for col in range(cj["cols"])
        if cj["grid"][row][col] == "0"
    }
    points = {p for p in points if walkable(cj, *p)}
    spawn = nearest(points, *cj["spawnPixel"])
    reached, pending = {spawn}, deque([spawn])
    while pending:
        x, y = pending.popleft()
        for dx, dy in ((cell, 0), (-cell, 0), (0, cell), (0, -cell)):
            p = (x + dx, y + dy)
            if p in points and p not in reached and walkable(cj, x + dx // 2, y + dy // 2):
                reached.add(p)
                pending.append(p)
    return spawn, reached


def load_atlas(key, *folder, basename):
    asset = read_json("游戏图片", *folder, basename + ".json")
    return dict(key=key, img=rel("/".join((IMG_DIR, *folder, asset["image"]))),
                pivotPx=asset["pivotPx"], frames=asset["frames"], animations=asset["animations"])


def build():
    scene_order = list(SCENES)
    scenes = {}
    for name, display_name in SCENES.items():
        cj = read_json("首关关卡", "场景碰撞", name + "_collision.json")
        spawn, region = walkable_region(cj)
        exits = []
        for e in cj["exits"]:
            x0, y0, x1, y1 = e["rectPx"]
            center_x, center_y = (x0 + x1) / 2, (y0 + y1) / 2
            door_tiles = [p for p in region if x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
            if not door_tiles:
                raise ValueError(f"{name} 的出口「{e['label']}」无法从安全点走到")
            x, y = nearest(door_tiles, center_x, center_y)
            # 抵达点沿场景内侧退开，让玩家通过后有空间观察或立即折返。
            inward_x, inward_y = spawn[0] - x, spawn[1] - y
            length = max(1, (inward_x ** 2 + inward_y ** 2) ** 0.5)
            arrival = nearest(region, x + 58 * inward_x / length, y + 58 * inward_y / length)
            exits.append(dict(label=e["label"], to=e["to"], x=x, y=y, radius=56,
                              x0=x0, y0=y0, x1=x1, y1=y1, arrival=arrival))
        targets = []
        for spec in [*NOTES.get(name, []), *OBJECTS.get(name, [])]:
            desired = spec.get("at", (spec["x"], spec["y"]))
            x, y = nearest(region, *desired)
            if (x - desired[0]) ** 2 + (y - desired[1]) ** 2 > 80 ** 2:
                raise ValueError(f"{name} 的交互点「{spec.get('tag', spec.get('id'))}」远离可走地面")
            targets.append(dict(spec, x=x, y=y, radius=54))
        enemies = []
        for spec in ENEMIES.get(name, []):
            x, y = nearest(region, spec["x"], spec["y"])
            enemies.append(dict(spec, x=x, y=y))

        scenes[name] = dict(
            name=display_name,
            img=rel(f"{IMG_DIR}/场景背景/{name}.webp"),
            size=cj["size"], cell=cj["cell"], cols=cj["cols"], rows=cj["rows"],
            grid=cj["grid"], spawn=spawn, exits=exits, enemies=enemies, targets=[*exits, *targets],
        )

    for name, scene in scenes.items():
        for ex in scene["exits"]:
            if not any(reverse["to"] == name for reverse in scenes[ex["to"]]["exits"]):
                raise ValueError(f"{name} 的出口「{ex['label']}」缺少返程")

    data = dict(
        sceneOrder=scene_order, scenes=scenes,
        player=load_atlas("player", "角色动作", "实验样本001", basename="sample001"),
        combat=load_atlas("combat", "角色动作", "实验样本001-战斗与倒地", basename="combat"),
        pipe=load_atlas("pipe", "角色动作", "实验样本001-钢管待机与行走", basename="pipe_motion"),
        enemies={
            kind: load_atlas(kind, "敌人动作", folder, basename=folder)
            for kind, folder in (("mutant", "变异人-巡逻者"), ("beast", "藻类兽-扑击者"),
                                 ("plant", "卖场巨植-路障"))
        },
        pickup=f"{IMG_DIR}/角色动作/实验样本001-战斗与倒地/steel_pipe_pickup.png",
        cut=f"{IMG_DIR}/场景背景/08B-首次撤离实验室短切.webp",
        sfxIds=["step1", "step2", "step3", "attack", "hit", "hurt", "die",
                "door", "paper", "alert", "wake"],
        voiceIds=["01_sys", "04_head", "05_echo", "06_six",
                  "07_three", "08_door", "09_go", "10_out", "11_die"],
    )
    html = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("written:", OUT, len(html), "characters")

    # GitHub Pages 入口：仓库根 index.html，用 <base> 指向「首关关卡」，
    # 让页面里的相对路径（../游戏图片、音频、序幕）在根目录下也能正确解析。
    pages_html = html.replace("<head>", '<head>\n<base href="首关关卡/">', 1)
    pages_path = os.path.join(ROOT, "index.html")
    with open(pages_path, "w", encoding="utf-8") as f:
        f.write(pages_html)
    print("written:", pages_path, len(pages_html), "characters")


if __name__ == "__main__":
    build()

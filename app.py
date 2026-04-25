import os
from flask import Flask, Response

app = Flask(__name__)

HTML = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>時間</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{
  --bg:#080810;
  --surface:#111118;
  --s2:#1a1a24;
  --accent:#7c6af7;
  --ag:rgba(124,106,247,0.25);
  --cyan:#00e5ff;
  --cg:rgba(0,229,255,0.2);
  --warn:#f59e0b;
  --danger:#ef4444;
  --text:#e2e2ec;
  --muted:#5a5a72;
  --border:rgba(255,255,255,0.07);
  --ease:0.28s cubic-bezier(0.4,0,0.2,1);
}
body{
  background:var(--bg);
  color:var(--text);
  font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
  min-height:100vh;
  display:flex;
  align-items:center;
  justify-content:center;
  overflow:hidden;
  transition:opacity 0.6s ease;
}
body.ghost{opacity:0.1;cursor:pointer}
body.ghost:hover{opacity:0.88}

/* 背景グラデーション */
.bg{
  position:fixed;inset:0;pointer-events:none;
  background:
    radial-gradient(ellipse 60% 80% at 20% 60%,rgba(124,106,247,0.07) 0%,transparent 60%),
    radial-gradient(ellipse 50% 60% at 80% 20%,rgba(0,229,255,0.04) 0%,transparent 55%);
  animation:bgdrift 40s ease-in-out infinite alternate;
}
@keyframes bgdrift{
  0%{transform:scale(1) rotate(0deg)}
  100%{transform:scale(1.08) rotate(4deg)}
}

/* カード */
.card{
  position:relative;
  width:360px;
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:24px;
  padding:28px 28px 20px;
  box-shadow:0 0 0 1px rgba(255,255,255,0.03),0 24px 64px rgba(0,0,0,0.6),0 0 80px rgba(124,106,247,0.04);
}

/* ヘッダー */
.hdr{display:flex;align-items:center;justify-content:space-between;margin-bottom:22px}
.logo{font-size:12px;letter-spacing:0.18em;text-transform:uppercase;color:var(--muted);font-weight:500}
.hdr-btns{display:flex;gap:6px}
.ibtn{
  width:30px;height:30px;border-radius:8px;border:1px solid var(--border);
  background:transparent;color:var(--muted);cursor:pointer;
  display:flex;align-items:center;justify-content:center;
  transition:var(--ease);font-size:13px;
}
.ibtn:hover{background:var(--s2);color:var(--text);border-color:rgba(255,255,255,0.12)}
.ibtn.on{background:var(--accent);color:#fff;border-color:var(--accent);box-shadow:0 0 14px var(--ag)}

/* タブ */
.tabs{
  display:flex;background:var(--s2);border-radius:11px;padding:3px;
  margin-bottom:26px;border:1px solid var(--border);
}
.tab{
  flex:1;padding:7px 8px;border-radius:8px;border:none;background:transparent;
  color:var(--muted);font-size:12.5px;font-weight:500;cursor:pointer;
  transition:var(--ease);letter-spacing:0.02em;
}
.tab.on{background:var(--surface);color:var(--text);box-shadow:0 1px 4px rgba(0,0,0,0.35)}

/* パネル */
.pnl{display:none}
.pnl.on{display:block}

/* ── 時計パネル ── */
.clock-wrap{text-align:center;padding:12px 0 4px}
.time-big{
  font-size:68px;font-weight:200;letter-spacing:-0.025em;
  font-variant-numeric:tabular-nums;font-feature-settings:"tnum";
  line-height:1;text-shadow:0 0 48px rgba(124,106,247,0.18);
}
.sec{color:var(--accent);font-size:44px}
.date{margin-top:10px;color:var(--muted);font-size:13px;letter-spacing:0.04em}

.daybar{margin-top:22px}
.bar-head{display:flex;justify-content:space-between;font-size:11px;color:var(--muted);margin-bottom:5px}
.bar-track{height:3px;background:var(--s2);border-radius:2px;overflow:hidden}
.bar-fill{
  height:100%;border-radius:2px;
  background:linear-gradient(90deg,var(--accent),var(--cyan));
  transition:width 1s linear;
}

/* 時間帯ラベル */
.period{
  margin-top:14px;display:flex;gap:6px;justify-content:center;flex-wrap:wrap;
}
.period-chip{
  font-size:10px;letter-spacing:0.08em;text-transform:uppercase;
  padding:3px 10px;border-radius:20px;border:1px solid var(--border);
  color:var(--muted);background:var(--s2);
}
.period-chip.hi{color:var(--accent);border-color:rgba(124,106,247,0.3);background:rgba(124,106,247,0.08)}

/* ── タイマーパネル ── */
.ring-wrap{display:flex;justify-content:center;align-items:center;position:relative;margin-bottom:20px}
.ring-svg{transform:rotate(-90deg);filter:drop-shadow(0 0 10px var(--ag))}
.ring-bg{fill:none;stroke:var(--s2)}
.ring-p{
  fill:none;stroke:var(--accent);stroke-linecap:round;
  transition:stroke-dashoffset 0.9s linear,stroke 0.6s ease;
}
.ring-c{position:absolute;text-align:center;pointer-events:none}
.t-time{
  font-size:38px;font-weight:200;letter-spacing:-0.02em;
  font-variant-numeric:tabular-nums;font-feature-settings:"tnum";line-height:1;
}
.t-lbl{font-size:10px;color:var(--muted);margin-top:5px;letter-spacing:0.1em;text-transform:uppercase}

/* プリセット */
.presets{display:flex;gap:6px;justify-content:center;margin-bottom:16px}
.preset{
  padding:5px 12px;border-radius:20px;border:1px solid var(--border);
  background:var(--s2);color:var(--muted);font-size:12px;cursor:pointer;
  transition:var(--ease);
}
.preset:hover{color:var(--text);border-color:rgba(255,255,255,0.14);background:rgba(255,255,255,0.05)}

/* 入力グループ */
.inp-grp{display:flex;align-items:center;justify-content:center;gap:6px;margin-bottom:18px}
.t-inp{
  width:62px;background:var(--s2);border:1px solid var(--border);border-radius:10px;
  color:var(--text);font-size:22px;font-weight:200;text-align:center;
  padding:7px 4px;font-variant-numeric:tabular-nums;outline:none;transition:var(--ease);
}
.t-inp:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--ag)}
.t-inp:disabled{opacity:0.35;pointer-events:none}
.t-sep{font-size:22px;color:var(--muted);font-weight:200;padding-bottom:2px}
.inp-lbl{font-size:10px;color:var(--muted);text-align:center;letter-spacing:0.1em;text-transform:uppercase;margin-top:2px}

/* タイマー完了アニメ */
@keyframes done-pulse{0%,100%{filter:drop-shadow(0 0 10px var(--ag))}50%{filter:drop-shadow(0 0 22px var(--cg))}}
.ring-done .ring-svg{animation:done-pulse 0.9s ease infinite}
.ring-done .ring-p{stroke:var(--cyan)!important;stroke-dashoffset:0!important}

/* ── ストップウォッチ ── */
.sw-wrap{text-align:center;padding:10px 0 16px}
.sw-big{
  font-size:52px;font-weight:200;font-variant-numeric:tabular-nums;
  font-feature-settings:"tnum";letter-spacing:-0.02em;line-height:1;
}
.sw-ms{font-size:30px;color:var(--accent)}

.laps{max-height:130px;overflow-y:auto;margin-bottom:14px;scrollbar-width:thin;scrollbar-color:var(--s2) transparent}
.lap{
  display:flex;justify-content:space-between;align-items:center;
  padding:5px 8px;border-radius:7px;font-size:12.5px;
  font-variant-numeric:tabular-nums;transition:background 0.15s;
}
.lap:hover{background:var(--s2)}
.lap-n{color:var(--muted);font-size:11px;width:52px}
.lap-t{color:var(--text);font-weight:400}
.lap-s{color:var(--muted);font-size:12px}

/* ── 共通コントロール ── */
.ctrl{display:flex;gap:8px;justify-content:center}
.btn{
  padding:10px 24px;border-radius:10px;border:none;
  font-size:13.5px;font-weight:500;cursor:pointer;transition:var(--ease);letter-spacing:0.02em;
}
.btn-p{background:var(--accent);color:#fff;box-shadow:0 4px 14px var(--ag)}
.btn-p:hover{filter:brightness(1.12);transform:translateY(-1px);box-shadow:0 6px 18px var(--ag)}
.btn-p:active{transform:translateY(0)}
.btn-s{background:var(--s2);color:var(--muted);border:1px solid var(--border)}
.btn-s:hover{color:var(--text);border-color:rgba(255,255,255,0.12)}

/* ── キーショートカット ── */
.keys{
  margin-top:18px;padding-top:14px;border-top:1px solid var(--border);
  display:flex;gap:12px;flex-wrap:wrap;
}
.kv{display:flex;align-items:center;gap:4px;font-size:10.5px;color:var(--muted)}
.k{
  background:var(--s2);border:1px solid var(--border);border-radius:4px;
  padding:1px 5px;font-size:10px;font-family:monospace;color:var(--muted);
}

/* フェードイン */
@keyframes fadein{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.card{animation:fadein 0.5s ease}
</style>
</head>
<body>
<div class="bg"></div>
<div class="card" id="app">

  <div class="hdr">
    <span class="logo">時間</span>
    <div class="hdr-btns">
      <button class="ibtn" id="ghostBtn" title="ゴーストモード [G]" onclick="toggleGhost()">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 4.5C7 4.5 2.73 7.61 1 12c1.73 4.39 6 7.5 11 7.5s9.27-3.11 11-7.5C21.27 7.61 17 4.5 12 4.5zm0 12.5c-2.76 0-5-2.24-5-5s2.24-5 5-5 5 2.24 5 5-2.24 5-5 5zm0-8c-1.66 0-3 1.34-3 3s1.34 3 3 3 3-1.34 3-3-1.34-3-3-3z"/>
        </svg>
      </button>
    </div>
  </div>

  <div class="tabs">
    <button class="tab on" id="tab-clock" onclick="sw('clock',this)">時計</button>
    <button class="tab" id="tab-timer" onclick="sw('timer',this)">タイマー</button>
    <button class="tab" id="tab-sw" onclick="sw('sw',this)">ストップウォッチ</button>
  </div>

  <!-- 時計 -->
  <div class="pnl on" id="pnl-clock">
    <div class="clock-wrap">
      <div class="time-big">
        <span id="chm">00:00</span><span class="sec" id="cs">:00</span>
      </div>
      <div class="date" id="cdate"></div>
      <div class="daybar">
        <div class="bar-head">
          <span>今日の経過</span>
          <span id="daypct">0%</span>
        </div>
        <div class="bar-track"><div class="bar-fill" id="daybar" style="width:0%"></div></div>
      </div>
      <div class="period" id="periods"></div>
    </div>
  </div>

  <!-- タイマー -->
  <div class="pnl" id="pnl-timer">
    <div class="ring-wrap" id="ringWrap">
      <svg class="ring-svg" width="190" height="190" viewBox="0 0 190 190">
        <circle class="ring-bg" cx="95" cy="95" r="83" stroke-width="5"/>
        <circle class="ring-p" id="ringP" cx="95" cy="95" r="83" stroke-width="5"
          stroke-dasharray="521.50" stroke-dashoffset="0"/>
      </svg>
      <div class="ring-c">
        <div class="t-time" id="tdsp">00:00</div>
        <div class="t-lbl" id="tlbl">待機中</div>
      </div>
    </div>
    <div class="presets">
      <button class="preset" onclick="setPreset(1,0)">1分</button>
      <button class="preset" onclick="setPreset(5,0)">5分</button>
      <button class="preset" onclick="setPreset(10,0)">10分</button>
      <button class="preset" onclick="setPreset(25,0)">25分</button>
    </div>
    <div class="inp-grp" id="tinpGrp">
      <div>
        <input type="number" class="t-inp" id="tmin" value="05" min="0" max="99">
        <div class="inp-lbl">分</div>
      </div>
      <span class="t-sep">:</span>
      <div>
        <input type="number" class="t-inp" id="tsec" value="00" min="0" max="59">
        <div class="inp-lbl">秒</div>
      </div>
    </div>
    <div class="ctrl">
      <button class="btn btn-s" onclick="resetTimer()">リセット</button>
      <button class="btn btn-p" id="tsbtn" onclick="toggleTimer()">開始</button>
    </div>
  </div>

  <!-- ストップウォッチ -->
  <div class="pnl" id="pnl-sw">
    <div class="sw-wrap">
      <div class="sw-big"><span id="swdsp">00:00</span><span class="sw-ms" id="swms">.00</span></div>
    </div>
    <div class="laps" id="lapList"></div>
    <div class="ctrl">
      <button class="btn btn-s" id="lapBtn" onclick="doLap()">ラップ</button>
      <button class="btn btn-s" onclick="resetSw()">リセット</button>
      <button class="btn btn-p" id="swbtn" onclick="toggleSw()">開始</button>
    </div>
  </div>

  <div class="keys">
    <span class="kv"><span class="k">Space</span>開始/停止</span>
    <span class="kv"><span class="k">R</span>リセット</span>
    <span class="kv"><span class="k">L</span>ラップ</span>
    <span class="kv"><span class="k">G</span>ゴースト</span>
  </div>
</div>

<script>
// ── 状態 ──────────────────────────────────────
let curTab = 'clock', ghost = false;

// タイマー
const CIRC = 2 * Math.PI * 83; // 521.504
let tTotal=0, tRem=0, tRun=false, tIv=null;

// ストップウォッチ
let swRun=false, swStart=0, swElapsed=0, swIv=null, swLaps=[], swLastLap=0;

// ── タブ切替 ──────────────────────────────────
function sw(tab, el) {
  curTab = tab;
  document.querySelectorAll('.pnl').forEach(p => p.classList.remove('on'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('on'));
  document.getElementById('pnl-' + tab).classList.add('on');
  el.classList.add('on');
}

// ── ゴーストモード ────────────────────────────
function toggleGhost() {
  ghost = !ghost;
  document.body.classList.toggle('ghost', ghost);
  document.getElementById('ghostBtn').classList.toggle('on', ghost);
}
// ゴーストモード中にクリックで解除
document.body.addEventListener('click', e => {
  if (ghost && !e.target.closest('.ibtn')) { ghost=false; document.body.classList.remove('ghost'); document.getElementById('ghostBtn').classList.remove('on'); }
});

// ── 時計 ──────────────────────────────────────
const DAYS  = ['日曜日','月曜日','火曜日','水曜日','木曜日','金曜日','土曜日'];
const MONTHS= ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月'];

// 時間帯定義
const PERIODS = [
  {label:'深夜', s:0, e:5},
  {label:'早朝', s:5, e:7},
  {label:'午前', s:7, e:12},
  {label:'午後', s:12, e:17},
  {label:'夕方', s:17, e:20},
  {label:'夜', s:20, e:24},
];

function updateClock() {
  const n = new Date();
  const h = String(n.getHours()).padStart(2,'0');
  const m = String(n.getMinutes()).padStart(2,'0');
  const s = String(n.getSeconds()).padStart(2,'0');
  document.getElementById('chm').textContent = h + ':' + m;
  document.getElementById('cs').textContent  = ':' + s;
  document.getElementById('cdate').textContent =
    n.getFullYear() + '年 ' + MONTHS[n.getMonth()] + ' ' + n.getDate() + '日 ' + DAYS[n.getDay()];

  // 今日の経過
  const tot = 86400;
  const ela = n.getHours()*3600 + n.getMinutes()*60 + n.getSeconds();
  const pct = (ela/tot*100).toFixed(1);
  document.getElementById('daypct').textContent = pct + '%';
  document.getElementById('daybar').style.width = pct + '%';

  // 時間帯チップ
  const hr = n.getHours();
  const chips = document.getElementById('periods');
  chips.innerHTML = PERIODS.map(p => {
    const hi = hr >= p.s && hr < p.e;
    return `<span class="period-chip${hi?' hi':''}">${p.label}</span>`;
  }).join('');
}

// ── タイマー ──────────────────────────────────
function getInpSec() {
  return (parseInt(document.getElementById('tmin').value)||0)*60
       + (parseInt(document.getElementById('tsec').value)||0);
}
function setPreset(m, s) {
  if (tRun) return;
  document.getElementById('tmin').value = String(m).padStart(2,'0');
  document.getElementById('tsec').value = String(s).padStart(2,'0');
  tRem = 0; tTotal = 0;
  updateTimerDisp(m*60+s, m*60+s);
  document.getElementById('tlbl').textContent = '待機中';
}
function updateTimerDisp(rem, total) {
  const m = Math.floor(rem/60), s = rem%60;
  document.getElementById('tdsp').textContent =
    String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0');
  const prog = total > 0 ? rem/total : (rem>0?1:0);
  document.getElementById('ringP').style.strokeDashoffset = CIRC*(1-prog);
  const ring = document.getElementById('ringP');
  if (prog > 0.5)      ring.style.stroke = 'var(--accent)';
  else if (prog > 0.2) ring.style.stroke = 'var(--warn)';
  else                 ring.style.stroke = 'var(--danger)';
}
function toggleTimer() {
  if (!tRun) {
    if (tRem === 0) {
      tTotal = getInpSec();
      tRem   = tTotal;
      if (tTotal === 0) return;
    }
    tRun = true;
    document.getElementById('tsbtn').textContent = '一時停止';
    document.getElementById('tlbl').textContent  = '残り時間';
    document.getElementById('tmin').disabled = true;
    document.getElementById('tsec').disabled = true;
    tIv = setInterval(() => {
      tRem--;
      updateTimerDisp(tRem, tTotal);
      if (tRem <= 0) {
        clearInterval(tIv); tRun = false;
        document.getElementById('tsbtn').textContent = '開始';
        document.getElementById('tlbl').textContent  = '完了！';
        document.getElementById('ringWrap').classList.add('ring-done');
        if ('Notification' in window && Notification.permission==='granted')
          new Notification('タイマー完了',{body:'設定した時間が経過しました。'});
      }
    }, 1000);
  } else {
    tRun = false; clearInterval(tIv);
    document.getElementById('tsbtn').textContent = '再開';
    document.getElementById('tlbl').textContent  = '一時停止中';
  }
}
function resetTimer() {
  clearInterval(tIv); tRun=false; tRem=0; tTotal=0;
  document.getElementById('tsbtn').textContent = '開始';
  document.getElementById('tlbl').textContent  = '待機中';
  document.getElementById('tmin').disabled = false;
  document.getElementById('tsec').disabled = false;
  document.getElementById('ringWrap').classList.remove('ring-done');
  document.getElementById('ringP').style.strokeDashoffset = '0';
  document.getElementById('ringP').style.stroke = 'var(--accent)';
  document.getElementById('tdsp').textContent = '00:00';
}

// ── ストップウォッチ ──────────────────────────
function fmtSw(ms) {
  const ts = Math.floor(ms/1000), mi = Math.floor(ts/60), se = ts%60;
  const cs = Math.floor((ms%1000)/10);
  return { main: String(mi).padStart(2,'0')+':'+String(se).padStart(2,'0'),
           ms: '.'+String(cs).padStart(2,'0') };
}
function updSw() {
  const e = swElapsed + (swRun ? Date.now()-swStart : 0);
  const t = fmtSw(e);
  document.getElementById('swdsp').textContent = t.main;
  document.getElementById('swms').textContent  = t.ms;
}
function toggleSw() {
  if (!swRun) {
    swRun=true; swStart=Date.now();
    swIv = setInterval(updSw, 30);
    document.getElementById('swbtn').textContent = '停止';
  } else {
    swRun=false; swElapsed += Date.now()-swStart;
    clearInterval(swIv); updSw();
    document.getElementById('swbtn').textContent = '再開';
  }
}
function doLap() {
  if (!swRun && swElapsed===0) return;
  const e = swElapsed + (swRun ? Date.now()-swStart : 0);
  const sp = e - swLastLap; swLastLap = e;
  swLaps.unshift({n: swLaps.length+1, total:e, split:sp});
  const li = document.createElement('div');
  li.className = 'lap';
  const t=fmtSw(e), s=fmtSw(sp);
  li.innerHTML = `<span class="lap-n">Lap ${swLaps.length}</span>`
               + `<span class="lap-t">${t.main}${t.ms}</span>`
               + `<span class="lap-s">+${s.main}${s.ms}</span>`;
  document.getElementById('lapList').prepend(li);
}
function resetSw() {
  clearInterval(swIv); swRun=false; swElapsed=0; swStart=0; swLaps=[]; swLastLap=0;
  document.getElementById('swdsp').textContent='00:00';
  document.getElementById('swms').textContent='.00';
  document.getElementById('swbtn').textContent='開始';
  document.getElementById('lapList').innerHTML='';
}

// ── キーボードショートカット ──────────────────
document.addEventListener('keydown', e => {
  if (e.target.tagName==='INPUT') return;
  switch(e.key.toLowerCase()) {
    case ' ': e.preventDefault();
      if (curTab==='timer')    toggleTimer();
      else if (curTab==='sw')  toggleSw();
      break;
    case 'r':
      if (curTab==='timer')    resetTimer();
      else if (curTab==='sw')  resetSw();
      break;
    case 'l': if (curTab==='sw') doLap(); break;
    case 'g': toggleGhost(); break;
  }
});

// ── 起動 ─────────────────────────────────────
updateClock();
setInterval(updateClock, 1000);

if ('Notification' in window) Notification.requestPermission();
</script>
</body>
</html>"""


@app.route("/")
@app.route("/<path:_>")
def index(_=""):
    return Response(HTML, mimetype="text/html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, port=port)

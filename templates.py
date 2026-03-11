HTML_PAGE = r"""
<!DOCTYPE html>
<html lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <title>MetaStock Final Viewer</title>
    <script src="https://unpkg.com/lightweight-charts/dist/lightweight-charts.standalone.production.js"></script>
    <style>
        html, body { max-width: 100%; overflow-x: hidden; }
        body { font-family: Arial, sans-serif; direction: rtl; background: #f5f7fb; margin: 10px; -webkit-text-size-adjust: 100%; }
        h1 { margin-bottom: 10px; font-size: 22px; line-height: 1.4; }
        .meta { margin-bottom: 15px; color: #444; font-size: 14px; line-height: 1.6; }
        .error { background: #ffe7e7; color: #900; border: 1px solid #e0b4b4; padding: 10px; margin-bottom: 15px; border-radius: 6px; white-space: pre-wrap; display: none; }
        .layout { display: grid; grid-template-columns: 1fr; gap: 14px; }
        .card { background: white; border-radius: 10px; padding: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); overflow: hidden; }
        .top-info { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; align-items: stretch; }
        .pill { background: #eef4ff; color: #1f4e79; padding: 8px 10px; border-radius: 999px; font-size: 13px; line-height: 1.4; max-width: 100%; word-break: break-word; }
        table { width: 100%; min-width: 980px; border-collapse: collapse; background: white; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: center; font-size: 13px; white-space: nowrap; }
        th { background: #1f4e79; color: white; position: sticky; top: 0; z-index: 1; }
        tr:nth-child(even) { background: #f9fbff; }
        tr.clickable { cursor: pointer; }
        tr.clickable:hover { background: #eef5ff !important; }
        .up { color: green; font-weight: bold; }
        .down { color: red; font-weight: bold; }
        .flat { color: #333; font-weight: bold; }
        #chartMain { width: 100%; height: 420px; }
        #chartRsi { width: 100%; height: 160px; margin-top: 12px; }
        #chartMacd { width: 100%; height: 180px; margin-top: 12px; }
        .selected-row { outline: 2px solid #1f4e79; outline-offset: -2px; }
        .subtle { color: #666; font-size: 13px; line-height: 1.5; }
        .toolbar { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }
        .toolbar-group { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; width: 100%; }
        input[type="text"], input[type="number"], select, button, textarea { min-height: 42px; font-size: 16px; }
        input[type="text"], input[type="number"], select, textarea { padding: 8px 10px; border: 1px solid #ccc; border-radius: 8px; min-width: 160px; background: white; max-width: 100%; }
        textarea { min-height: 90px; width: 100%; }
        button { padding: 8px 12px; border: 0; border-radius: 8px; background: #1f4e79; color: white; cursor: pointer; }
        button.secondary { background: #5d6d7e; }
        button.danger { background: #a12b2b; }
        button.success { background: #1f7a3d; }
        .table-wrap { max-height: 65vh; overflow: auto; border-radius: 8px; -webkit-overflow-scrolling: touch; border: 1px solid #e6ebf2; }
        .indicator-title { margin-top: 8px; margin-bottom: 6px; font-size: 13px; color: #555; }
        label.chk { display: inline-flex; align-items: center; gap: 6px; background: #f7f9fc; border: 1px solid #dfe5ee; padding: 6px 10px; border-radius: 8px; font-size: 13px; min-height: 40px; }
        .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
        .stack { display: flex; flex-direction: column; gap: 10px; }
        .section-title { margin: 0 0 10px; color: #1f4e79; font-size: 18px; }
        .mini-list { display: flex; flex-direction: column; gap: 8px; max-height: 360px; overflow: auto; }
        .mini-item { border: 1px solid #dfe5ee; border-radius: 8px; padding: 10px; background: #fafcff; }
        .mini-item .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; justify-content: space-between; }
        .muted { color: #6b7280; font-size: 12px; }
        .footer-note { margin-top: 12px; font-size: 12px; color: #555; text-align: center; }
        .footer-note a { color: #1f4e79; text-decoration: none; }
        .summary-table { width: 100%; min-width: 100%; }
        .actions-cell { display:flex; gap:6px; justify-content:center; flex-wrap:wrap; }
        .small-btn { min-height: 34px; font-size: 13px; padding: 6px 8px; }
        .header-links { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px; }
        @media (max-width: 900px) {
            body { margin: 8px; }
            h1 { font-size: 20px; }
            .card { padding: 10px; }
            .toolbar > input, .toolbar > select, .toolbar > button { width: 100%; min-width: 0; flex: 1 1 100%; }
            .toolbar-group, .two-col { grid-template-columns: 1fr; }
            .pill { font-size: 12px; }
            #chartMain { height: 340px; }
            #chartRsi { height: 140px; }
            #chartMacd { height: 160px; }
        }
        @media (max-width: 600px) {
            body { margin: 6px; }
            h1 { font-size: 18px; }
            .meta { font-size: 13px; }
            .pill { font-size: 12px; padding: 7px 9px; }
            th, td { font-size: 12px; padding: 7px; }
            #chartMain { height: 300px; }
            #chartRsi { height: 130px; }
            #chartMacd { height: 150px; }
            .indicator-title, .subtle { font-size: 12px; }
        }
    </style>
</head>
<body>
    <h1>عرض الأسهم من MetaStock مع المؤشرات الفنية</h1>
    <div class="meta">يدعم 1 دقيقة و15 دقيقة واليومي، مع تحديث تلقائي وتنبيهات محلية وقوائم متابعة بملخص دوري.</div>
    <div class="header-links"><button class="secondary" onclick="location.href='/monitor'">صفحة متابعة التنبيهات والملخصات</button></div>
    <div id="errorBox" class="error"></div>
    <div class="layout">
        <div class="card">
            <div class="toolbar">
                <input type="text" id="searchBox" placeholder="ابحث برمز السهم أو اسم الشركة">
                <select id="timeframeBox">
                    <option value="1m" selected>فاصل 1 دقيقة</option>
                    <option value="15m">فاصل 15 دقيقة</option>
                    <option value="1d">فاصل يومي</option>
                </select>
                <select id="sortBox">
                    <option value="symbol">ترتيب: الرمز</option>
                    <option value="close_desc">ترتيب: أعلى إغلاق</option>
                    <option value="close_asc">ترتيب: أقل إغلاق</option>
                    <option value="volume_desc">ترتيب: أعلى حجم</option>
                    <option value="time_desc">ترتيب: الأحدث</option>
                </select>
                <button onclick="loadTable()">تحديث الآن</button>
            </div>
            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>الملف</th><th>الرمز</th><th>اسم الشركة</th><th>التاريخ</th><th>الوقت</th>
                            <th>الافتتاح</th><th>الأعلى</th><th>الأدنى</th><th>الإغلاق</th><th>الحجم</th><th>الاتجاه</th><th>إجراءات</th>
                        </tr>
                    </thead>
                    <tbody id="rows"></tbody>
                </table>
            </div>
        </div>

        <div class="card">
            <div class="top-info">
                <div class="pill">الرمز: <span id="infoSymbol">—</span></div>
                <div class="pill">الشركة: <span id="infoName">—</span></div>
                <div class="pill">آخر سعر: <span id="infoClose">—</span></div>
                <div class="pill">آخر وقت: <span id="infoTime">—</span></div>
                <div class="pill">عدد الشموع: <span id="infoBars">—</span></div>
                <div class="pill">RSI 14: <span id="infoRsi">—</span></div>
                <div class="pill">MACD: <span id="infoMacd">—</span></div>
                <div class="pill">Signal: <span id="infoMacdSignal">—</span></div>
                <div class="pill">Hist: <span id="infoMacdHist">—</span></div>
            </div>
            <div class="toolbar">
                <select id="chartTypeBox"><option value="candles">شموع</option><option value="line">خطي</option></select>
                <select id="barsLimitBox"><option value="120">120 شمعة</option><option value="250">250 شمعة</option><option value="500" selected>500 شمعة</option><option value="1000">1000 شمعة</option></select>
                <label class="chk"><input type="checkbox" id="toggleEma20" checked> EMA20</label>
                <label class="chk"><input type="checkbox" id="toggleEma50" checked> EMA50</label>
                <label class="chk"><input type="checkbox" id="toggleRsi" checked> RSI</label>
                <label class="chk"><input type="checkbox" id="toggleMacd" checked> MACD</label>
                <label class="chk"><input type="checkbox" id="toggleVolume" checked> Volume</label>
            </div>
            <div id="chartMain"></div>
            <div id="chartRsi"></div>
            <div id="chartMacd"></div>
            <div id="chartHint" class="subtle" style="margin-top:8px;">الفجوات الزمنية محفوظة كما هي</div>
            <div class="footer-note">Charts powered by <a href="https://www.tradingview.com/" target="_blank" rel="noopener noreferrer">TradingView Lightweight Charts™</a></div>
        </div>

        <div class="two-col">
            <div class="card stack">
                <h2 class="section-title">التنبيهات</h2>
                <div class="toolbar-group">
                    <input type="text" id="alertSymbolBox" placeholder="الرمز - يترك فارغًا ليأخذ السهم الحالي">
                    <select id="alertTfBox">
                        <option value="1m">1m</option>
                        <option value="15m">15m</option>
                        <option value="1d">1d</option>
                    </select>
                    <select id="alertTypeBox" onchange="syncAlertValueState()">
                        <option value="price_above">اختراق سعر</option>
                        <option value="price_below">كسر سعر</option>
                        <option value="ema20_cross_above_ema50">EMA20 أعلى EMA50</option>
                        <option value="ema20_cross_below_ema50">EMA20 أسفل EMA50</option>
                        <option value="rsi_above">RSI أعلى من</option>
                        <option value="rsi_below">RSI أسفل من</option>
                    </select>
                    <input type="number" step="0.01" id="alertValueBox" placeholder="القيمة المطلوبة">
                    <button class="success" onclick="createAlertFromForm()">إضافة تنبيه</button>
                    <button class="secondary" onclick="scanAlertsNow()">فحص الآن</button>
                    <button class="danger" onclick="clearAlertEvents()">مسح السجل</button>
                </div>
                <div class="muted">أفضل اختبار سريع: أنشئ تنبيه سعر قريب جدًا من آخر سعر ثم اضغط فحص الآن وراقب سجل الأحداث.</div>
                <div class="mini-list" id="alertsList"></div>
                <h3 class="section-title" style="font-size:16px;">سجل الأحداث</h3>
                <div class="mini-list" id="eventsList"></div>
            </div>

            <div class="card stack">
                <h2 class="section-title">قوائم المتابعة والملخص الدوري</h2>
                <div class="toolbar-group">
                    <input type="text" id="watchlistNameBox" placeholder="اسم القائمة">
                    <select id="watchlistTargetBox"><option value="">اختر قائمة للإضافة السريعة</option></select>
                    <select id="watchlistTfBox">
                        <option value="1m">1m</option>
                        <option value="15m" selected>15m</option>
                        <option value="1d">1d</option>
                    </select>
                    <input type="number" id="watchlistIntervalBox" value="30" min="5" step="5" placeholder="كل كم دقيقة">
                </div>
                <textarea id="watchlistSymbolsBox" placeholder="اكتب الرموز مفصولة بفواصل مثال: 2222, 2010, 1211"></textarea>
                <div class="toolbar-group">
                    <button class="success" onclick="createWatchlistFromForm()">حفظ القائمة</button>
                    <button class="secondary" onclick="fillWatchlistWithSelected()">إضافة السهم الحالي للحقل</button>
                </div>
                <div class="muted">الملخص يتكون من: اسم السهم، آخر سعر، ونسبة التغير عن إغلاق اليوم السابق. يتم تشغيله تلقائيًا حسب المدة، ويمكن تشغيله يدويًا الآن.</div>
                <div class="mini-list" id="watchlistsList"></div>
                <h3 class="section-title" style="font-size:16px;">آخر الملخصات</h3>
                <div class="mini-list" id="summariesList"></div>
            </div>
        </div>
    </div>

<script>
let tableRows = [];
let selectedSymbol = null;
let selectedCompanyName = null;
let selectedRowEl = null;
let lastChartKey = null;
let mainChart = null, rsiChart = null, macdChart = null;
let candleSeries = null, lineSeries = null, volumeSeries = null, ema20Series = null, ema50Series = null, rsiSeries = null, rsi70Series = null, rsi30Series = null, macdSeries = null, macdSignalSeries = null, macdHistSeries = null;
let lastAlertsSnapshot = null;

function showError(msg){const box=document.getElementById('errorBox');box.style.display='block';box.textContent=String(msg||'خطأ غير معروف');}
function hideError(){const box=document.getElementById('errorBox');box.style.display='none';box.textContent='';}
function getTimeframe(){return document.getElementById('timeframeBox').value;}
function esc(s){return String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));}
function fmtNum(v, d=2){return (v===null||v===undefined||v==='') ? '—' : Number(v).toFixed(d);}
function fmtTs(ts){if(!ts){return '—';} try{return new Date(ts*1000).toLocaleString('ar-SA');}catch(e){return String(ts);}}
function resetInfoBoxes(){['infoSymbol','infoName','infoClose','infoTime','infoBars','infoRsi','infoMacd','infoMacdSignal','infoMacdHist'].forEach(id=>document.getElementById(id).textContent='—');}

function addSeriesCompat(chart, typeName, options={}){
    if (chart && typeof chart.addSeries === 'function' && LightweightCharts && LightweightCharts[typeName]) {
        return chart.addSeries(LightweightCharts[typeName], options);
    }
    const legacyName = 'add' + typeName;
    if (chart && typeof chart[legacyName] === 'function') {
        return chart[legacyName](options);
    }
    throw new Error('نسخة lightweight-charts الحالية لا تدعم إنشاء السلسلة المطلوبة: ' + typeName);
}

function buildCharts(){
    const common = {layout:{background:{color:'#ffffff'},textColor:'#222',attributionLogo:false},grid:{vertLines:{color:'#eef2f7'},horzLines:{color:'#eef2f7'}},rightPriceScale:{borderColor:'#d9dee7'},timeScale:{borderColor:'#d9dee7',timeVisible:true,secondsVisible:false}};
    mainChart = LightweightCharts.createChart(document.getElementById('chartMain'), {...common, width: document.getElementById('chartMain').clientWidth, height: 420});
    candleSeries = addSeriesCompat(mainChart, 'CandlestickSeries');
    lineSeries = addSeriesCompat(mainChart, 'LineSeries', {lineWidth:2});
    volumeSeries = addSeriesCompat(mainChart, 'HistogramSeries', {priceFormat:{type:'volume'},priceScaleId:''});
    volumeSeries.priceScale().applyOptions({scaleMargins:{top:0.8,bottom:0}});
    ema20Series = addSeriesCompat(mainChart, 'LineSeries', {lineWidth:2, color:'#2563eb'});
    ema50Series = addSeriesCompat(mainChart, 'LineSeries', {lineWidth:2, color:'#f59e0b'});

    rsiChart = LightweightCharts.createChart(document.getElementById('chartRsi'), {...common, width: document.getElementById('chartRsi').clientWidth, height: 160});
    rsiSeries = addSeriesCompat(rsiChart, 'LineSeries', {lineWidth:2, color:'#7c3aed'});
    rsi70Series = addSeriesCompat(rsiChart, 'LineSeries', {lineWidth:1, color:'#ef4444'});
    rsi30Series = addSeriesCompat(rsiChart, 'LineSeries', {lineWidth:1, color:'#10b981'});

    macdChart = LightweightCharts.createChart(document.getElementById('chartMacd'), {...common, width: document.getElementById('chartMacd').clientWidth, height: 180});
    macdSeries = addSeriesCompat(macdChart, 'LineSeries', {lineWidth:2, color:'#2563eb'});
    macdSignalSeries = addSeriesCompat(macdChart, 'LineSeries', {lineWidth:2, color:'#f59e0b'});
    macdHistSeries = addSeriesCompat(macdChart, 'HistogramSeries', {priceScaleId:''});
    window.addEventListener('resize', ()=>{
        if(mainChart){mainChart.applyOptions({width: document.getElementById('chartMain').clientWidth});}
        if(rsiChart){rsiChart.applyOptions({width: document.getElementById('chartRsi').clientWidth});}
        if(macdChart){macdChart.applyOptions({width: document.getElementById('chartMacd').clientWidth});}
    });
}

function applyVisibilityOptions(){
    const chartType = document.getElementById('chartTypeBox').value;
    candleSeries.applyOptions({visible: chartType === 'candles'});
    lineSeries.applyOptions({visible: chartType === 'line'});
    ema20Series.applyOptions({visible: document.getElementById('toggleEma20').checked});
    ema50Series.applyOptions({visible: document.getElementById('toggleEma50').checked});
    document.getElementById('chartRsi').style.display = document.getElementById('toggleRsi').checked ? 'block' : 'none';
    document.getElementById('chartMacd').style.display = document.getElementById('toggleMacd').checked ? 'block' : 'none';
    volumeSeries.applyOptions({visible: document.getElementById('toggleVolume').checked});
}

function getSortedRows(rows){
    const sortBy = document.getElementById('sortBox').value;
    const arr = [...rows];
    arr.sort((a,b)=>{
        if(sortBy === 'close_desc') return (b.close||0)-(a.close||0);
        if(sortBy === 'close_asc') return (a.close||0)-(b.close||0);
        if(sortBy === 'volume_desc') return (b.volume||0)-(a.volume||0);
        if(sortBy === 'time_desc') return `${b.date||''} ${b.time||''}`.localeCompare(`${a.date||''} ${a.time||''}`);
        return String(a.symbol||'').localeCompare(String(b.symbol||''), 'en');
    });
    return arr;
}

async function loadTable(){
    try{
        const tf = getTimeframe();
        const res = await fetch('/api/data?tf='+encodeURIComponent(tf));
        const data = await res.json();
        if(data.error){showError(data.error);return;}
        hideError();
        tableRows = data.rows || [];
        renderTable();
    }catch(e){showError('فشل تحميل البيانات: '+e);}
}

function renderTable(){
    const search = document.getElementById('searchBox').value.trim().toLowerCase();
    const tbody = document.getElementById('rows');
    tbody.innerHTML='';
    const rows = getSortedRows(tableRows).filter(r => !search || String(r.symbol||'').toLowerCase().includes(search) || String(r.company_name||'').toLowerCase().includes(search));
    for(const row of rows){
        const tr = document.createElement('tr');
        tr.className = 'clickable';
        const diff = Number(row.close||0)-Number(row.open||0);
        const cls = diff > 0 ? 'up' : diff < 0 ? 'down' : 'flat';
        tr.innerHTML = `<td>${esc(row.file||'')}</td><td>${esc(row.symbol||'')}</td><td>${esc(row.company_name||'')}</td><td>${esc(row.date||'')}</td><td>${esc(row.time||'')}</td><td>${fmtNum(row.open)}</td><td>${fmtNum(row.high)}</td><td>${fmtNum(row.low)}</td><td>${fmtNum(row.close)}</td><td>${esc(row.volume||0)}</td><td class="${cls}">${diff>0?'صاعد':diff<0?'هابط':'متماسك'}</td><td><div class="actions-cell"><button class="secondary small-btn" onclick="event.stopPropagation(); quickAddToWatchlist('${esc(row.symbol||'')}')">+ قائمة</button><button class="small-btn" onclick="event.stopPropagation(); quickFillAlert('${esc(row.symbol||'')}')">+ تنبيه</button></div></td>`;
        tr.onclick = ()=>{
            selectedSymbol = row.symbol;
            selectedCompanyName = row.company_name || '';
            if(selectedRowEl) selectedRowEl.classList.remove('selected-row');
            selectedRowEl = tr;
            selectedRowEl.classList.add('selected-row');
            document.getElementById('alertSymbolBox').value = selectedSymbol || '';
            loadChart(row.symbol);
        };
        tbody.appendChild(tr);
    }
}

async function loadChart(symbol){
    try{
        if(!symbol){showError('لا يوجد رمز سهم صالح');return;}
        selectedSymbol = symbol;
        const limit = document.getElementById('barsLimitBox').value;
        const tf = getTimeframe();
        const currentChartKey = `${symbol}|${tf}|${limit}`;
        const shouldFit = currentChartKey !== lastChartKey;
        const res = await fetch('/api/bars?symbol='+encodeURIComponent(symbol)+'&limit='+encodeURIComponent(limit)+'&tf='+encodeURIComponent(tf));
        const data = await res.json();
        if(data.error){showError(data.error);return;}
        hideError();
        const bars = data.bars || [];
        const indicators = data.indicators || {};
        if(!bars.length){showError('لا توجد شموع لهذا السهم');return;}
        if(!mainChart || !rsiChart || !macdChart){buildCharts();}

        const candleData = bars.map(b=>({time:b.time_key,open:b.open,high:b.high,low:b.low,close:b.close}));
        const lineData = bars.map(b=>({time:b.time_key,value:b.close}));
        const volumeData = bars.map(b=>({time:b.time_key,value:b.volume,color:b.close>=b.open?'rgba(0,150,0,0.5)':'rgba(200,0,0,0.5)'}));
        const ema20Data = bars.filter(b=>b.ema20!==null).map(b=>({time:b.time_key,value:b.ema20}));
        const ema50Data = bars.filter(b=>b.ema50!==null).map(b=>({time:b.time_key,value:b.ema50}));
        const rsiData = bars.filter(b=>b.rsi14!==null).map(b=>({time:b.time_key,value:b.rsi14}));
        const rsi70Data = bars.map(b=>({time:b.time_key,value:70}));
        const rsi30Data = bars.map(b=>({time:b.time_key,value:30}));
        const macdData = bars.filter(b=>b.macd!==null).map(b=>({time:b.time_key,value:b.macd}));
        const macdSignalData = bars.filter(b=>b.macd_signal!==null).map(b=>({time:b.time_key,value:b.macd_signal}));
        const macdHistData = bars.filter(b=>b.macd_hist!==null).map(b=>({time:b.time_key,value:b.macd_hist,color:b.macd_hist>=0?'rgba(0,150,0,0.5)':'rgba(200,0,0,0.5)'}));

        candleSeries.setData(candleData); lineSeries.setData(lineData); volumeSeries.setData(volumeData);
        ema20Series.setData(ema20Data); ema50Series.setData(ema50Data); rsiSeries.setData(rsiData);
        rsi70Series.setData(rsi70Data); rsi30Series.setData(rsi30Data);
        macdSeries.setData(macdData); macdSignalSeries.setData(macdSignalData); macdHistSeries.setData(macdHistData);
        applyVisibilityOptions();

        if(shouldFit){
            mainChart.timeScale().fitContent();
            rsiChart.timeScale().fitContent();
            macdChart.timeScale().fitContent();
            lastChartKey = currentChartKey;
        }

        const last = bars[bars.length-1];
        document.getElementById('infoSymbol').textContent = symbol || '—';
        document.getElementById('infoName').textContent = data.company_name || selectedCompanyName || '—';
        document.getElementById('infoClose').textContent = fmtNum(last.close);
        document.getElementById('infoTime').textContent = `${last.date} ${last.time}`;
        document.getElementById('infoBars').textContent = bars.length;
        document.getElementById('infoRsi').textContent = indicators.last_rsi14 ?? '—';
        document.getElementById('infoMacd').textContent = indicators.last_macd ?? '—';
        document.getElementById('infoMacdSignal').textContent = indicators.last_macd_signal ?? '—';
        document.getElementById('infoMacdHist').textContent = indicators.last_macd_hist ?? '—';
        document.getElementById('chartHint').textContent = 'الفجوات الزمنية محفوظة كما هي';
    }catch(e){showError('فشل تحميل الشارت: '+e);}
}

function reloadSelectedChart(){ if(selectedSymbol){ loadChart(selectedSymbol); } }
function syncAlertValueState(){ const t=document.getElementById('alertTypeBox').value; document.getElementById('alertValueBox').disabled = !(t==='price_above'||t==='price_below'||t==='rsi_above'||t==='rsi_below'); }

async function createAlertFromForm(){
    const symbol = (document.getElementById('alertSymbolBox').value || selectedSymbol || '').trim().toUpperCase();
    const tf = document.getElementById('alertTfBox').value;
    const type = document.getElementById('alertTypeBox').value;
    const value = document.getElementById('alertValueBox').value;
    const payload = {symbol, tf, type};
    if(!symbol){ alert('اختر سهمًا أو أدخل الرمز'); return; }
    if(!document.getElementById('alertValueBox').disabled){ payload.value = value; }
    const res = await fetch('/api/alerts', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
    const data = await res.json();
    if(data.error){ alert(data.error); return; }
    document.getElementById('alertValueBox').value='';
    await refreshAlertsPanel(true);
}

async function scanAlertsNow(){
    const res = await fetch('/api/alerts/scan-now', {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'});
    const data = await res.json();
    if(data.error){alert(data.error);return;}
    await refreshAlertsPanel(true);
    alert(`تم الفحص الآن. تم فحص ${data.checked||0} تنبيه، وتم إطلاق ${data.triggered||0} تنبيه.`);
}

async function clearAlertEvents(){
    await fetch('/api/alerts/clear-events', {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'});
    await refreshAlertsPanel(false);
}

async function toggleAlert(id, enabled){
    await fetch('/api/alerts/toggle', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id, enabled})});
    await refreshAlertsPanel(false);
}

async function deleteAlert(id){
    await fetch('/api/alerts?id='+encodeURIComponent(id), {method:'DELETE'});
    await refreshAlertsPanel(false);
}

function renderAlertsPanel(data, notifyNewEvents){
    const alertsList = document.getElementById('alertsList');
    const eventsList = document.getElementById('eventsList');
    alertsList.innerHTML='';
    eventsList.innerHTML='';

    const alerts = data.alerts || [];
    const events = (data.events || []).slice().reverse();
    if(!alerts.length){ alertsList.innerHTML='<div class="mini-item">لا توجد تنبيهات بعد</div>'; }
    for(const a of alerts){
        const title = `${a.symbol} | ${a.tf} | ${a.type}${a.value!==null && a.value!==undefined ? ' | '+a.value : ''}`;
        const div = document.createElement('div');
        div.className='mini-item';
        div.innerHTML = `<div class="row"><strong>${esc(title)}</strong><span class="muted">مرات التفعيل: ${a.trigger_count||0}</span></div><div class="row"><span class="muted">آخر تفعيل: ${esc(fmtTs(a.last_triggered_at))}</span><span>${a.enabled ? 'مفعل' : 'متوقف'}</span></div><div class="row"><button class="secondary" onclick="toggleAlert('${a.id}', ${!a.enabled})">${a.enabled ? 'إيقاف' : 'تفعيل'}</button><button class="danger" onclick="deleteAlert('${a.id}')">حذف</button></div>`;
        alertsList.appendChild(div);
    }
    if(!events.length){ eventsList.innerHTML='<div class="mini-item">لا توجد أحداث بعد</div>'; }
    for(const ev of events){
        const div = document.createElement('div');
        div.className='mini-item';
        div.innerHTML = `<div><strong>${esc(ev.symbol)} | ${esc(ev.tf)}</strong></div><div>${esc(ev.message||'')}</div><div class="muted">${esc(ev.time||'')} | ${esc(fmtTs(ev.created_at))}</div>`;
        eventsList.appendChild(div);
    }

    const newSnapshot = JSON.stringify((data.events || []).map(e => `${e.id}:${e.created_at}`).slice(-10));
    if(notifyNewEvents && lastAlertsSnapshot && lastAlertsSnapshot !== newSnapshot && events.length){
        console.log('Alert events updated');
    }
    lastAlertsSnapshot = newSnapshot;
}

function quickFillAlert(symbol){
    document.getElementById('alertSymbolBox').value = (symbol||selectedSymbol||'').trim().toUpperCase();
    document.getElementById('alertTfBox').value = getTimeframe();
    document.getElementById('alertTypeBox').value = 'price_above';
    syncAlertValueState();
}

function refreshWatchlistTargetOptions(data){
    const box = document.getElementById('watchlistTargetBox');
    if(!box) return;
    const current = box.value;
    const items = data.watchlists || [];
    box.innerHTML = '<option value="">اختر قائمة للإضافة السريعة</option>' + items.map(w => `<option value="${esc(w.id)}">${esc(w.name)} (${esc((w.symbols||[]).length)})</option>`).join('');
    if(items.some(w => w.id === current)) box.value = current;
}

async function quickAddToWatchlist(symbol){
    const targetId = document.getElementById('watchlistTargetBox').value;
    if(!targetId){ alert('اختر أولًا القائمة المستهدفة من قسم قوائم المتابعة'); return; }
    const res = await fetch('/api/watchlists/add-symbol', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id: targetId, symbol})});
    const data = await res.json();
    if(data.error){ alert(data.error); return; }
    await refreshAlertsPanel(false);
}

async function createWatchlistFromForm(){
    const payload = {
        name: document.getElementById('watchlistNameBox').value.trim(),
        tf: document.getElementById('watchlistTfBox').value,
        interval_minutes: document.getElementById('watchlistIntervalBox').value,
        symbols: document.getElementById('watchlistSymbolsBox').value.trim(),
    };
    const res = await fetch('/api/watchlists', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
    const data = await res.json();
    if(data.error){ alert(data.error); return; }
    document.getElementById('watchlistNameBox').value='';
    document.getElementById('watchlistSymbolsBox').value='';
    await refreshAlertsPanel(false);
}

function fillWatchlistWithSelected(){
    if(!selectedSymbol){ alert('اختر سهمًا أولًا من الجدول'); return; }
    const box = document.getElementById('watchlistSymbolsBox');
    const current = box.value.trim();
    const items = current ? current.split(',').map(s=>s.trim().toUpperCase()).filter(Boolean) : [];
    if(!items.includes(selectedSymbol)) items.push(selectedSymbol);
    box.value = items.join(', ');
}

async function toggleWatchlist(id, enabled){
    await fetch('/api/watchlists/toggle', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id, enabled})});
    await refreshAlertsPanel(false);
}

async function runWatchlistNow(id){
    const res = await fetch('/api/watchlists/run', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id})});
    const data = await res.json();
    if(data.error){ alert(data.error); return; }
    await refreshAlertsPanel(false);
}

async function deleteWatchlist(id){
    await fetch('/api/watchlists?id='+encodeURIComponent(id), {method:'DELETE'});
    await refreshAlertsPanel(false);
}

function renderWatchlistsPanel(data){
    const watchlistsList = document.getElementById('watchlistsList');
    const summariesList = document.getElementById('summariesList');
    const watchlists = data.watchlists || [];
    const summaries = (data.summaries || []).slice(-10).reverse();
    watchlistsList.innerHTML='';
    summariesList.innerHTML='';

    refreshWatchlistTargetOptions(data);
    if(!watchlists.length){ watchlistsList.innerHTML='<div class="mini-item">لا توجد قوائم متابعة بعد</div>'; }
    for(const w of watchlists){
        const div = document.createElement('div');
        div.className='mini-item';
        div.innerHTML = `<div class="row"><strong>${esc(w.name)}</strong><span class="muted">${esc(w.tf)} | كل ${esc(w.interval_minutes)} دقيقة</span></div><div class="muted">${esc((w.symbols||[]).join(', '))}</div><div class="row"><span class="muted">آخر تشغيل: ${esc(fmtTs(w.last_run_at))}</span><span>${w.enabled ? 'مفعلة' : 'متوقفة'}</span></div><div class="row"><button class="success" onclick="runWatchlistNow('${w.id}')">تشغيل الآن</button><button class="secondary" onclick="toggleWatchlist('${w.id}', ${!w.enabled})">${w.enabled ? 'إيقاف' : 'تفعيل'}</button><button class="danger" onclick="deleteWatchlist('${w.id}')">حذف</button></div>`;
        watchlistsList.appendChild(div);
    }

    if(!summaries.length){ summariesList.innerHTML='<div class="mini-item">لا توجد ملخصات بعد</div>'; }
    for(const s of summaries){
        const rows = (s.rows || []).map(r => `<tr><td>${esc(r.symbol||'')}</td><td>${esc(r.company_name||'')}</td><td>${fmtNum(r.last_price)}</td><td class="${(r.change_pct||0)>0?'up':(r.change_pct||0)<0?'down':'flat'}">${r.change_pct===null||r.change_pct===undefined?'—':Number(r.change_pct).toFixed(2)+'%'}</td></tr>`).join('');
        const div = document.createElement('div');
        div.className='mini-item';
        div.innerHTML = `<div class="row"><strong>${esc(s.watchlist_name||'')}</strong><span class="muted">${esc(fmtTs(s.created_at))}</span></div><div class="table-wrap" style="max-height:260px;"><table class="summary-table"><thead><tr><th>الرمز</th><th>الاسم</th><th>آخر سعر</th><th>% التغير</th></tr></thead><tbody>${rows || '<tr><td colspan="4">لا توجد بيانات</td></tr>'}</tbody></table></div>`;
        summariesList.appendChild(div);
    }
}

async function refreshAlertsPanel(notifyNewEvents=false){
    const res = await fetch('/api/alerts');
    const data = await res.json();
    renderAlertsPanel(data, notifyNewEvents);
    renderWatchlistsPanel(data);
}

document.getElementById('searchBox').addEventListener('input', renderTable);
document.getElementById('sortBox').addEventListener('change', renderTable);
document.getElementById('chartTypeBox').addEventListener('change', ()=>{applyVisibilityOptions(); reloadSelectedChart();});
document.getElementById('barsLimitBox').addEventListener('change', ()=>{lastChartKey=null; reloadSelectedChart();});
document.getElementById('timeframeBox').addEventListener('change', ()=>{if(selectedRowEl) selectedRowEl.classList.remove('selected-row'); selectedRowEl=null; selectedSymbol=null; lastChartKey=null; resetInfoBoxes(); document.getElementById('alertTfBox').value=getTimeframe(); loadTable();});
document.getElementById('toggleEma20').addEventListener('change', applyVisibilityOptions);
document.getElementById('toggleEma50').addEventListener('change', applyVisibilityOptions);
document.getElementById('toggleRsi').addEventListener('change', applyVisibilityOptions);
document.getElementById('toggleMacd').addEventListener('change', applyVisibilityOptions);
document.getElementById('toggleVolume').addEventListener('change', applyVisibilityOptions);

buildCharts();
loadTable();
refreshAlertsPanel(false);
applyVisibilityOptions();
syncAlertValueState();
document.getElementById('alertTfBox').value = getTimeframe();
setInterval(()=>{ if(!document.hidden){ loadTable(); if(selectedSymbol){ reloadSelectedChart(); } refreshAlertsPanel(true); } }, 8000);
</script>
</body>
</html>
"""


MONITOR_PAGE = r"""
<!DOCTYPE html>
<html lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>متابعة التنبيهات والملخصات</title>
    <style>
        body { font-family: Arial, sans-serif; direction: rtl; background:#f5f7fb; margin:10px; }
        .card { background:#fff; border-radius:10px; padding:12px; margin-bottom:14px; box-shadow:0 2px 8px rgba(0,0,0,.08); }
        h1,h2 { color:#1f4e79; margin:0; }
        .row { display:flex; gap:8px; flex-wrap:wrap; justify-content:space-between; align-items:center; }
        .mini-item { border:1px solid #dfe5ee; border-radius:8px; padding:10px; background:#fafcff; margin-bottom:8px; }
        .muted { color:#6b7280; font-size:12px; }
        .ok { color:#1f7a3d; font-weight:bold; }
        .wait { color:#a16207; font-weight:bold; }
        .table-wrap { max-height:360px; overflow:auto; border:1px solid #e6ebf2; border-radius:8px; }
        table { width:100%; border-collapse:collapse; }
        th,td { border:1px solid #ddd; padding:8px; text-align:center; font-size:13px; }
        th { background:#1f4e79; color:#fff; position:sticky; top:0; }
        button { padding:8px 12px; border:0; border-radius:8px; background:#1f4e79; color:#fff; cursor:pointer; }
        button.success { background:#1f7a3d; }
        button.secondary { background:#5d6d7e; }
        input, select { min-height:42px; font-size:16px; padding:8px 10px; border:1px solid #ccc; border-radius:8px; background:#fff; min-width:160px; }
        .form-grid { display:grid; grid-template-columns: repeat(auto-fit,minmax(180px,1fr)); gap:10px; margin-top:10px; }
        .status-box { padding:10px; border-radius:8px; background:#eef4ff; color:#1f4e79; margin-top:10px; display:none; }
        .symbols-box { direction:ltr; text-align:left; font-family:Consolas, monospace; background:#f8fafc; border:1px solid #e5e7eb; border-radius:6px; padding:8px; }
    </style>
</head>
<body>
    <div class="row"><h1>صفحة متابعة التنبيهات والملخصات</h1><button onclick="location.href='/'">العودة للشارت</button></div>

    <div class="card">
        <div class="row"><h2>إدارة القوائم</h2><button class="secondary" onclick="loadMonitor()">تحديث الآن</button></div>
        <div class="form-grid">
            <input id="newWatchlistName" type="text" placeholder="اسم القائمة الجديدة">
            <select id="newWatchlistTf">
                <option value="1m">1m</option>
                <option value="15m">15m</option>
                <option value="1d">1d</option>
            </select>
            <input id="newWatchlistInterval" type="number" value="30" min="5" placeholder="الدورية بالدقائق">
            <button class="success" onclick="createWatchlistOnly()">إنشاء القائمة</button>
        </div>
        <div class="form-grid">
            <select id="watchlistSelectForAdd"></select>
            <input id="watchlistAddSymbol" type="text" inputmode="numeric" placeholder="رقم السهم مثل 2222">
            <button onclick="addTickerToWatchlist()">إضافة السهم للقائمة</button>
        </div>
        <div id="monitorStatus" class="status-box"></div>
        <div style="margin-top:12px;" id="watchlistsAdmin"></div>
    </div>

    <div class="card">
        <div class="row"><h2>قائمة التنبيهات النشطة</h2><button onclick="loadMonitor()">تحديث الآن</button></div>
        <div id="activeAlerts"></div>
    </div>

    <div class="card">
        <h2>آخر 10 ملخصات تم إرسالها</h2>
        <div id="lastSummaries"></div>
    </div>
<script>
function esc(v){ return String(v ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m])); }
function fmtTs(ts){ if(!ts) return '—'; try { return new Date(ts*1000).toLocaleString('ar-SA'); } catch(e){ return String(ts); } }
function fmtNum(v){ return (v===null||v===undefined||v==='') ? '—' : Number(v).toFixed(2); }
function normalizeTicker(v){ return String(v||'').replace(/[^0-9A-Za-z]/g,'').trim().toUpperCase(); }
function showStatus(msg, ok=true){ const box=document.getElementById('monitorStatus'); box.style.display='block'; box.style.background=ok?'#eefcf2':'#ffecec'; box.style.color=ok?'#166534':'#991b1b'; box.textContent=msg; }

function renderWatchlistsAdmin(data){
    const root = document.getElementById('watchlistsAdmin');
    const select = document.getElementById('watchlistSelectForAdd');
    const watchlists = data.watchlists || [];
    select.innerHTML = '<option value="">اختر القائمة</option>' + watchlists.map(w => `<option value="${esc(w.id)}">${esc(w.name)} (${esc(w.tf)})</option>`).join('');
    if(!watchlists.length){
        root.innerHTML = '<div class="mini-item">لا توجد قوائم متابعة بعد. أنشئ قائمة أولًا ثم أضف الأسهم برقم السهم.</div>';
        return;
    }
    root.innerHTML = watchlists.map(w => `
        <div class="mini-item">
            <div class="row"><strong>${esc(w.name)}</strong><span class="muted">${esc(w.tf)} | كل ${esc(w.interval_minutes)} دقيقة</span></div>
            <div class="muted">عدد الأسهم: ${(w.symbols||[]).length}</div>
            <div class="symbols-box">${esc((w.symbols||[]).join(', ') || 'لا توجد أسهم بعد')}</div>
        </div>
    `).join('');
}

async function createWatchlistOnly(){
    const payload = {
        name: document.getElementById('newWatchlistName').value.trim(),
        tf: document.getElementById('newWatchlistTf').value,
        interval_minutes: document.getElementById('newWatchlistInterval').value,
        symbols: []
    };
    if(!payload.name){ showStatus('أدخل اسم القائمة الجديدة', false); return; }
    const res = await fetch('/api/watchlists', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
    const data = await res.json();
    if(data.error){ showStatus(data.error, false); return; }
    document.getElementById('newWatchlistName').value='';
    showStatus('تم إنشاء القائمة بنجاح');
    await loadMonitor();
}

async function addTickerToWatchlist(){
    const id = document.getElementById('watchlistSelectForAdd').value;
    const symbol = normalizeTicker(document.getElementById('watchlistAddSymbol').value);
    if(!id){ showStatus('اختر القائمة أولًا', false); return; }
    if(!symbol){ showStatus('أدخل رقم السهم', false); return; }
    const res = await fetch('/api/watchlists/add-symbol', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id, symbol})});
    const data = await res.json();
    if(data.error){ showStatus(data.error, false); return; }
    document.getElementById('watchlistAddSymbol').value='';
    showStatus(`تمت إضافة السهم ${symbol} إلى القائمة`);
    await loadMonitor();
}

async function loadMonitor(){
    const res = await fetch('/api/alerts');
    const data = await res.json();
    const alerts = (data.alerts||[]).filter(a => a.enabled);
    const active = document.getElementById('activeAlerts');
    const summaries = document.getElementById('lastSummaries');
    active.innerHTML=''; summaries.innerHTML='';
    renderWatchlistsAdmin(data);
    if(!alerts.length){ active.innerHTML='<div class="mini-item">لا توجد تنبيهات نشطة</div>'; }
    alerts.forEach(a => {
        const ok = !!a.last_state;
        const title = `${a.symbol} | ${a.tf} | ${a.type}${a.value!==null && a.value!==undefined ? ' | '+a.value : ''}`;
        const div = document.createElement('div');
        div.className='mini-item';
        div.innerHTML = `<div class="row"><strong>${esc(title)}</strong><span class="${ok?'ok':'wait'}">${ok?'تحقق الشرط: نعم':'تحقق الشرط: لا'}</span></div><div class="row"><span class="muted">آخر تفعيل: ${esc(fmtTs(a.last_triggered_at))}</span><span class="muted">مرات التفعيل: ${a.trigger_count||0}</span></div>`;
        active.appendChild(div);
    });
    const last = (data.summaries||[]).slice(-10).reverse();
    if(!last.length){ summaries.innerHTML='<div class="mini-item">لا توجد ملخصات بعد</div>'; }
    last.forEach(s => {
        const rows = (s.rows||[]).map(r => `<tr><td>${esc(r.symbol||'')}</td><td>${esc(r.company_name||'')}</td><td>${fmtNum(r.last_price)}</td><td>${r.change_pct===null||r.change_pct===undefined?'—':Number(r.change_pct).toFixed(2)+'%'}</td></tr>`).join('');
        const div = document.createElement('div');
        div.className='mini-item';
        div.innerHTML = `<div class="row"><strong>${esc(s.watchlist_name||'')}</strong><span class="muted">${esc(fmtTs(s.created_at))}</span></div><div class="table-wrap"><table><thead><tr><th>الرمز</th><th>اسم الشركة</th><th>آخر سعر</th><th>% التغير</th></tr></thead><tbody>${rows || '<tr><td colspan="4">لا توجد بيانات</td></tr>'}</tbody></table></div>`;
        summaries.appendChild(div);
    });
}
loadMonitor();
setInterval(loadMonitor, 30000);
</script>
</body>
</html>
"""

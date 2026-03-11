from pathlib import Path
import re
import struct
import json
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE_1M = Path(r"C:\Users\user\Documents\LiveMetaStock\Intraday_1min\Saudi Stock Exchange-Tadawul")
BASE_15M = Path(r"C:\Users\user\Documents\LiveMetaStock\Intraday_15min\Saudi Stock Exchange-Tadawul")
BASE_DAILY = Path(r"C:\Users\user\Documents\LiveMetaStock\Daily\Saudi Stock Exchange-Tadawul")
COMPANIES_PATH = Path(__file__).with_name("companies.json")

RECORD_SIZE_EMASTER = 192
RECORD_SIZE_MASTER = 53
RECORD_SIZE_FDAT = 32
DAILY_RECORD_SIZE = 28
MAX_BARS_DEFAULT = 500
MAX_TABLE_ROWS = 2000

HTML_PAGE = r"""
<!DOCTYPE html>
<html lang="ar">
<head>
    <meta charset="UTF-8">
    <title>MetaStock Final Viewer</title>
    <script src="https://unpkg.com/lightweight-charts/dist/lightweight-charts.standalone.production.js"></script>
    <style>
        body {
            font-family: Arial, sans-serif;
            direction: rtl;
            background: #f5f7fb;
            margin: 20px;
        }
        h1 { margin-bottom: 10px; }
        .meta { margin-bottom: 15px; color: #444; }
        .error {
            background: #ffe7e7;
            color: #900;
            border: 1px solid #e0b4b4;
            padding: 10px;
            margin-bottom: 15px;
            border-radius: 6px;
            white-space: pre-wrap;
            display: none;
        }
        .layout {
            display: grid;
            grid-template-columns: 1fr;
            gap: 18px;
        }
        .card {
            background: white;
            border-radius: 10px;
            padding: 14px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        .top-info {
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 10px;
            align-items: center;
        }
        .pill {
            background: #eef4ff;
            color: #1f4e79;
            padding: 8px 12px;
            border-radius: 999px;
            font-size: 14px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 9px;
            text-align: center;
            font-size: 13px;
        }
        th {
            background: #1f4e79;
            color: white;
            position: sticky;
            top: 0;
            z-index: 1;
        }
        tr:nth-child(even) { background: #f9fbff; }
        tr.clickable { cursor: pointer; }
        tr.clickable:hover { background: #eef5ff !important; }
        .up { color: green; font-weight: bold; }
        .down { color: red; font-weight: bold; }
        .flat { color: #333; font-weight: bold; }
        #chartMain { width: 100%; height: 520px; }
        #chartRsi { width: 100%; height: 180px; margin-top: 12px; }
        #chartMacd { width: 100%; height: 220px; margin-top: 12px; }
        .selected-row { outline: 2px solid #1f4e79; outline-offset: -2px; }
        .subtle { color: #666; font-size: 13px; }
        .toolbar {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            align-items: center;
            margin-bottom: 12px;
        }
        .toolbar-group {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            align-items: center;
        }
        input[type="text"], select {
            padding: 8px 10px;
            border: 1px solid #ccc;
            border-radius: 8px;
            min-width: 160px;
            background: white;
        }
        button {
            padding: 8px 12px;
            border: 0;
            border-radius: 8px;
            background: #1f4e79;
            color: white;
            cursor: pointer;
        }
        .table-wrap {
            max-height: 620px;
            overflow: auto;
            border-radius: 8px;
        }
        .indicator-title {
            margin-top: 8px;
            margin-bottom: 6px;
            font-size: 13px;
            color: #555;
        }
        label.chk {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: #f7f9fc;
            border: 1px solid #dfe5ee;
            padding: 6px 10px;
            border-radius: 8px;
            font-size: 13px;
        }
    </style>
</head>
<body>
    <h1>عرض الأسهم من MetaStock مع المؤشرات الفنية</h1>
    <div class="meta">يدعم 1 دقيقة و15 دقيقة واليومي، مع إمكانية إخفاء/إظهار المتوسطات والمؤشرات</div>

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
                            <th>الملف</th>
                            <th>الرمز</th>
                            <th>اسم الشركة</th>
                            <th>التاريخ</th>
                            <th>الوقت</th>
                            <th>الافتتاح</th>
                            <th>الأعلى</th>
                            <th>الأدنى</th>
                            <th>الإغلاق</th>
                            <th>الحجم</th>
                            <th>الاتجاه</th>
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
                <select id="chartTypeBox">
                    <option value="candles">شموع</option>
                    <option value="line">خطي</option>
                </select>

                <select id="barsLimitBox">
                    <option value="200">200 شمعة</option>
                    <option value="500" selected>500 شمعة</option>
                    <option value="1000">1000 شمعة</option>
                    <option value="2000">2000 شمعة</option>
                </select>

                <div class="toolbar-group">
                    <label class="chk"><input type="checkbox" id="toggleEma20" checked> EMA 20</label>
                    <label class="chk"><input type="checkbox" id="toggleEma50" checked> EMA 50</label>
                    <label class="chk"><input type="checkbox" id="toggleRsi" checked> RSI</label>
                    <label class="chk"><input type="checkbox" id="toggleMacd" checked> MACD</label>
                    <label class="chk"><input type="checkbox" id="toggleVolume" checked> Volume</label>
                </div>

                <button onclick="reloadSelectedChart()">تحديث الشارت</button>
            </div>

            <div id="chartMain"></div>
            <div id="rsiBlock">
                <div class="indicator-title">RSI 14</div>
                <div id="chartRsi"></div>
            </div>
            <div id="macdBlock">
                <div class="indicator-title">MACD 12,26,9</div>
                <div id="chartMacd"></div>
            </div>
            <div class="subtle" id="chartHint">اختر سهمًا من الجدول لعرض الشارت</div>
        </div>
    </div>

    <script>
        let allRows = [];
        let selectedSymbol = null;
        let selectedRowEl = null;
        let loadingTable = false;
        let lastChartKey = null;

        let mainChart = null;
        let rsiChart = null;
        let macdChart = null;

        let candleSeries = null;
        let lineSeries = null;
        let volumeSeries = null;
        let ema20Series = null;
        let ema50Series = null;

        let rsiSeries = null;
        let rsi70Series = null;
        let rsi30Series = null;

        let macdSeries = null;
        let macdSignalSeries = null;
        let macdHistSeries = null;

        function showError(msg) {
            const box = document.getElementById('errorBox');
            box.style.display = 'block';
            box.textContent = msg;
        }

        function hideError() {
            const box = document.getElementById('errorBox');
            box.style.display = 'none';
            box.textContent = '';
        }

        function directionInfo(row) {
            if (row.close > row.open) return ['up', 'صاعد'];
            if (row.close < row.open) return ['down', 'هابط'];
            return ['flat', '—'];
        }

        function getTimeframe() {
            return document.getElementById('timeframeBox').value;
        }

        function resetInfoBoxes() {
            document.getElementById('infoSymbol').textContent = '—';
            document.getElementById('infoName').textContent = '—';
            document.getElementById('infoClose').textContent = '—';
            document.getElementById('infoTime').textContent = '—';
            document.getElementById('infoBars').textContent = '—';
            document.getElementById('infoRsi').textContent = '—';
            document.getElementById('infoMacd').textContent = '—';
            document.getElementById('infoMacdSignal').textContent = '—';
            document.getElementById('infoMacdHist').textContent = '—';
        }

        function buildCharts() {
            const mainEl = document.getElementById('chartMain');
            const rsiEl = document.getElementById('chartRsi');
            const macdEl = document.getElementById('chartMacd');

            mainEl.innerHTML = '';
            rsiEl.innerHTML = '';
            macdEl.innerHTML = '';

            mainChart = LightweightCharts.createChart(mainEl, {
                width: mainEl.clientWidth,
                height: 520,
                layout: {
                    background: { color: '#ffffff' },
                    textColor: '#222'
                },
                grid: {
                    vertLines: { color: '#f0f3fa' },
                    horzLines: { color: '#f0f3fa' }
                },
                rightPriceScale: { borderColor: '#ddd' },
                timeScale: {
                    borderColor: '#ddd',
                    timeVisible: true,
                    secondsVisible: false,
                    rightOffset: 5,
                    barSpacing: 8
                }
            });

            candleSeries = mainChart.addSeries(LightweightCharts.CandlestickSeries, {
                upColor: '#16a34a',
                downColor: '#dc2626',
                borderVisible: true,
                wickUpColor: '#16a34a',
                wickDownColor: '#dc2626',
                borderUpColor: '#16a34a',
                borderDownColor: '#dc2626'
            });

            lineSeries = mainChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 2,
                color: '#1f4e79'
            });

            ema20Series = mainChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 2,
                color: '#f59e0b'
            });

            ema50Series = mainChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 2,
                color: '#7c3aed'
            });

            volumeSeries = mainChart.addSeries(LightweightCharts.HistogramSeries, {
                priceFormat: { type: 'volume' },
                priceScaleId: ''
            });

            volumeSeries.priceScale().applyOptions({
                scaleMargins: { top: 0.8, bottom: 0 }
            });

            candleSeries.applyOptions({ visible: true });
            lineSeries.applyOptions({ visible: false });

            rsiChart = LightweightCharts.createChart(rsiEl, {
                width: rsiEl.clientWidth,
                height: 180,
                layout: {
                    background: { color: '#ffffff' },
                    textColor: '#222'
                },
                grid: {
                    vertLines: { color: '#f0f3fa' },
                    horzLines: { color: '#f0f3fa' }
                },
                rightPriceScale: { borderColor: '#ddd' },
                timeScale: {
                    borderColor: '#ddd',
                    timeVisible: true,
                    secondsVisible: false
                }
            });

            rsiSeries = rsiChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 2,
                color: '#2563eb'
            });

            rsi70Series = rsiChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 1,
                color: '#dc2626'
            });

            rsi30Series = rsiChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 1,
                color: '#16a34a'
            });

            macdChart = LightweightCharts.createChart(macdEl, {
                width: macdEl.clientWidth,
                height: 220,
                layout: {
                    background: { color: '#ffffff' },
                    textColor: '#222'
                },
                grid: {
                    vertLines: { color: '#f0f3fa' },
                    horzLines: { color: '#f0f3fa' }
                },
                rightPriceScale: { borderColor: '#ddd' },
                timeScale: {
                    borderColor: '#ddd',
                    timeVisible: true,
                    secondsVisible: false
                }
            });

            macdSeries = macdChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 2,
                color: '#2563eb'
            });

            macdSignalSeries = macdChart.addSeries(LightweightCharts.LineSeries, {
                lineWidth: 2,
                color: '#f59e0b'
            });

            macdHistSeries = macdChart.addSeries(LightweightCharts.HistogramSeries, {});

            window.addEventListener('resize', () => {
                if (mainChart) mainChart.applyOptions({ width: mainEl.clientWidth });
                if (rsiChart) rsiChart.applyOptions({ width: rsiEl.clientWidth });
                if (macdChart) macdChart.applyOptions({ width: macdEl.clientWidth });
            });
        }

        function applyVisibilityOptions() {
            const showEma20 = document.getElementById('toggleEma20').checked;
            const showEma50 = document.getElementById('toggleEma50').checked;
            const showRsi = document.getElementById('toggleRsi').checked;
            const showMacd = document.getElementById('toggleMacd').checked;
            const showVolume = document.getElementById('toggleVolume').checked;
            const chartType = document.getElementById('chartTypeBox').value;

            ema20Series.applyOptions({ visible: showEma20 });
            ema50Series.applyOptions({ visible: showEma50 });
            volumeSeries.applyOptions({ visible: showVolume });

            candleSeries.applyOptions({ visible: chartType === 'candles' });
            lineSeries.applyOptions({ visible: chartType === 'line' });

            document.getElementById('rsiBlock').style.display = showRsi ? 'block' : 'none';
            document.getElementById('macdBlock').style.display = showMacd ? 'block' : 'none';
        }

        async function loadTable() {
            if (loadingTable) return;
            loadingTable = true;

            try {
                const tf = getTimeframe();
                const res = await fetch('/api/data?tf=' + encodeURIComponent(tf));
                const data = await res.json();

                if (data.error) {
                    showError(data.error);
                    return;
                }

                hideError();
                allRows = data.rows || [];
                renderTable();
            } catch (e) {
                showError('فشل تحميل الجدول: ' + e);
            } finally {
                loadingTable = false;
            }
        }

        function renderTable() {
            const tbody = document.getElementById('rows');
            const search = document.getElementById('searchBox').value.trim().toLowerCase();
            const sortValue = document.getElementById('sortBox').value;
            tbody.innerHTML = '';

            let filtered = allRows.filter(row => {
                const s1 = (row.symbol || '').toLowerCase();
                const s2 = (row.company_name || '').toLowerCase();
                return !search || s1.includes(search) || s2.includes(search);
            });

            if (sortValue === 'close_desc') {
                filtered.sort((a, b) => b.close - a.close);
            } else if (sortValue === 'close_asc') {
                filtered.sort((a, b) => a.close - b.close);
            } else if (sortValue === 'volume_desc') {
                filtered.sort((a, b) => b.volume - a.volume);
            } else if (sortValue === 'time_desc') {
                filtered.sort((a, b) => (`${b.date} ${b.time}`).localeCompare(`${a.date} ${a.time}`));
            } else {
                filtered.sort((a, b) => (a.symbol || '').localeCompare(b.symbol || ''));
            }

            for (const row of filtered) {
                const [directionClass, directionText] = directionInfo(row);
                const tr = document.createElement('tr');
                tr.className = 'clickable';

                if (selectedSymbol && selectedSymbol === row.symbol) {
                    tr.classList.add('selected-row');
                    selectedRowEl = tr;
                }

                tr.innerHTML = `
                    <td>${row.file}</td>
                    <td>${row.symbol ?? ''}</td>
                    <td>${row.company_name ?? ''}</td>
                    <td>${row.date}</td>
                    <td>${row.time}</td>
                    <td>${row.open.toFixed(2)}</td>
                    <td>${row.high.toFixed(2)}</td>
                    <td>${row.low.toFixed(2)}</td>
                    <td>${row.close.toFixed(2)}</td>
                    <td>${row.volume}</td>
                    <td class="${directionClass}">${directionText}</td>
                `;

                tr.onclick = () => {
                    if (!row.symbol) {
                        showError('هذا الصف لا يحتوي على رمز سهم صالح');
                        return;
                    }

                    if (selectedRowEl) selectedRowEl.classList.remove('selected-row');
                    selectedRowEl = tr;
                    selectedRowEl.classList.add('selected-row');
                    loadChart(row.symbol);
                };

                tbody.appendChild(tr);
            }
        }

        async function loadChart(symbol) {
            try {
                if (!symbol || symbol === 'null' || symbol === 'undefined') {
                    showError('لا يوجد رمز سهم صالح لهذا الصف');
                    return;
                }

                selectedSymbol = symbol;
                const limit = document.getElementById('barsLimitBox').value;
                const tf = getTimeframe();
                const currentChartKey = `${symbol}|${tf}|${limit}`;
                const shouldFit = currentChartKey !== lastChartKey;

                const res = await fetch('/api/bars?symbol=' + encodeURIComponent(symbol) + '&limit=' + encodeURIComponent(limit) + '&tf=' + encodeURIComponent(tf));
                const data = await res.json();

                if (data.error) {
                    showError(data.error);
                    return;
                }

                hideError();

                const bars = data.bars || [];
                const companyName = data.company_name || '';
                const indicators = data.indicators || {};

                if (!bars.length) {
                    showError('لا توجد شموع لهذا السهم');
                    return;
                }

                if (!mainChart || !rsiChart || !macdChart) {
                    buildCharts();
                }

                const candleData = bars.map(b => ({
                    time: b.time_key,
                    open: b.open,
                    high: b.high,
                    low: b.low,
                    close: b.close
                }));

                const lineData = bars.map(b => ({
                    time: b.time_key,
                    value: b.close
                }));

                const volumeData = bars.map(b => ({
                    time: b.time_key,
                    value: b.volume,
                    color: b.close >= b.open ? 'rgba(0,150,0,0.5)' : 'rgba(200,0,0,0.5)'
                }));

                const ema20Data = bars.filter(b => b.ema20 !== null).map(b => ({ time: b.time_key, value: b.ema20 }));
                const ema50Data = bars.filter(b => b.ema50 !== null).map(b => ({ time: b.time_key, value: b.ema50 }));

                const rsiData = bars.filter(b => b.rsi14 !== null).map(b => ({ time: b.time_key, value: b.rsi14 }));
                const rsi70Data = bars.map(b => ({ time: b.time_key, value: 70 }));
                const rsi30Data = bars.map(b => ({ time: b.time_key, value: 30 }));

                const macdData = bars.filter(b => b.macd !== null).map(b => ({ time: b.time_key, value: b.macd }));
                const macdSignalData = bars.filter(b => b.macd_signal !== null).map(b => ({ time: b.time_key, value: b.macd_signal }));
                const macdHistData = bars.filter(b => b.macd_hist !== null).map(b => ({
                    time: b.time_key,
                    value: b.macd_hist,
                    color: b.macd_hist >= 0 ? 'rgba(0,150,0,0.5)' : 'rgba(200,0,0,0.5)'
                }));

                candleSeries.setData(candleData);
                lineSeries.setData(lineData);
                volumeSeries.setData(volumeData);
                ema20Series.setData(ema20Data);
                ema50Series.setData(ema50Data);

                rsiSeries.setData(rsiData);
                rsi70Series.setData(rsi70Data);
                rsi30Series.setData(rsi30Data);

                macdSeries.setData(macdData);
                macdSignalSeries.setData(macdSignalData);
                macdHistSeries.setData(macdHistData);

                applyVisibilityOptions();

                if (shouldFit) {
                    mainChart.timeScale().fitContent();
                    rsiChart.timeScale().fitContent();
                    macdChart.timeScale().fitContent();
                    lastChartKey = currentChartKey;
                }

                const last = bars[bars.length - 1];
                document.getElementById('infoSymbol').textContent = symbol || '—';
                document.getElementById('infoName').textContent = companyName || '—';
                document.getElementById('infoClose').textContent = last.close.toFixed(2);
                document.getElementById('infoTime').textContent = `${last.date} ${last.time}`;
                document.getElementById('infoBars').textContent = bars.length;
                document.getElementById('infoRsi').textContent = indicators.last_rsi14 ?? '—';
                document.getElementById('infoMacd').textContent = indicators.last_macd ?? '—';
                document.getElementById('infoMacdSignal').textContent = indicators.last_macd_signal ?? '—';
                document.getElementById('infoMacdHist').textContent = indicators.last_macd_hist ?? '—';
                document.getElementById('chartHint').textContent = 'الفجوات الزمنية محفوظة كما هي';
            } catch (e) {
                showError('فشل تحميل الشارت: ' + e);
            }
        }

        function reloadSelectedChart() {
            if (selectedSymbol) {
                loadChart(selectedSymbol);
            }
        }

        document.getElementById('searchBox').addEventListener('input', renderTable);
        document.getElementById('sortBox').addEventListener('change', renderTable);
        document.getElementById('chartTypeBox').addEventListener('change', () => {
            applyVisibilityOptions();
            reloadSelectedChart();
        });
        document.getElementById('barsLimitBox').addEventListener('change', () => {
            lastChartKey = null;
            reloadSelectedChart();
        });

        document.getElementById('timeframeBox').addEventListener('change', () => {
            if (selectedRowEl) selectedRowEl.classList.remove('selected-row');
            selectedRowEl = null;
            selectedSymbol = null;
            lastChartKey = null;
            resetInfoBoxes();
            loadTable();
        });

        document.getElementById('toggleEma20').addEventListener('change', applyVisibilityOptions);
        document.getElementById('toggleEma50').addEventListener('change', applyVisibilityOptions);
        document.getElementById('toggleRsi').addEventListener('change', applyVisibilityOptions);
        document.getElementById('toggleMacd').addEventListener('change', applyVisibilityOptions);
        document.getElementById('toggleVolume').addEventListener('change', applyVisibilityOptions);

        buildCharts();
        loadTable();
        applyVisibilityOptions();

        setInterval(() => {
            if (!document.hidden) {
                loadTable();
                if (selectedSymbol) {
                    reloadSelectedChart();
                }
            }
        }, 8000);
    </script>
</body>
</html>
"""

INDEX_CACHE = {}


def get_base_for_tf(tf: str) -> Path:
    if tf == "15m":
        return BASE_15M
    if tf == "1d":
        return BASE_DAILY
    return BASE_1M


def get_emaster_path_for_tf(tf: str) -> Path:
    return get_base_for_tf(tf) / "EMASTER"


def get_master_path_for_tf(tf: str) -> Path:
    return get_base_for_tf(tf) / "MASTER"


def load_company_names():
    if not COMPANIES_PATH.exists():
        return {}
    try:
        raw = json.loads(COMPANIES_PATH.read_text(encoding="utf-8"))
        out = {}
        for k, v in raw.items():
            out[normalize_symbol(k)] = str(v).strip()
        return out
    except Exception:
        return {}


def normalize_symbol(symbol: str) -> str:
    s = (symbol or "").strip().upper()
    if s.endswith(".SR"):
        s = s[:-3]
    return s


def clean_symbol_field(b: bytes) -> str:
    if not b:
        return ""
    b = b.split(b"\x00", 1)[0]
    text = b.decode("latin-1", errors="ignore")
    text = "".join(ch for ch in text if ch.isprintable())
    return text.strip().strip("\x00").strip()


def clean_name_field(b: bytes) -> str:
    if not b:
        return ""
    b = b.split(b"\x00", 1)[0]

    for enc in ("cp1256", "windows-1256", "latin-1"):
        try:
            text = b.decode(enc, errors="ignore")
            text = "".join(ch for ch in text if ch.isprintable() or ch.isspace())
            text = text.strip().strip("\x00").strip()
            if text:
                return text
        except Exception:
            pass

    return ""


def mbf32_to_float(b: bytes) -> float:
    if len(b) != 4:
        return 0.0
    if b == b"\x00\x00\x00\x00":
        return 0.0

    ba = bytearray(b)
    man = struct.unpack("<H", ba[2:4])[0]
    if man == 0:
        return 0.0

    exp = (man & 0xFF00) - 0x0200
    man = (man & 0x007F) | ((man << 8) & 0x8000)
    man |= (exp >> 1)

    out = bytes([ba[0], ba[1], man & 0xFF, (man >> 8) & 0xFF])
    return struct.unpack("<f", out)[0]


def fmt_time(v: float) -> str:
    n = int(round(v))
    s = str(n).zfill(6)
    return f"{s[0:2]}:{s[2:4]}:{s[4:6]}"


def fmt_date(v: float) -> str:
    n = int(round(v))
    s = str(n)
    if len(s) == 7 and s[0].isdigit():
        c = int(s[0])
        yy = int(s[1:3])
        mm = s[3:5]
        dd = s[5:7]
        year = 1900 + (c * 100) + yy
        return f"{year:04d}-{mm}-{dd}"
    return s


def fmt_daily_date(v: float) -> str:
    n = int(round(v))
    s = str(n).zfill(7)
    c = int(s[0])
    yy = int(s[1:3])
    mm = s[3:5]
    dd = s[5:7]
    year = 1900 + (c * 100) + yy
    return f"{year:04d}-{mm}-{dd}"


def date_to_time_key(date_str: str, time_str: str, tf: str) -> int:
    if tf == "1d":
        dt = datetime.strptime(f"{date_str} 00:00:00", "%Y-%m-%d %H:%M:%S")
    else:
        dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
    dt = dt + timedelta(hours=3)
    return int(dt.timestamp())


def parse_emaster_records(path: Path):
    if not path.exists():
        return []

    data = path.read_bytes()
    if len(data) < RECORD_SIZE_EMASTER * 2:
        return []

    records = []
    total = len(data) // RECORD_SIZE_EMASTER

    for i in range(1, total):
        rec = data[i * RECORD_SIZE_EMASTER:(i + 1) * RECORD_SIZE_EMASTER]
        if len(rec) < RECORD_SIZE_EMASTER:
            continue

        file_no = rec[2]
        symbol = normalize_symbol(clean_symbol_field(rec[11:25]))
        company_name = clean_name_field(rec[32:48])

        if not symbol:
            continue

        if not company_name:
            company_name = symbol

        records.append({
            "file_no": int(file_no),
            "symbol": symbol,
            "company_name": company_name,
        })

    return records


def parse_master_records(path: Path):
    if not path.exists():
        return []

    data = path.read_bytes()
    if len(data) < RECORD_SIZE_MASTER * 2:
        return []

    records = []
    total = len(data) // RECORD_SIZE_MASTER

    for i in range(1, total):
        rec = data[i * RECORD_SIZE_MASTER:(i + 1) * RECORD_SIZE_MASTER]
        if len(rec) < RECORD_SIZE_MASTER:
            continue

        file_no = rec[0]
        company_name = clean_name_field(rec[7:23])
        symbol = normalize_symbol(clean_symbol_field(rec[36:50]))

        if not symbol:
            continue

        if not company_name:
            company_name = symbol

        records.append({
            "file_no": int(file_no),
            "symbol": symbol,
            "company_name": company_name,
        })

    return records


def load_index_records(tf: str):
    if tf in INDEX_CACHE:
        return INDEX_CACHE[tf]

    emaster_path = get_emaster_path_for_tf(tf)
    master_path = get_master_path_for_tf(tf)

    records = parse_emaster_records(emaster_path)
    source = "EMASTER"

    if not records:
        records = parse_master_records(master_path)
        source = "MASTER"

    by_file = {}
    by_symbol = {}

    for row in records:
        file_no = row["file_no"]
        symbol = normalize_symbol(row["symbol"])
        company_name = row["company_name"] or symbol

        by_file[file_no] = {
            "symbol": symbol,
            "company_name": company_name,
        }
        by_symbol[symbol] = {
            "file_no": file_no,
            "company_name": company_name,
        }

    payload = {
        "source": source if records else None,
        "records": records,
        "by_file": by_file,
        "by_symbol": by_symbol,
    }

    INDEX_CACHE[tf] = payload
    return payload


def get_symbol_for_f_number(f_number: int, tf: str):
    idx = load_index_records(tf)
    row = idx["by_file"].get(int(f_number))
    if row:
        return row["symbol"]
    return None


def get_company_name_for_symbol(symbol: str, tf: str):
    symbol = normalize_symbol(symbol)
    idx = load_index_records(tf)

    row = idx["by_symbol"].get(symbol)
    if row and row.get("company_name"):
        return row["company_name"]

    company_names = load_company_names()
    return company_names.get(symbol, symbol or "")


def get_file_for_symbol(symbol: str, tf: str):
    symbol = normalize_symbol(symbol)
    idx = load_index_records(tf)
    base = get_base_for_tf(tf)

    row = idx["by_symbol"].get(symbol)
    if row:
        f_number = row.get("file_no")
        if f_number is not None:
            candidate = base / f"F{int(f_number)}.DAT"
            if candidate.exists():
                return candidate

    files = sorted(
        [p for p in base.glob("F*.DAT") if re.fullmatch(r"F\d+\.DAT", p.name, re.IGNORECASE)],
        key=lambda p: int(re.findall(r"\d+", p.stem)[0])
    )

    for f in files:
        try:
            f_number = int(re.findall(r"\d+", f.stem)[0])
            s = get_symbol_for_f_number(f_number, tf)
            if normalize_symbol(s) == symbol:
                return f
        except Exception:
            pass

    return None


def ema(values, period):
    out = [None] * len(values)
    if len(values) < period:
        return out

    alpha = 2 / (period + 1)
    sma = sum(values[:period]) / period
    out[period - 1] = sma
    prev = sma

    for i in range(period, len(values)):
        prev = (values[i] * alpha) + (prev * (1 - alpha))
        out[i] = prev
    return out


def rsi(values, period=14):
    out = [None] * len(values)
    if len(values) <= period:
        return out

    gains = []
    losses = []
    for i in range(1, period + 1):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0))
        losses.append(abs(min(change, 0)))

    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period

    if avg_loss == 0:
        out[period] = 100.0
    else:
        rs = avg_gain / avg_loss
        out[period] = 100 - (100 / (1 + rs))

    for i in range(period + 1, len(values)):
        change = values[i] - values[i - 1]
        gain = max(change, 0)
        loss = abs(min(change, 0))

        avg_gain = ((avg_gain * (period - 1)) + gain) / period
        avg_loss = ((avg_loss * (period - 1)) + loss) / period

        if avg_loss == 0:
            out[i] = 100.0
        else:
            rs = avg_gain / avg_loss
            out[i] = 100 - (100 / (1 + rs))
    return out


def macd(values, fast=12, slow=26, signal=9):
    ema_fast = ema(values, fast)
    ema_slow = ema(values, slow)

    macd_line = [None] * len(values)
    for i in range(len(values)):
        if ema_fast[i] is not None and ema_slow[i] is not None:
            macd_line[i] = ema_fast[i] - ema_slow[i]

    macd_clean = [x if x is not None else 0 for x in macd_line]
    signal_line = ema(macd_clean, signal)

    hist = [None] * len(values)
    for i in range(len(values)):
        if macd_line[i] is not None and signal_line[i] is not None:
            hist[i] = macd_line[i] - signal_line[i]

    return macd_line, signal_line, hist


def add_indicators_to_bars(bars):
    if not bars:
        return bars, {}

    closes = [b["close"] for b in bars]

    ema20 = ema(closes, 20)
    ema50 = ema(closes, 50)
    rsi14 = rsi(closes, 14)
    macd_line, signal_line, hist = macd(closes, 12, 26, 9)

    for i, b in enumerate(bars):
        b["ema20"] = round(ema20[i], 4) if ema20[i] is not None else None
        b["ema50"] = round(ema50[i], 4) if ema50[i] is not None else None
        b["rsi14"] = round(rsi14[i], 4) if rsi14[i] is not None else None
        b["macd"] = round(macd_line[i], 4) if macd_line[i] is not None else None
        b["macd_signal"] = round(signal_line[i], 4) if signal_line[i] is not None else None
        b["macd_hist"] = round(hist[i], 4) if hist[i] is not None else None

    last = bars[-1]
    indicators = {
        "last_rsi14": last["rsi14"],
        "last_macd": last["macd"],
        "last_macd_signal": last["macd_signal"],
        "last_macd_hist": last["macd_hist"],
    }
    return bars, indicators


def parse_daily_bars(file_path: Path):
    data = file_path.read_bytes()
    total_records = len(data) // DAILY_RECORD_SIZE
    if total_records <= 1:
        return []

    bars = []
    for i in range(1, total_records):
        rec = data[i * DAILY_RECORD_SIZE:(i + 1) * DAILY_RECORD_SIZE]
        chunks = [rec[j:j+4] for j in range(0, DAILY_RECORD_SIZE, 4)]
        vals = [mbf32_to_float(c) for c in chunks]

        try:
            date_str = fmt_daily_date(vals[0])
            time_key = date_to_time_key(date_str, "00:00:00", "1d")
        except Exception:
            continue

        bars.append({
            "date": date_str,
            "time": "00:00:00",
            "time_key": time_key,
            "open": vals[1],
            "high": vals[2],
            "low": vals[3],
            "close": vals[4],
            "volume": int(round(vals[5])),
        })
    return bars


def read_last_bar_daily(file_path: Path):
    bars = parse_daily_bars(file_path)
    return bars[-1] if bars else None


def parse_all_bars(file_path: Path, tf: str):
    if tf == "1d":
        return parse_daily_bars(file_path)

    data = file_path.read_bytes()
    total_records = len(data) // RECORD_SIZE_FDAT
    if total_records <= 1:
        return []

    bars = []
    for i in range(1, total_records):
        rec = data[i * RECORD_SIZE_FDAT:(i + 1) * RECORD_SIZE_FDAT]
        chunks = [rec[j:j+4] for j in range(0, 32, 4)]
        vals = [mbf32_to_float(c) for c in chunks]

        date_str = fmt_date(vals[0])
        time_str = fmt_time(vals[1])

        try:
            time_key = date_to_time_key(date_str, time_str, tf)
        except Exception:
            continue

        bars.append({
            "date": date_str,
            "time": time_str,
            "time_key": time_key,
            "open": vals[2],
            "high": vals[3],
            "low": vals[4],
            "close": vals[5],
            "volume": int(round(vals[6])),
        })
    return bars


def read_last_bar_fast(file_path: Path, tf: str):
    if tf == "1d":
        return read_last_bar_daily(file_path)

    data = file_path.read_bytes()
    total_records = len(data) // RECORD_SIZE_FDAT
    if total_records <= 1:
        return None

    last_rec = data[(total_records - 1) * RECORD_SIZE_FDAT: total_records * RECORD_SIZE_FDAT]
    chunks = [last_rec[j:j+4] for j in range(0, 32, 4)]
    vals = [mbf32_to_float(c) for c in chunks]

    return {
        "date": fmt_date(vals[0]),
        "time": fmt_time(vals[1]),
        "open": vals[2],
        "high": vals[3],
        "low": vals[4],
        "close": vals[5],
        "volume": int(round(vals[6])),
    }


def load_market_data(tf: str):
    base = get_base_for_tf(tf)

    if not base.exists():
        return {"error": f"المجلد غير موجود:\n{base}"}

    files = sorted(
        [p for p in base.glob("F*.DAT") if re.fullmatch(r"F\d+\.DAT", p.name, re.IGNORECASE)],
        key=lambda p: int(re.findall(r"\d+", p.stem)[0])
    )

    if not files:
        return {"error": f"لم يتم العثور على ملفات F*.DAT داخل:\n{base}"}

    idx = load_index_records(tf)
    if not idx["records"]:
        return {"error": f"تعذر قراءة أسماء الشركات والرموز من EMASTER / MASTER داخل:\n{base}"}

    rows = []
    for f in files[:MAX_TABLE_ROWS]:
        try:
            f_number = int(re.findall(r"\d+", f.stem)[0])
            symbol = get_symbol_for_f_number(f_number, tf)
            last_bar = read_last_bar_fast(f, tf)
            if not last_bar:
                continue

            company_name = get_company_name_for_symbol(symbol, tf) if symbol else ""

            rows.append({
                "file": f.name,
                "symbol": symbol,
                "company_name": company_name,
                **last_bar,
            })
        except Exception:
            pass

    return {
        "rows": rows,
        "count": len(rows),
        "base": str(base),
        "tf": tf,
        "index_source": idx["source"],
    }


def load_symbol_bars(symbol: str, limit: int, tf: str):
    if not symbol:
        return {"error": "لم يتم إرسال رمز السهم"}

    symbol = normalize_symbol(symbol)
    file_path = get_file_for_symbol(symbol, tf)
    if not file_path:
        return {"error": f"لم يتم العثور على ملف للسهم {symbol} على فاصل {tf}"}

    bars = parse_all_bars(file_path, tf)
    if limit > 0:
        bars = bars[-limit:]

    bars, indicators = add_indicators_to_bars(bars)

    return {
        "symbol": symbol,
        "company_name": get_company_name_for_symbol(symbol, tf),
        "file": file_path.name,
        "tf": tf,
        "bars": bars,
        "indicators": indicators,
    }


class Handler(BaseHTTPRequestHandler):
    def safe_write(self, payload: bytes):
        try:
            self.wfile.write(payload)
        except (ConnectionAbortedError, BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/":
            payload = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.safe_write(payload)
            return

        if parsed.path == "/api/data":
            qs = parse_qs(parsed.query)
            tf = qs.get("tf", ["1m"])[0]
            payload = json.dumps(load_market_data(tf), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.safe_write(payload)
            return

        if parsed.path == "/api/bars":
            qs = parse_qs(parsed.query)
            symbol = qs.get("symbol", [""])[0]
            tf = qs.get("tf", ["1m"])[0]
            try:
                limit = int(qs.get("limit", [str(MAX_BARS_DEFAULT)])[0])
            except Exception:
                limit = MAX_BARS_DEFAULT

            payload = json.dumps(load_symbol_bars(symbol, limit, tf), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.safe_write(payload)
            return

        self.send_response(404)
        self.end_headers()


if __name__ == "__main__":
    host = "0.0.0.0"
    port = 8000
    print(f"BASE 1M = {BASE_1M}")
    print(f"BASE 15M = {BASE_15M}")
    print(f"BASE DAILY = {BASE_DAILY}")
    print(f"Server running on http://0.0.0.0:{port}")
    HTTPServer((host, port), Handler).serve_forever()

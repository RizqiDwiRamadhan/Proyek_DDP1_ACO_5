/* Jalankan: node uji_notifikasi.js (opsional, memerlukan Node.js). */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(__dirname + '/notifikasi_obat.js', 'utf8');
const jeda = () => new Promise(resolve => setImmediate(resolve));

async function uji({worker, secure = true, permission = 'granted'}) {
    const panggilan = {worker:0, desktop:0, daftar:0};
    const status = {};
    const izin = {after() {}};
    const stop = {};
    const panel = {isConnected:true, querySelector(s) {
        return {'[data-status]':status, '[data-izin]':izin, '[data-stop]':stop}[s];
    }};
    const window = {isSecureContext:secure};
    const map = new Map();
    function Notification() { panggilan.desktop++; }
    Notification.permission = permission;
    Notification.requestPermission = async () => permission;
    window.Notification = Notification;
    const navigator = {serviceWorker:{async register(path) {
        assert.equal(path, '/temani-sw.js');
        panggilan.daftar++;
        if (!worker) throw Error('worker not available');
        return {active:true, async showNotification(title, options) {
            assert.equal(title, 'TEMANI');
            assert.ok(options.tag);
            panggilan.worker++;
        }};
    }}};
    const document = {getElementById:()=>panel, createElement:()=>({style:{}, after(){}})};
    const context = {window, document, navigator, Notification, setTimeout, localStorage:{getItem:k=>map.get(k),setItem:(k,v)=>map.set(k,v)}};
    const payload = {mode:'demo',user:'Andi',role:'Keluarga',events:[{key:'1:08:00:awal',message:'Tes',sound:false}]};
    const run = () => vm.runInNewContext(source.replace('__DATA_TEMANI__', JSON.stringify(payload)), context);
    run(); run(); // dua render sebelum notifikasi selesai
    await jeda(); await jeda();
    run(); await jeda();
    assert.equal(panggilan.worker, secure && worker && permission==='granted'?1:0);
    assert.equal(panggilan.desktop, secure && !worker && permission==='granted'?1:0);
    assert.equal(panggilan.daftar, secure && permission==='granted'?1:0);
    assert.equal(izin.textContent,'Aktifkan notifikasi');
}
(async () => {
    await uji({worker:true});
    await uji({worker:false});
    await uji({worker:true, secure:false});
    await uji({worker:true, permission:'denied'});
    console.log('LULUS: Service Worker, fallback desktop, deduplikasi saat rerun, koneksi dan izin ditolak.');
})().catch(err => {console.error(err);process.exitCode=1;});

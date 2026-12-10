/* Jalankan: node tests/uji_notifikasi.js (opsional, memerlukan Node.js). */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(__dirname + '/../assets/notifikasi_obat.js', 'utf8');
const jeda = () => new Promise(resolve => setImmediate(resolve));

async function uji({worker, secure = true, permission = 'granted', installing = false, noEvents = false, noDesktop = false}) {
    const panggilan = {worker:0, desktop:0, daftar:0};
    const status = {};
    const izin = {after() {}};
    const stop = {};
    const panel = {isConnected:true, querySelector(s) {
        return {'[data-status]':status, '[data-izin]':izin, '[data-stop]':stop}[s];
    }};
    const window = {isSecureContext:secure};
    const map = new Map();
    function Notification() { if (noDesktop) throw new Error('Mobile browser'); panggilan.desktop++; }
    Notification.permission = permission;
    Notification.requestPermission = async () => permission;
    window.Notification = Notification;
    const navigator = {serviceWorker:{async register(path, options) {
        assert.equal(path, '/app/static/temani-sw.js');
        assert.equal(options.scope, '/app/static/');
        panggilan.daftar++;
        if (!worker) throw Error('worker not available');
        const reg = {active: installing ? null : {state:'activated'}, async showNotification(title, options) {
            assert.equal(title, 'TEMANI');
            assert.ok(options.tag);
            panggilan.worker++;
        }};
        if (installing) setImmediate(() => { reg.active = {state:'activated'}; });
        return reg;
    }}};
    const document = {getElementById:()=>panel, createElement:()=>({style:{}, after(){}})};
    const context = {window, document, navigator, Notification, setTimeout, localStorage:{getItem:k=>map.get(k),setItem:(k,v)=>map.set(k,v)}};
    const payload = {mode:'demo',user:'Andi',role:'Keluarga',events:noEvents ? [] : [{key:'1:08:00:awal',message:'Tes',sound:false}]};
    const run = () => vm.runInNewContext(source.replace('__DATA_TEMANI__', JSON.stringify(payload)), context);
    run(); run(); // dua render sebelum notifikasi selesai
    await jeda(); await jeda();
    if (installing) await new Promise(resolve => setTimeout(resolve, 150));
    run(); await jeda();
    assert.equal(panggilan.worker, secure && worker && permission==='granted' && !noEvents?1:0);
    assert.equal(panggilan.desktop, secure && !worker && permission==='granted' && !noEvents && !noDesktop?1:0);
    assert.equal(panggilan.daftar, secure && permission==='granted'?1:0);
    assert.equal(izin.textContent,'Aktifkan notifikasi');
    if (secure && worker && permission === 'granted') assert.equal(window.temaniReminderV5.workerStatus, 'siap');
    if (secure && !worker && permission === 'granted') assert.match(window.temaniReminderV5.workerError, /worker not available/);
}
(async () => {
    await uji({worker:true});
    await uji({worker:false});
    await uji({worker:true, installing:true});
    await uji({worker:true, noEvents:true});
    await uji({worker:false, noDesktop:true});
    await uji({worker:true, secure:false});
    await uji({worker:true, permission:'denied'});
    console.log('LULUS: rute dan scope static, aktivasi worker tanpa kontrol halaman, registrasi tanpa jadwal, fallback desktop, kegagalan mobile, deduplikasi, koneksi dan izin ditolak.');
})().catch(err => {console.error(err);process.exitCode=1;});

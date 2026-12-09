/* Notifikasi perangkat dan audio. Jadwal diperiksa selama sesi TEMANI aktif. */
(() => {
    const data = __DATA_TEMANI__;
    const panel = document.getElementById('temani-notifikasi-v5');
    if (!panel) return;

    // AudioContext disimpan agar izin audio tidak hilang setiap fragment rerun.
    const state = window.temaniReminderV5 ||= { audio: null, alarm: null, seen: new Set() };
    const status = panel.querySelector('[data-status]');
    const tombolIzin = panel.querySelector('[data-izin]');
    const tombolStop = panel.querySelector('[data-stop]');
    const prefix = 'temani-v5:' + data.mode + ':' + data.user + ':';
    const lansia = data.role === 'Lansia';
    state.pending ||= new Set();
    state.aktifNotifikasi = new Set(data.events.map(e => prefix + e.key));
    // Simpan registrasi dan statusnya agar tidak mendaftar setiap 3 detik.
    const aman = window.isSecureContext && 'Notification' in window;
    const tes = document.createElement('button');
    tes.type = 'button';
    tes.textContent = 'Tes notifikasi';
    tes.style.cssText = 'padding:8px 14px;margin-left:8px;cursor:pointer';
    tombolIzin.after(tes);
    if (lansia) {
        const tesSuara = document.createElement('button');
        tesSuara.type = 'button';
        tesSuara.textContent = 'Tes suara';
        tesSuara.style.cssText = tes.style.cssText;
        tes.after(tesSuara);
        tesSuara.onclick = async () => {
            try {
                await aktifkanAudio();
                const ctx = state.audio;
                if (!ctx || ctx.state !== 'running') throw new Error('Audio belum siap');
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.frequency.value = 660;
                gain.gain.value = 0.10;
                osc.connect(gain).connect(ctx.destination);
                osc.start();
                osc.stop(ctx.currentTime + 0.25);
                status.textContent = 'Tes suara diputar. Pastikan volume perangkat aktif.';
            } catch (err) { status.textContent = 'Tes suara gagal: ' + err.message; }
        };
    }

    async function aktifkanAudio() {
        if (!lansia) return;
        const Audio = window.AudioContext || window.webkitAudioContext;
        if (!Audio) return;
        state.audio ||= new Audio();
        await state.audio.resume();
    }

    function siapkanWorker() {
        if (!aman || !('serviceWorker' in navigator)) return Promise.resolve(null);
        if (!state.workerPromise) {
            state.workerStatus = 'menyiapkan';
            state.workerPromise = navigator.serviceWorker.register('/temani-sw.js', {scope: '/'})
                .then(reg => {
                    if (reg.active) return reg;
                    // Jangan menunggu tanpa batas apabila worker gagal diaktifkan.
                    return Promise.race([
                        navigator.serviceWorker.ready,
                        new Promise((_, reject) => setTimeout(() => reject(new Error('Worker belum aktif')), 6000))
                    ]);
                })
                .then(reg => { state.workerStatus = 'siap'; return reg; })
                .catch(() => { state.workerStatus = 'tidak tersedia'; return null; });
        }
        return state.workerPromise;
    }

    async function kirimNotifikasi(pesan, key, cekAktif = false) {
        if (!aman || Notification.permission !== 'granted') return false;
        const worker = await siapkanWorker();
        if (cekAktif && (!document.getElementById('temani-notifikasi-v5') || !state.aktifNotifikasi.has(key))) return false;
        if (worker) {
            try {
                await worker.showNotification('TEMANI', {body: pesan, tag: key});
                return true;
            } catch (_) { /* desktop dapat mencoba cara lama */ }
        }
        try {
            new Notification('TEMANI', {body: pesan, tag: key});
            return true;
        } catch (_) { return false; }
    }

    tes.onclick = async () => {
        if (!aman || Notification.permission !== 'granted') {
            status.textContent = 'Aktifkan izin notifikasi dahulu. HP memerlukan HTTPS.';
            return;
        }
        const berhasil = await kirimNotifikasi('Ini tes notifikasi perangkat TEMANI.', 'temani-tes');
        status.textContent = berhasil ? 'Tes notifikasi dikirim ke sistem.' : 'Tes gagal. Periksa HTTPS, Service Worker dan izin perangkat.';
    };

    // Keluarga menerima notifikasi, tetapi alarm berbunyi pada akun lansia.
    tombolIzin.textContent = lansia
        ? 'Aktifkan notifikasi dan suara'
        : 'Aktifkan notifikasi';

    function pernah(key) {
        try { return state.seen.has(key) || localStorage.getItem(key) === '1'; }
        catch (_) { return state.seen.has(key); }
    }
    function tandai(key) {
        state.seen.add(key);
        try { localStorage.setItem(key, '1'); } catch (_) {}
    }
    function berhenti() {
        if (!state.alarm) return;
        for (const nada of state.alarm.nada) {
            try { nada.stop(); } catch (_) {}
        }
        state.alarm = null;
    }
    function bunyi(key) {
        if (!state.audio || state.audio.state !== 'running') return false;
        if (state.alarm) return false;
        const ctx = state.audio;
        const nada = [];
        // Delapan detik, volume moderat; tidak memaksa volume perangkat.
        for (let i = 0; i < 8; i++) {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            const t = ctx.currentTime + i;
            osc.frequency.value = 660;
            gain.gain.setValueAtTime(0, t);
            gain.gain.linearRampToValueAtTime(0.12, t + 0.04);
            gain.gain.linearRampToValueAtTime(0, t + 0.32);
            osc.connect(gain).connect(ctx.destination);
            osc.start(t);
            osc.stop(t + 0.36);
            nada.push(osc);
        }
        state.alarm = { key, nada };
        setTimeout(() => { if (state.alarm?.key === key) berhenti(); }, 8100);
        return true;
    }
    function periksa() {
        const tersedia = aman;
        status.textContent = 'Notifikasi perangkat: ' + (tersedia ? Notification.permission : 'tidak didukung pada koneksi ini') +
            (lansia
                ? ' | Suara: ' + (state.audio?.state === 'running' ? 'siap' : 'belum diaktifkan')
                : ' | Suara: khusus akun lansia') + ' | Service Worker: ' + (state.workerStatus || 'belum disiapkan');
        const aktif = data.events.filter(e => e.sound).map(e => prefix + e.key);
        if (state.alarm && !aktif.includes(state.alarm.key)) berhenti();
        tombolStop.hidden = !state.alarm;
        for (const e of data.events) {
            const key = prefix + e.key;
            const idNotif = key + ':notification';
            if (tersedia && Notification.permission === 'granted' && !pernah(idNotif) && !state.pending.has(idNotif)) {
                state.pending.add(idNotif);
                kirimNotifikasi(e.message, key, true).then(ok => {
                    if (ok) tandai(idNotif);
                    else if (panel.isConnected) status.textContent += ' | Gunakan pengingat website.';
                }).finally(() => state.pending.delete(idNotif));
            }
            if (e.sound && !pernah(key + ':sound') && bunyi(key)) {
                tandai(key + ':sound');
                tombolStop.hidden = false;
            }
        }
    }
    tombolIzin.onclick = async () => {
        // Kedua permintaan dimulai saat klik, sebelum await pertama.
        const audio = aktifkanAudio().catch(() => {});
        const izin = aman && Notification.permission === 'default'
            ? Notification.requestPermission().catch(() => {}) : Promise.resolve();
        await Promise.all([audio, izin]);
        if (aman && Notification.permission === 'granted') {
            // Klik ulang boleh mencoba registrasi yang sebelumnya gagal.
            if (state.workerStatus === 'tidak tersedia') state.workerPromise = null;
            await siapkanWorker();
        }
        periksa();
    };
    tombolStop.onclick = () => { berhenti(); tombolStop.hidden = true; };
    periksa();
})();

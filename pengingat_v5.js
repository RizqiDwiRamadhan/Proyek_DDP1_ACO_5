/* Notifikasi desktop dan pengingat suara. Berjalan pada browser yang aktif. */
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
        const tersedia = window.isSecureContext && 'Notification' in window;
        status.textContent = 'Notifikasi desktop: ' + (tersedia ? Notification.permission : 'tidak didukung pada koneksi ini') +
            (lansia
                ? ' | Suara: ' + (state.audio?.state === 'running' ? 'siap' : 'belum diaktifkan')
                : ' | Suara: khusus akun lansia');
        const aktif = data.events.filter(e => e.sound).map(e => prefix + e.key);
        if (state.alarm && !aktif.includes(state.alarm.key)) berhenti();
        tombolStop.hidden = !state.alarm;
        for (const e of data.events) {
            const key = prefix + e.key;
            if (tersedia && Notification.permission === 'granted' && !pernah(key + ':notification')) {
                try {
                    new Notification('TEMANI', { body: e.message, tag: key });
                    tandai(key + ':notification');
                } catch (_) {
                    status.textContent += ' | Notifikasi sistem tidak tersedia; gunakan pengingat website.';
                }
            }
            if (e.sound && !pernah(key + ':sound') && bunyi(key)) {
                tandai(key + ':sound');
                tombolStop.hidden = false;
            }
        }
    }
    tombolIzin.onclick = async () => {
        if (lansia) {
            try {
                const Audio = window.AudioContext || window.webkitAudioContext;
                if (Audio) {
                    state.audio ||= new Audio();
                    await state.audio.resume();
                }
            } catch (_) {}
        }
        if (window.isSecureContext && 'Notification' in window && Notification.permission === 'default') {
            try { await Notification.requestPermission(); } catch (_) {}
        }
        periksa();
    };
    tombolStop.onclick = () => { berhenti(); tombolStop.hidden = true; };
    periksa();
})();

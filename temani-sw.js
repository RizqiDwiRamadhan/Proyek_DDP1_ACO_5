/* Service Worker khusus notifikasi TEMANI. Tidak menyimpan data obat atau cache. */
self.addEventListener('install', event => {
    event.waitUntil(self.skipWaiting());
});
self.addEventListener('activate', event => {
    event.waitUntil(self.clients.claim());
});
self.addEventListener('notificationclick', event => {
    event.notification.close();
    event.waitUntil((async () => {
        const halaman = await self.clients.matchAll({type: 'window', includeUncontrolled: true});
        for (const tab of halaman) {
            if (new URL(tab.url).origin === self.location.origin && new URL(tab.url).pathname === '/') {
                return tab.focus();
            }
        }
        return self.clients.openWindow('/');
    })());
});

// The home-screen app's worker: a push from Gandalf becomes a notification, unless a Gandalf window
// is already in front. A tap opens the chat the fire wrote to.
self.addEventListener("push", event => {
  const data = event.data ? event.data.json() : {};
  event.waitUntil((async () => {
    const windows = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
    if (windows.some(client => client.visibilityState === "visible")) return;
    await self.registration.showNotification(data.title || "Gandalf", {
      body: data.text || "",
      icon: "/static/avatar.png",
      badge: "/static/apple-touch-icon.png",
      tag: data.tag || "gandalf",
      data: { url: data.url || "/" },
    });
  })());
});

self.addEventListener("notificationclick", event => {
  event.notification.close();
  const url = event.notification.data?.url || "/";
  event.waitUntil((async () => {
    const windows = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
    for (const client of windows) {
      if ("focus" in client) {
        await client.focus();
        if (client.navigate) await client.navigate(url);
        return;
      }
    }
    await self.clients.openWindow(url);
  })());
});

const BACKEND_URL = "http://localhost:8000/check";

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status !== "complete") return;
  if (!tab.url || !tab.url.startsWith("http")) return;

  fetch(BACKEND_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url: tab.url })
  })
  .then(res => {
    console.log("Response status:", res.status);
    if (!res.ok) throw new Error("Backend error: " + res.status);
    return res.json();
  })
  .then(data => {
    console.log("Data from backend:", data);

    chrome.storage.local.set({ lastResult: data });

    if (data.threatScore >= 0.7) {
      chrome.notifications.create({
        type: "basic",
        iconUrl: "icon.png",
        title: "⚠️ PhishBlocker Alert",
        message: `Phishing detected!\nHash:\n${data.hash}`
      });
    }
  })
  .catch(err => console.error("Backend fetch failed:", err));
});

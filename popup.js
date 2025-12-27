document.addEventListener("DOMContentLoaded", () => {
  chrome.storage.local.get("lastResult", (result) => {
    const statusEl = document.getElementById("status");
    const scoreEl = document.getElementById("score");
    const hashEl = document.getElementById("hash");

    if (!result.lastResult) {
      statusEl.innerText = "No data";
      return;
    }

    const { threatScore, hash } = result.lastResult;

    scoreEl.innerText = threatScore;
    hashEl.innerText = hash;

    if (threatScore >= 0.7) {
      statusEl.innerText = "⚠️ Phishing Detected";
      statusEl.style.color = "red";
    } else {
      statusEl.innerText = "✅ Safe Website";
      statusEl.style.color = "green";
    }
  });
});

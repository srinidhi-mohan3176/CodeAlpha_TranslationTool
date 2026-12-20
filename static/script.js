/* LinguaSwift front-end logic */
(() => {
  const $ = (id) => document.getElementById(id);
  const sourceSel = $("sourceLang");
  const targetSel = $("targetLang");
  const inputText = $("inputText");
  const output = $("output");
  const translateBtn = $("translateBtn");
  const spinner = translateBtn.querySelector(".spinner");
  const btnLabel = translateBtn.querySelector(".btn-label");
  const errorBox = $("error");
  const copyBtn = $("copyBtn");
  const listenBtn = $("listenBtn");
  const listenSrcBtn = $("listenSrcBtn");
  const charCount = $("charCount");
  const historySection = $("historySection");
  const historyList = $("historyList");

  const MAX_CHARS = parseInt(inputText.getAttribute("maxlength"), 10) || 5000;
  const HISTORY_KEY = "linguaswift_history";
  const MAX_HISTORY = 8;

  let languages = [];
  let lastTranslation = "";
  let lastTargetCode = "en";

  /* ---------- helpers ---------- */
  const nameOf = (code) => (code === "auto" ? "Auto-detect" : (languages.find((l) => l.code === code) || {}).name || code);

  function toast(msg) {
    const t = $("toast");
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => t.classList.remove("show"), 1800);
  }

  function showError(msg) {
    errorBox.textContent = msg;
    errorBox.hidden = !msg;
  }

  function setLoading(on) {
    translateBtn.disabled = on;
    spinner.hidden = !on;
    btnLabel.textContent = on ? "Translating..." : "Translate";
  }

  function setOutput(text) {
    output.textContent = text;
    output.classList.toggle("placeholder", !text);
    if (!text) output.textContent = "Your translation will appear here";
    copyBtn.disabled = listenBtn.disabled = !text;
  }

  /* ---------- languages ---------- */
  async function loadLanguages() {
    try {
      const res = await fetch("/api/languages");
      languages = (await res.json()).languages;
    } catch {
      showError("Could not load the language list. Please refresh the page.");
      return;
    }
    sourceSel.innerHTML = '<option value="auto">Auto-detect</option>' +
      languages.map((l) => `<option value="${l.code}">${l.name}</option>`).join("");
    targetSel.innerHTML = languages.map((l) => `<option value="${l.code}">${l.name}</option>`).join("");
    targetSel.value = "ta"; // default target: Tamil
    renderHistory();
  }

  /* ---------- translate ---------- */
  async function translate() {
    showError("");
    const text = inputText.value.trim();
    if (!text) {
      showError("Please enter some text to translate.");
      inputText.focus();
      return;
    }

    setLoading(true);
    try {
      const res = await fetch("/api/translate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, source: sourceSel.value, target: targetSel.value }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Translation failed.");

      lastTranslation = data.translation;
      lastTargetCode = targetSel.value;
      setOutput(lastTranslation);
      saveHistory({ text, translation: lastTranslation, source: sourceSel.value, target: targetSel.value });
    } catch (err) {
      setOutput("");
      showError(err.message || "Network error. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  /* ---------- copy & speech ---------- */
  async function copyTranslation() {
    if (!lastTranslation) return;
    try {
      await navigator.clipboard.writeText(lastTranslation);
    } catch {
      // Fallback for older browsers / non-secure contexts
      const ta = document.createElement("textarea");
      ta.value = lastTranslation;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
    }
    toast("Copied to clipboard ✓");
  }

  function speak(text, langCode) {
    if (!("speechSynthesis" in window)) {
      toast("Text-to-speech is not supported in this browser");
      return;
    }
    if (!text) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = langCode === "auto" ? "en" : langCode;
    window.speechSynthesis.speak(u);
  }

  /* ---------- history (localStorage) ---------- */
  function getHistory() {
    try { return JSON.parse(localStorage.getItem(HISTORY_KEY)) || []; } catch { return []; }
  }

  function saveHistory(item) {
    const list = [item, ...getHistory().filter((h) => !(h.text === item.text && h.target === item.target))].slice(0, MAX_HISTORY);
    try { localStorage.setItem(HISTORY_KEY, JSON.stringify(list)); } catch { /* storage full or blocked */ }
    renderHistory();
  }

  function renderHistory() {
    const list = getHistory();
    historySection.hidden = list.length === 0;
    historyList.innerHTML = "";
    list.forEach((h) => {
      const li = document.createElement("li");
      li.innerHTML = '<div class="h-langs"></div><div class="h-src"></div><div class="h-out"></div>';
      li.querySelector(".h-langs").textContent = `${nameOf(h.source)} → ${nameOf(h.target)}`;
      li.querySelector(".h-src").textContent = h.text;
      li.querySelector(".h-out").textContent = h.translation;
      li.addEventListener("click", () => {
        sourceSel.value = h.source;
        targetSel.value = h.target;
        inputText.value = h.text;
        updateCount();
        lastTranslation = h.translation;
        lastTargetCode = h.target;
        setOutput(h.translation);
        showError("");
      });
      historyList.appendChild(li);
    });
  }

  /* ---------- UI events ---------- */
  function updateCount() {
    charCount.textContent = `${inputText.value.length} / ${MAX_CHARS}`;
  }

  function swapLanguages() {
    const src = sourceSel.value;
    const tgt = targetSel.value;
    if (src === "auto") {
      toast("Pick a specific source language to swap");
      return;
    }
    sourceSel.value = tgt;
    targetSel.value = src;
    // Move the translation into the input box for a quick reverse translation
    if (lastTranslation) {
      inputText.value = lastTranslation;
      updateCount();
      setOutput("");
      lastTranslation = "";
    }
  }

  inputText.addEventListener("input", updateCount);
  inputText.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") translate();
  });
  translateBtn.addEventListener("click", translate);
  $("swapBtn").addEventListener("click", swapLanguages);
  copyBtn.addEventListener("click", copyTranslation);
  listenBtn.addEventListener("click", () => speak(lastTranslation, lastTargetCode));
  listenSrcBtn.addEventListener("click", () => speak(inputText.value.trim(), sourceSel.value));
  $("clearBtn").addEventListener("click", () => {
    inputText.value = "";
    updateCount();
    setOutput("");
    lastTranslation = "";
    showError("");
    inputText.focus();
  });
  $("clearHistoryBtn").addEventListener("click", () => {
    localStorage.removeItem(HISTORY_KEY);
    renderHistory();
  });

  loadLanguages();
  setOutput("");
})();

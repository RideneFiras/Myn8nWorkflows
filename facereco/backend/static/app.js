const video = document.getElementById("cam");
const canvas = document.getElementById("frame");
const clockInBtn = document.getElementById("clock-in");
const clockOutBtn = document.getElementById("clock-out");
const overlay = document.getElementById("overlay");
const logEl = document.getElementById("log");
const pill = document.getElementById("status-pill");

let scanning = false;

function log(msg, cls = "") {
  const now = new Date().toLocaleTimeString();
  const line = document.createElement("div");
  line.className = `log-line ${cls}`;
  line.textContent = `[${now}] ${msg}`;
  logEl.prepend(line);
}

function setPill(text, cls = "pill-idle") {
  pill.textContent = text;
  pill.className = `pill ${cls}`;
}

function showOverlay(text, cls) {
  overlay.textContent = text;
  overlay.className = `overlay ${cls}`;
  setTimeout(() => overlay.classList.add("hidden"), 2500);
}

async function initCamera() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { width: 1280, height: 720, facingMode: "user" },
      audio: false,
    });
    video.srcObject = stream;
    log("camera ready", "log-ok");
    setPill("ready", "pill-ok");
  } catch (e) {
    log(`camera error: ${e.message}`, "log-bad");
    setPill("no camera", "pill-bad");
  }
}

function captureBlob() {
  const w = video.videoWidth || 640;
  const h = video.videoHeight || 480;
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0, w, h);
  return new Promise((res) => canvas.toBlob(res, "image/jpeg", 0.85));
}

async function scan(action) {
  if (scanning) return;
  scanning = true;
  clockInBtn.disabled = true;
  clockOutBtn.disabled = true;
  const verb = action === "clock_out" ? "clocking out" : "clocking in";
  setPill(`${verb}…`, "pill-warn");

  try {
    const blob = await captureBlob();
    const fd = new FormData();
    fd.append("image", blob, "frame.jpg");
    fd.append("action", action);
    const r = await fetch("/verify", { method: "POST", body: fd });
    const data = await r.json();

    if (!data.ok) {
      log(`error: ${data.error || "verify failed"}`, "log-bad");
      setPill("error", "pill-bad");
      showOverlay(data.error || "error", "warn");
      return;
    }

    const res = data.result;
    if (res.matched) {
      if (data.state === "already_clocked_in") {
        log(
          `${res.name} is already clocked in (since ${data.open_check_in || "earlier"}). Clock Out first.`,
          "log-warn"
        );
        setPill("already clocked in", "pill-warn");
        showOverlay(`${res.name}\nalready clocked in`, "warn");
        return;
      }
      if (data.state === "not_clocked_in") {
        log(
          `${res.name} is not currently clocked in — nothing to clock out.`,
          "log-warn"
        );
        setPill("not clocked in", "pill-warn");
        showOverlay(`${res.name}\nnot clocked in`, "warn");
        return;
      }
      const act = action === "clock_out" ? "clocked out" : "clocked in";
      log(
        `match: ${res.name} (id=${res.employee_id}, dist=${res.distance.toFixed(3)}) — ${act} — webhook: ${data.webhook.ok ? "ok" : "failed"}`,
        "log-ok"
      );
      setPill(act, "pill-ok");
      const greeting = action === "clock_out" ? `Goodbye, ${res.name}` : `Welcome, ${res.name}`;
      showOverlay(greeting, "ok");
    } else {
      const dist = res.distance != null ? res.distance.toFixed(3) : "∞";
      log(
        `no match (best dist=${dist}) — admin alerted via webhook: ${data.webhook.ok ? "ok" : "failed"}`,
        "log-bad"
      );
      setPill("not recognized", "pill-bad");
      showOverlay("Face not recognized", "bad");
    }
  } catch (e) {
    log(`scan error: ${e.message}`, "log-bad");
    setPill("error", "pill-bad");
  } finally {
    scanning = false;
    clockInBtn.disabled = false;
    clockOutBtn.disabled = false;
  }
}

clockInBtn.addEventListener("click", () => scan("clock_in"));
clockOutBtn.addEventListener("click", () => scan("clock_out"));

initCamera();

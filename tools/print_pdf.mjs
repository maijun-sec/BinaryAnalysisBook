// tools/print_pdf.mjs —— 用 CDP 驱动 Edge headless 把 HTML 渲染成 PDF
// 用法: node tools/print_pdf.mjs --in <html> --out <pdf> [--port 9333] [--no-bg]
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { dirname, resolve, join } from "node:path";
import { pathToFileURL } from "node:url";
import os from "node:os";

const EDGE_CANDIDATES = [
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
];

function arg(name, def) {
  const i = process.argv.indexOf("--" + name);
  return i >= 0 ? process.argv[i + 1] : def;
}
const flag = (name) => process.argv.includes("--" + name);

const inFile = resolve(arg("in"));
const outFile = resolve(arg("out"));
const port = parseInt(arg("port", "9333"), 10);
const printBackground = !flag("no-bg");

if (!existsSync(inFile)) { console.error("input not found:", inFile); process.exit(1); }
const browser = EDGE_CANDIDATES.find((p) => existsSync(p));
if (!browser) { console.error("no chromium-family browser found"); process.exit(1); }

const profile = join(os.tmpdir(), "mcode-pdf-profile-" + Date.now());
mkdirSync(profile, { recursive: true });

const child = spawn(browser, [
  "--headless=new",
  "--disable-gpu",
  "--no-sandbox",
  "--no-first-run",
  "--no-default-browser-check",
  "--disable-extensions",
  "--disable-background-networking",
  "--allow-file-access-from-files",
  "--remote-debugging-port=" + port,
  "--user-data-dir=" + profile,
  "about:blank",
], { stdio: ["ignore", "pipe", "pipe"] });

let stderrBuf = "";
child.stderr.on("data", (d) => { stderrBuf += d.toString(); });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForDevTools() {
  for (let i = 0; i < 120; i++) {
    try {
      const res = await fetch("http://127.0.0.1:" + port + "/json/version");
      if (res.ok) return await res.json();
    } catch (e) { /* not ready */ }
    await sleep(250);
  }
  throw new Error("devtools not reachable\n" + stderrBuf.slice(-800));
}

function wsConnect(url) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(url);
    ws.onopen = () => resolve(ws);
    ws.onerror = (e) => reject(new Error("ws error: " + (e.message || "unknown")));
  });
}

async function main() {
  await waitForDevTools();

  const list = await (await fetch("http://127.0.0.1:" + port + "/json/list")).json();
  let target = list.find((t) => t.type === "page");
  if (!target) {
    const res = await fetch("http://127.0.0.1:" + port + "/json/new?about:blank", { method: "PUT" });
    target = await res.json();
  }
  const ws = await wsConnect(target.webSocketDebuggerUrl);

  let id = 0;
  const pending = new Map();
  const events = [];
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve: res, reject: rej } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result);
    } else if (msg.method) {
      events.push(msg.method);
    }
  };
  const send = (method, params = {}) => new Promise((res, rej) => {
    const mid = ++id;
    pending.set(mid, { resolve: res, reject: rej });
    ws.send(JSON.stringify({ id: mid, method, params }));
  });

  await send("Page.enable");
  await send("Runtime.enable");
  await send("Emulation.setEmulatedMedia", { media: "print" });

  const url = pathToFileURL(inFile).href;
  await send("Page.navigate", { url });
  const t0 = Date.now();
  while (Date.now() - t0 < 30000 && !events.includes("Page.loadEventFired")) {
    await sleep(120);
  }
  // 等待字体与图片就绪
  for (let i = 0; i < 60; i++) {
    const r = await send("Runtime.evaluate", {
      expression: "(document.fonts && document.fonts.status === 'loaded') && Array.from(document.images).every(i => i.complete)",
      returnByValue: true,
    });
    if (r.result && r.result.value === true) break;
    await sleep(200);
  }

  // 测量：任何高于一页内容高度的块都可能被跨页截断
  const measure = await send("Runtime.evaluate", {
    expression: `(() => {
      const contentH = (265) * 96 / 25.4;   // A4 297 - 17 - 15 (mm) 内容高度
      const out = [];
      document.querySelectorAll('pre, figure, table, blockquote').forEach((el) => {
        const r = el.getBoundingClientRect();
        if (r.height > contentH * 0.97) {
          out.push({ tag: el.tagName, cls: String(el.className || ''),
                     h: Math.round(r.height), limit: Math.round(contentH),
                     txt: (el.textContent || '').slice(0, 70).replace(/\\s+/g, ' ') });
        }
      });
      return out;
    })()`,
    returnByValue: true,
  });
  const oversized = (measure.result && measure.result.value) || [];
  console.log("oversized blocks:", JSON.stringify(oversized, null, 1));

  const params = {
    printBackground: printBackground,
    preferCSSPageSize: true,
    displayHeaderFooter: false,
    generateTaggedPDF: true,
    scale: 1,
  };
  const res = await send("Page.printToPDF", params);
  const buf = Buffer.from(res.data, "base64");
  mkdirSync(dirname(outFile), { recursive: true });
  writeFileSync(outFile, buf);

  ws.close();
  child.kill();
  try { rmSync(profile, { recursive: true, force: true }); } catch (e) { /* ignore */ }
  console.log("pdf written:", outFile, (buf.length / 1024 / 1024).toFixed(2), "MB");
  process.exit(0);
}

main().catch((e) => {
  console.error("FAILED:", e.message);
  try { child.kill(); } catch (x) {}
  process.exit(1);
});

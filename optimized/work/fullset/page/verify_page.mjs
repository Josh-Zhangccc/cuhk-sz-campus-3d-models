#!/usr/bin/env node
/* Verify deliverables/fullset/index.html in headless Chrome via DevTools.

  * load ?selftest=1 and wait for the title contract (FULLSET_SELFTEST_PASS)
  * save the selftest JSON with the index.html sha256 it ran against
  * load every <video> source into a hidden <video preload=metadata> and check
    duration/width/height for the three orbit videos
  * exercise reveal-on-scroll, count broken images, save desktop/mobile screenshots

Outputs under work/fullset/page/:
  selftest-result.json, page-metrics.json, media-load.json, screenshots/*.png

Run: node work/fullset/page/verify_page.mjs
Requires: /usr/bin/google-chrome (or CHROME env), Node 22+ global WebSocket.
*/
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, readFile, writeFile, rm, mkdir, access } from 'node:fs/promises';
import { constants as FS } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../../..');
const PAGE = path.join(ROOT, 'deliverables/fullset/index.html');
const SHOTS = path.join(HERE, 'screenshots');
const CHROME = process.env.CHROME || '/usr/bin/google-chrome';

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function exists(file) {
  try { await access(file, FS.F_OK); return true; } catch { return false; }
}

async function findChrome() {
  for (const candidate of [CHROME, '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium']) {
    if (await exists(candidate)) return candidate;
  }
  throw new Error('No Chrome binary found');
}

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.nextId = 1;
    this.pending = new Map();
    this.waiters = new Map();
    this.events = [];
    this.errors = [];
    this.ready = new Promise((resolve, reject) => {
      this.ws.addEventListener('open', () => resolve());
      this.ws.addEventListener('error', (event) => reject(new Error('CDP websocket error: ' + (event.message || event.type))));
    });
    this.ws.addEventListener('message', (event) => {
      let msg;
      try { msg = JSON.parse(typeof event.data === 'string' ? event.data : String(event.data)); } catch { return; }
      if (msg.id) {
        const waiter = this.pending.get(msg.id);
        if (waiter) {
          this.pending.delete(msg.id);
          if (msg.error) waiter.reject(new Error(JSON.stringify(msg.error)));
          else waiter.resolve(msg.result);
        }
        return;
      }
      if (msg.method) {
        this.events.push(msg);
        if (msg.method === 'Runtime.exceptionThrown') {
          this.errors.push('exception: ' + (msg.params?.exceptionDetails?.text || 'unknown'));
        }
        if (msg.method === 'Log.entryAdded' && msg.params?.entry?.level === 'error') {
          this.errors.push('log: ' + msg.params.entry.text);
        }
        const list = this.waiters.get(msg.method) || [];
        for (const waiter of list) {
          if (waiter.predicate && !waiter.predicate(msg.params)) continue;
          clearTimeout(waiter.timer);
          waiter.resolve(msg.params);
          this.waiters.delete(msg.method);
          break;
        }
      }
    });
  }

  async send(method, params = {}) {
    await this.ready;
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }

  waitFor(method, timeout = 20000, predicate = null) {
    return new Promise((resolve, reject) => {
      const waiter = {
        resolve,
        predicate,
        timer: setTimeout(() => reject(new Error('timeout waiting for ' + method)), timeout),
      };
      if (!this.waiters.has(method)) this.waiters.set(method, []);
      this.waiters.get(method).push(waiter);
    });
  }

  async waitForEvent(method, timeout = 20000) {
    const existing = this.events.find((e) => e.method === method);
    if (existing) return existing.params;
    return this.waitFor(method, timeout);
  }

  async evaluate(expression, { awaitPromise = true, returnByValue = true } = {}) {
    const res = await this.send('Runtime.evaluate', {
      expression,
      awaitPromise,
      returnByValue,
      userGesture: true,
    });
    if (res.exceptionDetails) {
      throw new Error('evaluate failed: ' + (res.exceptionDetails.exception?.description || res.exceptionDetails.text));
    }
    return res.result?.value;
  }

  async screenshot(file, clip, { beyondViewport = true } = {}) {
    const params = { format: 'png', fromSurface: true };
    if (beyondViewport) params.captureBeyondViewport = true;
    if (clip) params.clip = clip;
    const res = await this.send('Page.captureScreenshot', params);
    const buffer = Buffer.from(res.data, 'base64');
    await writeFile(file, buffer);
    return buffer.length;
  }

  close() {
    try { this.ws.close(); } catch { /* ignore */ }
  }
}

async function main() {
  await mkdir(SHOTS, { recursive: true });
  const html = await readFile(PAGE);
  const indexSha256 = createHash('sha256').update(html).digest('hex');
  const indexBytes = html.length;

  const profile = await mkdtemp(path.join(tmpdir(), 'atlas-page-chrome-'));
  const chrome = await findChrome();
  const child = spawn(chrome, [
    '--headless=new',
    '--no-sandbox',
    '--disable-gpu',
    '--hide-scrollbars',
    '--disable-extensions',
    '--allow-file-access-from-files',
    '--remote-debugging-port=0',
    '--remote-allow-origins=*',
    '--window-size=1600,1000',
    `--user-data-dir=${profile}`,
    'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe'] });
  let stderr = '';
  child.stderr.on('data', (chunk) => { stderr += chunk.toString(); });

  let cdp = null;
  try {
    const portFile = path.join(profile, 'DevToolsActivePort');
    let port = null;
    for (let i = 0; i < 120; i++) {
      if (await exists(portFile)) {
        const text = await readFile(portFile, 'utf8');
        port = text.split('\n')[0].trim();
        if (port) break;
      }
      await sleep(250);
    }
    if (!port) throw new Error('DevTools port not found. chrome stderr:\n' + stderr.slice(-1200));

    let target = null;
    for (let i = 0; i < 40; i++) {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const list = await res.json();
      target = list.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (target) break;
      await sleep(250);
    }
    if (!target) throw new Error('No page target found');
    cdp = new CDP(target.webSocketDebuggerUrl);
    await cdp.ready;
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Log.enable');

    const url = pathToFileURL(PAGE).href;
    const selftestUrl = url + '?selftest=1';

    // ---- selftest --------------------------------------------------------
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
    await cdp.send('Page.navigate', { url: selftestUrl });
    await sleep(700);
    let title = '';
    for (let i = 0; i < 80; i++) {
      title = await cdp.evaluate('document.title', { returnByValue: true });
      if (title === 'FULLSET_SELFTEST_PASS' || title === 'FULLSET_SELFTEST_FAIL') break;
      await sleep(250);
    }
    const rawResult = await cdp.evaluate(
      "document.getElementById('selftest-result')?.textContent || ''",
      { returnByValue: true },
    );
    let result = null;
    try { result = JSON.parse(rawResult); } catch { /* leave null */ }
    const selftestReport = {
      schema: 'fullset-page-selftest-capture/1.0',
      page: 'deliverables/fullset/index.html',
      indexBytes,
      indexSha256,
      title,
      result,
      chromeErrors: cdp.errors,
      capturedAt: new Date().toISOString(),
    };
    await writeFile(path.join(HERE, 'selftest-result.json'), JSON.stringify(selftestReport, null, 2) + '\n', 'utf8');
    console.log('selftest title:', title);
    console.log('selftest:', JSON.stringify(result));
    if (title !== 'FULLSET_SELFTEST_PASS' || !result || result.passed !== true) {
      throw new Error('selftest did not pass');
    }
    if (cdp.errors.length) {
      throw new Error('Chrome console errors during selftest: ' + JSON.stringify(cdp.errors));
    }

    // ---- normal page render + scroll sweep -------------------------------
    await cdp.send('Page.navigate', { url });
    await sleep(700);
    await cdp.evaluate(`(() => {
      const s = document.createElement('style');
      s.id = 'verify-scroll';
      s.textContent = 'html{scroll-behavior:auto!important}';
      document.head.appendChild(s);
      return true;
    })()`);
    const info = await cdp.evaluate(`(async () => {
      const images = [...document.images].filter((i) => i.getAttribute('src'));
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const step = Math.max(400, window.innerHeight * 0.6);
      for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
        window.scrollTo(0, y);
        await wait(90);
      }
      await wait(350);
      window.scrollTo(0, 0);
      await wait(800);
      await Promise.all(images.map((img) => img.complete ? Promise.resolve() : new Promise((resolve) => {
        img.addEventListener('load', resolve, { once: true });
        img.addEventListener('error', resolve, { once: true });
      })));
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      return {
        scrollY: window.scrollY,
        scrollHeight: document.documentElement.scrollHeight,
        images: images.length,
        reveals: document.querySelectorAll('.reveal.is-visible').length,
        revealsAll: document.querySelectorAll('.reveal').length,
        videos: document.querySelectorAll('video').length,
        videoSources: [...document.querySelectorAll('video source[src]')].map((s) => s.getAttribute('src')),
        videoPosters: [...document.querySelectorAll('video[poster]')].map((v) => v.getAttribute('poster')),
        broken: images.filter((i) => !i.complete || !i.naturalWidth).map((i) => i.getAttribute('src')),
      };
    })()`, { awaitPromise: true, returnByValue: true });
    console.log('desktop page info:', JSON.stringify(info));
    if (info.broken.length) throw new Error('broken images on desktop: ' + info.broken.join(', '));
    if (info.scrollY !== 0) throw new Error('desktop did not return to the top: scrollY=' + info.scrollY);
    if (info.revealsAll > 0 && info.reveals !== info.revealsAll) {
      throw new Error(`reveal-on-scroll did not reach all elements: ${info.reveals}/${info.revealsAll}`);
    }
    if (info.videoSources.length !== 3) throw new Error('expected 3 video sources, got ' + info.videoSources.length);
    if (info.videoPosters.length !== 3) throw new Error('expected 3 video posters, got ' + info.videoPosters.length);

    // ---- load every video reference (metadata) in the real page ----------
    const videoLoad = await cdp.evaluate(`(async () => {
      const results = [];
      for (const video of document.querySelectorAll('video')) {
        const sourceEl = video.querySelector('source[src]');
        const src = sourceEl ? sourceEl.getAttribute('src') : video.getAttribute('src');
        const probe = document.createElement('video');
        probe.preload = 'metadata';
        probe.muted = true;
        probe.style.display = 'none';
        document.body.appendChild(probe);
        const result = await new Promise((resolve) => {
          let done = false;
          const finish = (ok, err) => {
            if (done) return;
            done = true;
            clearTimeout(timer);
            resolve({
              src,
              ok,
              err,
              duration: Number.isFinite(probe.duration) ? probe.duration : null,
              videoWidth: probe.videoWidth || null,
              videoHeight: probe.videoHeight || null,
              readyState: probe.readyState,
            });
          };
          const timer = setTimeout(() => finish(false, 'timeout'), 20000);
          probe.addEventListener('loadedmetadata', () => finish(true, null), { once: true });
          probe.addEventListener('error', () => finish(false, 'media-error'), { once: true });
          probe.src = src;
        });
        probe.remove();
        results.push(result);
      }
      return results;
    })()`, { awaitPromise: true, returnByValue: true });
    const videoOk = Array.isArray(videoLoad) && videoLoad.length === 3 && videoLoad.every((v) =>
      v.ok && Math.abs(v.duration - 10) < 0.01 && v.videoWidth === 1600 && v.videoHeight === 900);
    const mediaLoadReport = {
      schema: 'fullset-page-media-load/1.0',
      generatedAt: new Date().toISOString(),
      indexSha256,
      videos: videoLoad,
      ok: videoOk,
    };
    await writeFile(path.join(HERE, 'media-load.json'), JSON.stringify(mediaLoadReport, null, 2) + '\n', 'utf8');
    console.log('video metadata loads:', JSON.stringify(videoLoad));
    if (!videoOk) throw new Error('one or more videos failed to load metadata');

    // ---- screenshots -----------------------------------------------------
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
    await sleep(300);
    await cdp.screenshot(path.join(SHOTS, 'page-desktop-1600x1000.png'), { x: 0, y: 0, width: 1600, height: 1000, scale: 1 });
    console.log('wrote page-desktop-1600x1000.png');

    const layout = await cdp.send('Page.getLayoutMetrics');
    const content = layout.cssContentSize || layout.contentSize;
    const fullWidth = 1600;
    const fullHeight = Math.min(Math.ceil(content.height), 16000);
    await cdp.screenshot(path.join(SHOTS, 'page-desktop-full.png'), {
      x: 0, y: 0, width: fullWidth, height: fullHeight, scale: 1,
    });
    console.log('wrote page-desktop-full.png', `${fullWidth}x${fullHeight}`);
    await writeFile(
      path.join(HERE, 'page-metrics.json'),
      JSON.stringify({ page: info, capture: { width: fullWidth, height: fullHeight }, indexSha256, indexBytes }, null, 2) + '\n',
    );

    // ---- mobile ----------------------------------------------------------
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 390, height: 844, deviceScaleFactor: 2, mobile: true,
      screenWidth: 390, screenHeight: 844,
    });
    await sleep(500);
    await cdp.evaluate(`(async () => {
      window.scrollTo(0, 0);
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const step = Math.max(400, window.innerHeight * 0.6);
      for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
        window.scrollTo(0, y);
        await wait(80);
      }
      await wait(300);
      window.scrollTo(0, 0);
      await wait(600);
      return document.documentElement.scrollHeight;
    })()`, { awaitPromise: true, returnByValue: true });
    const mobileTop = await cdp.evaluate('window.scrollY', { returnByValue: true });
    if (mobileTop !== 0) throw new Error('mobile did not return to the top: scrollY=' + mobileTop);
    await cdp.screenshot(path.join(SHOTS, 'page-mobile-390-top.png'), undefined, { beyondViewport: false });
    console.log('wrote page-mobile-390-top.png');
    await cdp.evaluate(`document.getElementById('lower').scrollIntoView({ behavior: 'instant', block: 'start' })`, { awaitPromise: false });
    await sleep(600);
    const mobileLower = await cdp.evaluate('window.scrollY', { returnByValue: true });
    if (!(mobileLower > 0)) throw new Error('mobile scrollIntoView(#lower) did not move: scrollY=' + mobileLower);
    console.log('mobile #lower scrollY:', mobileLower);
    await cdp.screenshot(path.join(SHOTS, 'page-mobile-390-lower.png'), undefined, { beyondViewport: false });
    console.log('wrote page-mobile-390-lower.png');

    if (cdp.errors.length) {
      throw new Error('Chrome console errors: ' + JSON.stringify(cdp.errors));
    }
    console.log('OK');
  } finally {
    if (cdp) cdp.close();
    child.kill('SIGTERM');
    await sleep(700);
    await rm(profile, { recursive: true, force: true });
  }
}

main().catch((err) => {
  console.error('VERIFY FAILED:', err.message);
  process.exit(1);
});

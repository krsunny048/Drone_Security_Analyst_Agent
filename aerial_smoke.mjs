import puppeteer from "puppeteer-core";
import assert from "node:assert/strict";
const browser = await puppeteer.launch({
  executablePath:
    process.env.CHROME_PATH ||
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
});
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 1080 });
  page.setDefaultTimeout(120000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("response", (r) => {
    if (r.status() >= 400 && r.url().includes("/api/"))
      errors.push(r.status() + " " + r.url());
  });
  await page.goto(process.env.BASE_URL || "http://127.0.0.1:8080");
  const click = async (t) => {
    await page.waitForFunction(
      (q) =>
        [...document.querySelectorAll("button")].some(
          (x) => x.innerText.includes(q) && !x.disabled,
        ),
      {},
      t,
    );
    await page.evaluate(
      (q) =>
        [...document.querySelectorAll("button")]
          .find((x) => x.innerText.includes(q))
          .click(),
      t,
    );
  };
  for (const [key, name] of [
    ["traffic", "Nexus road traffic"],
    ["walkway", "Pedestrian activity"],
    ["parking", "Parking area"],
  ]) {
    await click("New mission");
    await page.waitForSelector('[aria-label="Video model"]');
    await page.select('[aria-label="Video model"]', "visdrone");
    await click(name);
    await page.waitForFunction(
      (q) =>
        document.querySelector(".monitor h2")?.innerText.includes(q) &&
        document.body.innerText.includes("COMPLETED"),
      {},
      name,
    );
    const info = await page.evaluate(async () => {
      const id = sessionStorage.getItem("run");
      const d = await (await fetch("/api/v1/runs/" + id)).json();
      return {
        samples: d.frames.length,
        telemetry: d.frames.every((f) => f.simulated),
        tracks: Object.keys(d.visits).length,
        events: d.frames.flatMap((f) => f.events).length,
        alerts: d.alerts.length,
        peak: d.frames.reduce((a, b) =>
          a.objects.length > b.objects.length ? a : b,
        ).tick,
      };
    });
    assert(info.samples >= 40 && info.telemetry);
    console.log(key, info);
    await page.evaluate((n) => {
      const i = document.querySelector("input[type=range]");
      Object.getOwnPropertyDescriptor(
        HTMLInputElement.prototype,
        "value",
      ).set.call(i, String(n));
      i.dispatchEvent(new Event("input", { bubbles: true }));
    }, info.peak);
    await page.waitForFunction(
      () => document.querySelector(".video img")?.naturalWidth > 0,
    );
    assert((await page.$$(".monitor .video small")).length > 0 || !info.tracks);
    await page.screenshot({
      path: "datasets/videos/" + key + "-dashboard.png",
    });
  }
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}

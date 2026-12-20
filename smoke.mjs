import puppeteer from "puppeteer-core";
import assert from "node:assert/strict";
const browser = await puppeteer.launch({
  executablePath:
    process.env.CHROME_PATH ||
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
});
const page = await browser.newPage();
const errors = [];
page.on("pageerror", (e) => {
  errors.push(e.message);
  console.log(e.message);
});
page.on("response", (r) => {
  if (r.status() >= 400) console.log(r.status(), r.url());
});
page.setDefaultTimeout(35000);
const wait = (t) =>
  page.waitForFunction((s) => document.body.innerText.includes(s), {}, t);
const click = async (t) => {
  console.log(t);
  await page.waitForFunction(
    (s) =>
      [...document.querySelectorAll("button")].some(
        (b) => b.innerText.includes(s) && !b.disabled,
      ),
    {},
    t,
  );
  await page.evaluate(
    (s) =>
      [...document.querySelectorAll("button")]
        .find((b) => b.innerText.includes(s) && !b.disabled)
        .click(),
    t,
  );
};
const select = (k, v) => page.select('[aria-label="' + k + '"]', v);
try {
  await page.setViewport({ width: 1440, height: 1000 });
  await page.goto(process.env.BASE_URL || "http://127.0.0.1:8080");
  await click("Pause");
  await wait("Resume");
  await page.reload();
  await click("Resume");
  await wait("Gate loitering");
  await page.screenshot({ path: "patrol.png" });
  await wait("COMPLETED");
  await page.screenshot({ path: "dashboard.png" });
  assert.equal(await page.$$eval(".incident", (els) => els.length), 2);
  await click("Evidence 10");
  await wait("Frame 10");
  await click("Close");
  await click("Frame Explorer");
  await select("object", "truck");
  await page.waitForFunction(
    () => document.querySelectorAll("tbody tr").length === 9,
  );
  await page.evaluate(() => {
    const i = document.querySelector("[type=time]");
    Object.getOwnPropertyDescriptor(
      HTMLInputElement.prototype,
      "value",
    ).set.call(i, "00:00:12");
    i.dispatchEvent(new Event("input", { bubbles: true }));
  });
  await wait("00:00:12");
  await click("Grid");
  await page.waitForSelector(".cards button");
  await click("Object Intelligence");
  await wait("T1");
  await click("Incident Center");
  await click("Acknowledge");
  await wait("Acknowledged");
  await click("Resolve");
  await wait("Resolved");
  await click("AI Analyst");
  await click("Did any vehicle return?");
  await wait("2 explicit entries");
  await click("Experimentation Lab");
  await click("Run experiment");
  await wait("Export JSON");
  await page.screenshot({ path: "lab.png" });
  await click("System Settings");
  await wait("SQLite");
  await click("Missions");
  await wait("Mission history");
  await click("Mission Control");
  await select("Dwell threshold", "6");
  await select("Playback speed", "8");
  await click("Replay");
  await wait("Policy comparison");
  await wait("2 → 1");
  await page.screenshot({ path: "comparison.png" });
  assert.equal(await page.$$eval(".incident", (els) => els.length), 1);
  await page.setViewport({ width: 390, height: 844 });
  assert(await page.evaluate(() => document.body.scrollWidth <= 390));
  assert.deepEqual(errors, []);
  console.log("Browser checks passed");
} catch (e) {
  console.log(
    (await page.evaluate(() => document.body.innerText)).slice(0, 500),
  );
  throw e;
} finally {
  await browser.close();
}

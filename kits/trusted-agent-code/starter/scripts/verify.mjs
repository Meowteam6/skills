#!/usr/bin/env node
// Usage: node scripts/verify.mjs <url> <button-name> [out-dir]
// Clicks a named button in the running app, saves an ARIA snapshot and proof.png.
import { chromium } from "playwright";
import { mkdir, writeFile } from "node:fs/promises";

const [url, buttonName, outDir = "artifacts"] = process.argv.slice(2);
if (!url || !buttonName) {
  console.error("usage: verify.mjs <url> <button-name> [out-dir]");
  process.exit(2);
}

await mkdir(outDir, { recursive: true });
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.goto(url, { waitUntil: "networkidle" });
  await page.getByRole("button", { name: buttonName }).click();
  await writeFile(outDir + "/after.aria.txt", await page.locator("body").ariaSnapshot());
  await page.screenshot({ path: outDir + "/proof.png" });
  console.log(JSON.stringify({ ok: true, url: url, clicked: buttonName, proof: outDir + "/proof.png" }));
} catch (error) {
  console.error(JSON.stringify({ ok: false, error: String(error) }));
  process.exitCode = 1;
} finally {
  await browser.close();
}

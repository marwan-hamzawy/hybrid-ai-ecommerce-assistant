const { chromium } = require("C:/Users/Maro/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/.pnpm/node_modules/playwright-core");

async function main() {
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  const page = await browser.newPage({ viewport: { width: 1280, height: 760 } });

  try {
    await page.goto("http://localhost:3000", { waitUntil: "networkidle", timeout: 60000 });
    await page.getByLabel("Open intelligent assistant").click();
    await page.getByRole("button", { name: "Customed" }).click();
    await page.getByRole("button", { name: "high protein" }).click();
    await page.getByRole("button", { name: "low sugar" }).click();
    await page.locator("#custom-details").fill("healthy cereal");
    await page.getByRole("button", { name: /Start Customed chat|Checking products/ }).click();
    await page.waitForFunction(() => !document.body.innerText.includes("Thinking..."), undefined, { timeout: 180000 });

    const text = await page.locator("body").innerText();
    const hasBackendAnswer =
      text.includes("Recommended products:") ||
      text.includes("I could not find products") ||
      text.includes("temporarily unavailable") ||
      text.includes("Which product do you mean?");
    console.log(
      JSON.stringify({
        backendAnswerVisible: hasBackendAnswer,
        hasThinking: text.includes("Thinking..."),
        bodyPreview: text.slice(0, 500),
      })
    );
    if (!hasBackendAnswer) {
      throw new Error("No Customed backend answer was visible in the UI.");
    }
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});

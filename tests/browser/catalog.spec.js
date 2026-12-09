import { test, expect } from "@playwright/test";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
const url = pathToFileURL(resolve("catalog/index.html")).href;
test("offline search, domain intersection, empty and keyboard reset", async ({
  page,
}) => {
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(url);
  await expect(page.locator("article:visible")).toHaveCount(21);
  await page.getByLabel("Search projects").fill("PYTHON replay");
  await expect(page.locator("article:visible")).toHaveCount(3);
  await page
    .getByLabel("Domain", { exact: true })
    .selectOption("AI & developer tools");
  await expect(page.locator("article:visible")).toHaveCount(1);
  await expect(page.locator("article:visible h2")).toHaveText("CausalSpan");
  await page.getByLabel("Search projects").fill("<script>no-match</script>");
  await expect(page.locator("#empty")).toBeVisible();
  await expect(page.getByRole("status")).toHaveText("0 of 21 projects");
  await page.getByRole("button", { name: "Clear filters" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("Search projects")).toBeFocused();
  await expect(page.locator("article:visible")).toHaveCount(21);
  expect(errors).toEqual([]);
});
test("mobile layout fits and links stay on repository destinations", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(url);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  const links = await page
    .locator("article h2 a")
    .evaluateAll((nodes) => nodes.map((n) => n.href));
  expect(new Set(links).size).toBe(21);
  expect(
    links.every((link) =>
      /^https:\/\/github.com\/xsparc\/[A-Za-z0-9_.-]+#readme$/.test(link),
    ),
  ).toBe(true);
});
test("all entries remain navigable without JavaScript", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  await page.goto(url);
  await expect(page.locator("article:visible")).toHaveCount(21);
  await expect(page.locator("noscript")).toBeVisible();
  await context.close();
});

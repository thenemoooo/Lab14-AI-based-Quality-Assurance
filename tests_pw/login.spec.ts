import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3 — Эм 1 (self-healing): demo-v2.html-ийн DOM-ыг AI-д (Claude Opus 5.5) өгч
// эвдэрсэн '#loginBtn'-ийн оронд санал болгуулсан локатор (prompts/ajil3.md).
// Энэ засвар нь v2-ын DOM-д зориулагдсан тул хуудсыг demo-v2.html-ээр тогтоосон.
//   npx playwright test -g self-healing
test('self-healing (AI) локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const btn = page.locator('form.auth-form button.btn-primary[type="submit"]');
  await expect(btn).toHaveText('Нэвтрэх');
  await btn.click();
});

// Ажил 3 — Эм 2 (урьдчилан сэргийлэлт): семантик локатор, v1 ба v2 хоёуланд ажиллана.
//   npx playwright test -g семантик                      (v1)
//   DEMO=demo-v2.html npx playwright test -g семантик    (v2)
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});

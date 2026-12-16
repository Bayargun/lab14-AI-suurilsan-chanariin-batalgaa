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
 
 
// Ажил 3 — self-healing: AI (Claude Opus 5.5)-д demo-v2.html-ийн DOM-ыг өгч эвдэрсэн
// '#loginBtn'-ийн оронд санал болгуулсан локатор. AI-ийн итгэлцлийн үндэслэл: form.auth-form доторх
// цорын ганц type="submit" товч (класс btn-primary) нь хуучин #loginBtn-тэй ижил үүрэгтэй.
test(`self-healing (AI санал) — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('form.auth-form button[type="submit"]').click();
});
 
// Ажил 3 — семантик локатор: хэрэглэгчид харагдах үүрэг + нэрээр (id/class-аас хамааралгүй).
test(`семантик getByRole — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});

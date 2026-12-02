/**
 * Selenium WebDriver (JavaScript) tests for the supplied Student Management UI.
 * Start Flask first, then run: npm install && npm test
 * Optional: BASE_URL=http://127.0.0.1:5000 CHROME_BIN=/usr/bin/chromium npm test
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { Builder, By, until } = require('selenium-webdriver');
const chrome = require('selenium-webdriver/chrome');

const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:5000';
const SCREENSHOT_DIR = path.join(__dirname, 'screenshots');
fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

const options = new chrome.Options();
options.addArguments('--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--window-size=1440,1000');
if (process.env.CHROME_BIN) options.setChromeBinaryPath(process.env.CHROME_BIN);

let driver;
let passed = 0;
let failed = 0;

async function screenshot(name) {
  const safe = name.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
  const data = await driver.takeScreenshot();
  fs.writeFileSync(path.join(SCREENSHOT_DIR, `${safe}.png`), data, 'base64');
}

async function runCase(name, testFn) {
  try {
    await testFn();
    await screenshot(`${name}_PASS`);
    console.log(`PASS: ${name}`);
    passed += 1;
  } catch (error) {
    failed += 1;
    console.error(`FAIL: ${name}: ${error.message}`);
    try { await screenshot(`${name}_FAIL`); } catch (_) { /* driver may already be unavailable */ }
  }
}

async function clickAddStudent() {
  // Wait for any toast from the previous case to disappear before creating a new one.
  await driver.wait(async () => {
    const toast = await driver.findElement(By.id('toast'));
    return (await toast.getAttribute('class')).includes('hidden');
  }, 5000).catch(() => {});
  const button = await driver.wait(
    until.elementLocated(By.xpath("//button[contains(normalize-space(.), 'Add Student')]")),
    5000
  );
  await button.click();
  await driver.wait(until.elementIsVisible(driver.findElement(By.id('student-modal'))), 3000);
}

async function waitForToast(fragment) {
  await driver.wait(async () => {
    const toast = await driver.findElement(By.id('toast'));
    const className = await toast.getAttribute('class');
    const text = await toast.getText();
    return !className.includes('hidden') && text.includes(fragment);
  }, 7000, `Toast did not contain: ${fragment}`);
}

async function fillStudent({ name, email, gpa = '3.25', program = 'BSc Software Engineering' }) {
  await driver.findElement(By.id('s-name')).clear();
  await driver.findElement(By.id('s-name')).sendKeys(name);
  await driver.findElement(By.id('s-email')).clear();
  await driver.findElement(By.id('s-email')).sendKeys(email);
  await driver.findElement(By.id('s-program')).sendKeys(program);
  await driver.findElement(By.id('s-gpa')).clear();
  await driver.findElement(By.id('s-gpa')).sendKeys(gpa);
}

async function cleanupStudentByEmail(email) {
  const response = await fetch(`${BASE_URL}/api/students?search=${encodeURIComponent(email)}`);
  if (!response.ok) return;
  const rows = await response.json();
  const student = rows.find(row => row.email === email);
  if (student) await fetch(`${BASE_URL}/api/students/${student.id}`, { method: 'DELETE' });
}

(async function main() {
  try {
    driver = await new Builder().forBrowser('chrome').setChromeOptions(options).build();
    await driver.get(BASE_URL);

    await runCase('Dashboard loads and Students navigation works', async () => {
      await driver.wait(async () => {
        const value = await driver.findElement(By.id('stat-total')).getText();
        return value !== '' && value !== '—';
      }, 7000);
      await driver.findElement(By.css('[data-page="students"]')).click();
      await driver.wait(until.elementLocated(By.css('#students-tbody tr')), 5000);
      assert.equal(await driver.findElement(By.id('page-title')).getText(), 'Students');
      const rows = await driver.findElements(By.css('#students-tbody tr'));
      assert.ok(rows.length >= 1, 'Seeded student rows should be visible');
    });

    await runCase('Negative UI validation - required fields', async () => {
      await clickAddStudent();
      await driver.findElement(By.id('s-name')).clear();
      await driver.findElement(By.id('s-email')).clear();
      await driver.findElement(By.id('s-program')).sendKeys('BSc Computer Science');
      await driver.findElement(By.xpath("//button[contains(., 'Save Student')]")).click();
      await waitForToast('Please fill in all required fields');
      const modalClass = await driver.findElement(By.id('student-modal')).getAttribute('class');
      assert.ok(!modalClass.includes('hidden'), 'Modal should remain open after validation error');
      await driver.findElement(By.css('#student-modal .modal-close')).click();
    });

    await runCase('Negative UI validation - duplicate email', async () => {
      await clickAddStudent();
      await fillStudent({ name: 'Duplicate Email SQE', email: 'aarav@example.com' });
      await driver.findElement(By.xpath("//button[contains(., 'Save Student')]")).click();
      await waitForToast('Email already exists');
      await driver.findElement(By.css('#student-modal .modal-close')).click();
    });

    await runCase('Positive UI flow - add a valid student', async () => {
      const email = `selenium-${Date.now()}@example.com`;
      try {
        await clickAddStudent();
        await fillStudent({ name: 'Selenium SQE Student', email, gpa: '3.50' });
        await driver.findElement(By.xpath("//button[contains(., 'Save Student')]")).click();
        await waitForToast('Student added successfully');
        await driver.wait(async () => {
          const text = await driver.findElement(By.id('students-tbody')).getText();
          return text.includes(email);
        }, 7000, 'New student should appear in the students table');
      } finally {
        await cleanupStudentByEmail(email);
      }
    });
  } catch (error) {
    console.error(`FATAL: ${error.stack || error.message}`);
    failed += 1;
  } finally {
    if (driver) await driver.quit();
    console.log(`\nSelenium summary: ${passed} passed, ${failed} failed.`);
    if (failed > 0) process.exitCode = 1;
  }
})();

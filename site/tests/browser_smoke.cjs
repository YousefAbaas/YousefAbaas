'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const BASE_URL = process.env.PORTFOLIO_URL || 'http://127.0.0.1:4173/';
const ARTIFACT_DIR = process.env.ARTIFACT_DIR || '/tmp/portfolio-artifacts';

async function prepareFullPageScreenshot(page) {
  await page.evaluate(() => {
    document.querySelectorAll('.reveal').forEach(element => element.classList.add('is-visible'));
  });
  await page.waitForTimeout(450);
}

async function main() {
  fs.mkdirSync(ARTIFACT_DIR, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const pageErrors = [];
  try {
    const desktop = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    desktop.on('pageerror', error => pageErrors.push(error.message));
    await desktop.goto(BASE_URL, { waitUntil: 'domcontentloaded' });
    await desktop.locator('h1').waitFor();
    assert.equal(await desktop.locator('h1').count(), 1, 'desktop view should have one primary heading');
    await prepareFullPageScreenshot(desktop);
    await desktop.screenshot({ path: path.join(ARTIFACT_DIR, 'portfolio-desktop.png'), fullPage: true });

    const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    mobile.on('pageerror', error => pageErrors.push(error.message));
    await mobile.goto(BASE_URL, { waitUntil: 'domcontentloaded' });
    await mobile.locator('h1').waitFor();

    const dimensions = await mobile.evaluate(() => {
      const viewport = document.documentElement.clientWidth;
      const offenders = Array.from(document.querySelectorAll('body *'))
        .map(element => {
          const rect = element.getBoundingClientRect();
          const style = getComputedStyle(element);
          return {
            tag: element.tagName.toLowerCase(),
            id: element.id || '',
            className: typeof element.className === 'string' ? element.className : '',
            left: Math.round(rect.left),
            right: Math.round(rect.right),
            width: Math.round(rect.width),
            position: style.position,
          };
        })
        .filter(item => item.right > viewport + 1 && item.width > 0 && item.position !== 'fixed')
        .sort((a, b) => b.right - a.right)
        .slice(0, 12);
      return { viewport, document: document.documentElement.scrollWidth, offenders };
    });
    assert.ok(dimensions.document <= dimensions.viewport + 1,
      `mobile layout overflows horizontally: viewport=${dimensions.viewport}, document=${dimensions.document}; offenders=${JSON.stringify(dimensions.offenders)}`);

    const menu = mobile.locator('#menu-toggle');
    const nav = mobile.locator('#primary-nav');
    await menu.click();
    assert.equal(await menu.getAttribute('aria-expanded'), 'true');
    assert.equal(await menu.getAttribute('aria-label'), 'Close navigation');
    assert.equal(await nav.isVisible(), true);
    await mobile.keyboard.press('Escape');
    assert.equal(await menu.getAttribute('aria-expanded'), 'false');
    assert.equal(await menu.getAttribute('aria-label'), 'Open navigation');
    assert.equal(await menu.evaluate(element => element === document.activeElement), true,
      'Escape should return focus to the menu button');

    const theme = mobile.locator('#theme-toggle');
    await theme.click();
    assert.equal(await theme.getAttribute('aria-pressed'), 'true');
    assert.equal(await mobile.locator('meta[name="theme-color"]').getAttribute('content'), '#f5f7fa');
    await mobile.reload({ waitUntil: 'domcontentloaded' });
    assert.equal(await mobile.locator('#theme-toggle').getAttribute('aria-pressed'), 'true',
      'light theme preference should persist after reload');
    assert.equal(await mobile.locator('meta[name="theme-color"]').getAttribute('content'), '#f5f7fa');
    await prepareFullPageScreenshot(mobile);
    await mobile.screenshot({ path: path.join(ARTIFACT_DIR, 'portfolio-mobile-light.png'), fullPage: true });
    await mobile.locator('#theme-toggle').click();
    assert.equal(await mobile.locator('#theme-toggle').getAttribute('aria-pressed'), 'false');
    assert.equal(await mobile.locator('meta[name="theme-color"]').getAttribute('content'), '#080d17');

    const cards = mobile.locator('.project-card');
    const totalCards = await cards.count();
    await mobile.locator('.filter-button[data-filter="opensource"]').click();
    const visibleOpenSource = await mobile.locator('.project-card:not([hidden])').count();
    assert.ok(visibleOpenSource > 0 && visibleOpenSource < totalCards,
      'open-source filter should show a non-empty subset of project cards');
    assert.equal(await mobile.locator('.filter-button[data-filter="opensource"]').getAttribute('aria-pressed'), 'true');
    await mobile.locator('.filter-button[data-filter="all"]').click();
    assert.equal(await mobile.locator('.project-card:not([hidden])').count(), totalCards);

    await prepareFullPageScreenshot(mobile);
    await mobile.screenshot({ path: path.join(ARTIFACT_DIR, 'portfolio-mobile.png'), fullPage: true });
    assert.deepEqual(pageErrors, [], 'browser pages should not emit uncaught JavaScript errors');
    console.log(JSON.stringify({
      result: 'passed',
      desktopViewport: '1440x1000',
      mobileViewport: '390x844',
      mobileDocumentWidth: dimensions.document,
      openSourceCards: visibleOpenSource,
      totalCards,
      screenshots: ['portfolio-desktop.png', 'portfolio-mobile.png'],
    }, null, 2));
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});

// Takes the user guide's screenshots from PMB Inventory Manager running on the made-up demo data.
//
//   node docs/user-guide/screenshots.cjs <page address> <screenshots folder>
//
// Usually run by make_guide.py, which builds the demo data and starts the program first.
// It refuses to run unless every product on the page comes from the made-up demo breweries
// (make_demo_data.py), so real business data can never end up in the guide.
const path = require('path');
const { chromium } = require('playwright');

const URL = process.argv[2] || 'http://localhost:8801/';
const OUT = process.argv[3] || path.join(__dirname, 'screenshots');
const DEMO_BREWERIES = new Set(['Hollow Oak Brewing', 'Riverbend Beer Co.', 'Copper Kettle Ales', 'Fieldstone Brewery',
  'Lantern Brewing', 'Prairie Gold Beer', 'Bluebird Cidery', 'Summit Seltzer', 'Ironworks Brewing', 'Maple Hollow Brewing',
  'Old Mill Brewery', 'Sunday Porch Ales', 'Granite Peak Beer', 'Clearwater Brewing Co.', 'Vineyard Lane', 'Bar Basics']);

const W = 1400;          // page width in CSS pixels; pictures are taken at 1.5x (2100 px wide)

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: 900 }, deviceScaleFactor: 1.5 });
  page.on('dialog', d => d.dismiss());
  await page.goto(URL);
  await page.waitForFunction(() => typeof state !== 'undefined' && state.taps && state.taps.length > 0);
  await page.waitForTimeout(800);

  const foreign = await page.evaluate(list => state.plus.filter(p => !list.includes(p.vendor)).map(p => p.name), [...DEMO_BREWERIES]);
  if (foreign.length) {
    console.error('Refusing to take screenshots: these products are not from the made-up demo data:', foreign.join(', '));
    process.exit(2);
  }

  const shot = async (name, opts = {}) => {
    await page.screenshot({ path: path.join(OUT, name), ...opts });
    console.log('  ' + name);
  };
  const elementShot = async (selector, name, maxHeight = 1100) => {
    const el = page.locator(selector).first();
    await el.scrollIntoViewIfNeeded();
    const box = await el.boundingBox();
    await page.screenshot({ path: path.join(OUT, name), fullPage: true,
      clip: { x: box.x, y: box.y + await page.evaluate(() => window.scrollY), width: box.width, height: Math.min(box.height, maxHeight) } });
    console.log('  ' + name);
  };
  const tab = async (id, name, maxHeight = 1000, wait = 900) => {
    await page.evaluate(t => switchTab(t), id);
    await page.waitForTimeout(wait);
    await elementShot('#tab-content', name, maxHeight);
  };
  const modal = async (open, name, wait = 700) => {
    await page.evaluate(open);
    await page.waitForTimeout(wait);
    await elementShot('.modal-overlay:not(.hidden) .modal-box', name, 1600);
    await page.evaluate(() => closeModals());
    await page.waitForTimeout(200);
  };

  // The whole top of the page, then its parts
  await page.setViewportSize({ width: W, height: 940 });
  await shot('main.png');
  await elementShot('header', 'header.png', 400);
  const importBar = await page.evaluate(() => {
    const el = [...document.querySelectorAll('div')].find(d => /^Incremental Backup File Importer/.test(d.textContent.trim()) && d.offsetHeight < 260 && d.offsetHeight > 60);
    if (el) el.setAttribute('data-guide', 'import-bar');
    return !!el;
  });
  if (importBar) await elementShot('[data-guide=import-bar]', 'importbar.png', 400);
  const tiles = await page.evaluate(() => {
    const t = [...document.querySelectorAll('div')].find(d => d.textContent.includes('Active Taps') && d.textContent.includes('Kegs Missing Cost') && !d.textContent.includes('Incremental Backup') && d.children.length >= 6);
    if (t) t.setAttribute('data-guide', 'tiles');
    return !!t;
  });
  if (tiles) await elementShot('[data-guide=tiles]', 'tiles.png', 500);

  // Tabs
  await tab('taps', 'tapwall.png', 1150);
  await tab('cooler', 'cooler.png', 900);
  await tab('ledger', 'ledger.png', 900);
  await tab('unassigned', 'unassigned.png', 600);
  await tab('daily', 'daily.png', 800);
  await tab('archive', 'archive.png', 700);
  await tab('eom', 'eom.png', 1150, 1500);
  await tab('cards', 'cards.png', 800, 1200);
  await tab('planning', 'planning.png', 1300, 2500);
  await tab('log', 'editlog.png', 600);
  await page.evaluate(() => switchTab('taps'));
  await page.waitForTimeout(600);

  // Windows (dialogs)
  const ids = await page.evaluate(() => ({
    tap3: (state.taps.find(t => t.tap_number === 3) || {}).keg_id,
    tap6: (state.taps.find(t => t.tap_number === 6) || {}).keg_id,
  }));
  await modal(() => openReceiveModal(), 'receive.png');
  await modal(() => openSwapModal(4), 'swap.png');
  await modal(`openMoveModal(${ids.tap3})`, 'move.png');
  await modal(`openKegModal(${ids.tap6})`, 'kegedit.png');
  await modal(() => openLevelHelper(5), 'level.png');
  await modal(() => openLotModal(null), 'bottles.png');
  await modal(() => openFillModal(), 'fill.png');
  await modal(() => openSettingsModal(), 'settings.png', 1200);
  await modal(() => openPowerModal(), 'power.png');
  await modal(() => openBackupModal(), 'backup.png');
  await modal(() => openExportModal(), 'export.png', 1200);

  // The "Month-end data is incomplete" box: ask for the current (unfinished) month's workbook
  await page.evaluate(() => switchTab('eom'));
  await page.waitForTimeout(1200);
  const opened = await page.evaluate(async () => {
    const sel = document.querySelector('#tab-content select');
    if (sel) { sel.value = sel.options[0].value; sel.dispatchEvent(new Event('change')); }
    await new Promise(r => setTimeout(r, 1500));
    const btn = [...document.querySelectorAll('#tab-content button')].find(b => /Excel workbook/.test(b.textContent));
    if (btn) btn.click();
    await new Promise(r => setTimeout(r, 1200));
    return !document.getElementById('eomdl-modal').classList.contains('hidden');
  });
  if (opened) {
    await elementShot('#eomdl-modal .modal-box', 'eomdl.png', 1200);
    await page.evaluate(() => closeModals());
  } else {
    console.error('  (the incomplete-month box did not open: eomdl.png not updated)');
  }

  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });

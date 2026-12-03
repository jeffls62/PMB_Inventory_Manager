# Content of the PMB Inventory Manager User Guide, written as Information Mapping maps and blocks.
# Helpers come from docgen.py: title_page, h1, h2, blocks, screen_page, body, VERSION (APP_VERSION in beer_manager.py).
# Inline markup: **bold**, //italic//, [[anchor|link text]]. Write web addresses without "http://" (// means italic).
T2 = [1900, 5040]          # two-column table inside a block
T3 = [1500, 1800, 3640]
T3E = [1800, 2570, 2570]   # three even-ish columns

title_page()

h1('Table of Contents', 'toc')
body.append('__TOC__')

# ==================================================================================
h1('Introduction, Objective', 'intro')
blocks([
    ('Introduction', 'PMB Inventory Manager tracks the cost, stock and profit of every keg on a self-pour tap wall run by the **PourMyBev** (PMB) system. PourMyBev knows every pour but not what a keg cost; PMB Inventory Manager brings the two together.'),
    ('Purpose of this Document', 'The purpose of this document is to explain how to set up and use PMB Inventory Manager: receiving kegs, keeping the tap wall right, reading the reports, closing the month, and looking after the data.'),
    ('Objectives', ['The objectives of this application are to:', ('bullets', [
        'Show what every keg cost, how much is left, how fast it pours, and what it earned.',
        'Keep the cooler, the tap wall and the history of every keg in step with PourMyBev, with as little typing as possible.',
        'Produce the Month-End (EOM) report and planning figures from the same data.',
        'Keep the data safe, with daily copies and a record of every correction.',
    ])]),
    ('Scope', 'The scope of this document covers PMB Inventory Manager version ' + VERSION + ': its web page, the PMB Wall and PMB Portal steps that go with it, the Month-End report, and running it on the PMB computer. Installing it is covered briefly here and in full in **INSTALL.md**.'),
    ('Application Notes', [('bullets', [
        'PMB Inventory Manager is a web page. Open it in any browser on the same network as the computer that runs it.',
        'It only **reads** PourMyBev\'s backups. It never changes anything in PourMyBev.',
        'Every change is saved when you click the window\'s save button, and every correction is listed on the **Edit Log** tab.',
        'The screenshots in this guide show made-up demo data (invented breweries and beers).',
    ])]),
])

h2('Names Used in This Guide', 'names')
blocks([
    ('Introduction', 'Two systems are involved, and both have screens you click on. To keep them apart, this guide always uses these names.'),
    ('Names', [('table', ['Name', 'What It Is'], [
        ['**PMB Inventory Manager**', 'This application (called Keg Inventory Manager up to v1.0.1): the web page that tracks keg cost, pours, stock and profit. One program file, beer_manager.py, with its own database, master_beer.sqlite3.'],
        ['**PMB**', 'PourMyBev, the self-pour system on the taps.'],
        ['**PMB Wall**', 'The PourMyBev screens at the taps. With an admin card they give the keg menus **Configure Valves** (which beer and keg size is on a line) and **Set Keg Levels** (how full the keg is).'],
        ['**PMB Portal**', 'PourMyBev\'s management software on the PMB computer: products, cards, happy hours, and the **Send config update notification to all clients** button.'],
        ['**PMB backup**', 'The copy of PourMyBev\'s data that the PMB computer saves every night: a folder of .sqlite3 files, or a zip. PMB Inventory Manager reads it.'],
        ['**PMB computer**', 'The computer that runs the PMB Portal. This guide calls it **PMB-PC** in examples; use your computer\'s own name.'],
        ['**Live system**', 'The one copy of PMB Inventory Manager that imports the PMB backups, normally on the PMB computer. Every other copy is a **local copy**.'],
    ], T2)]),
    ('Note', 'Every instruction starts with the system it is done in: **PMB Wall**, **PMB Portal** or **PMB Inventory Manager**, followed by the screen.'),
])

h2('Key Terms', 'terms')
blocks([
    ('Introduction', 'These terms are used throughout the guide and on the screens.'),
    ('Kegs and Taps', [('table', ['Term', 'Meaning'], [
        ['Tap', 'One numbered line on the wall. Every 3 taps share one PourMyBev controller (a "device").'],
        ['PLU', 'PourMyBev\'s product number. Pours are matched to kegs by PLU, so it must be PourMyBev\'s real number.'],
        ['Cooler keg', 'A received keg that is not on a tap yet (status IN_COOLER).'],
        ['Ledger', 'The history of every keg that has been on a tap: tap, PLU, size, cost, tapped time, kicked time.'],
        ['Kicked', 'Finished: the keg came off its tap. Its figures move to the **Kicked Keg Archive**.'],
    ], T2)]),
    ('Pours and Money', [('table', ['Term', 'Meaning'], [
        ['Paid pour', 'A pour charged more than $0. Counts as sales and COGS.'],
        ['Comp', 'A $0 pour on a staff or admin card. Counts against the keg as a comp.'],
        ['Cleaning pour', 'A $0 pour on a cleaning card, mostly water. Counts against the keg only if Settings says so.'],
        ['Unassigned pours', 'Pours that no keg in the ledger covers. They have no cost until a keg is added.'],
        ['Unaccounted', 'Beer that left a keg without being recorded as a pour: foam, dumping, meter drift, or a wrong keg size.'],
    ], T2)]),
    ('Brewery and Vendor', 'Each keg has two supplier fields. **Brewery** is who makes it; it comes from PourMyBev\'s product list. **Vendor (distributor)** is who you bought it from; you enter it when receiving.'),
])

h2('How PMB Inventory Manager Works', 'how')
blocks([
    ('Introduction', 'Every report is rebuilt from two things: the pours imported from PMB backups, and the kegs you enter. Fix a keg and every report follows.'),
    ('Process', [('table', ['Stage', 'What Happens'], [
        ['1. Delivery', 'You receive each keg from its invoice: cost, size, vendor. It waits in the cooler.'],
        ['2. On tap', 'Staff put the keg on at the PMB Wall (Set Keg Levels, and Configure Valves for a different beer).'],
        ['3. Import', 'The nightly import reads the PMB backup: every pour, the product list and what is on each tap. It closes the old keg and puts the received keg from the cooler on tap.'],
        ['4. Matching', 'Each pour is tied to the keg that was on that tap at that moment, so it carries that keg\'s cost per ounce.'],
        ['5. Reports', 'Sales, ounces, cost and profit add up per keg, per day and per month: the tap wall, the archive, Month-End and Planning.'],
    ], T2)]),
    ('Principle', 'Receiving is the step that cannot be skipped: it is where a keg\'s cost, size and vendor come from, however it later goes on tap.'),
    ('Related', '[[routine|The Everyday Routine]] · [[import|Importing PMB Backups]] · [[calc|How the Numbers Are Calculated]]'),
])

h2('The Everyday Routine', 'routine')
blocks([
    ('Introduction', 'Three habits keep the numbers right. Everything else is checking and fixing.'),
    ('Rules', [('table', ['Habit', 'Why'], [
        ['Receive every keg (or case of bottles) in PMB Inventory Manager from its invoice.', 'It is the only place the keg\'s cost and size come from.'],
        ['Set every new keg on the PMB Wall when it goes on.', 'The import sees the change and swaps the keg in PMB Inventory Manager by itself.'],
        ['Import a PMB backup at least once between two keg changes on the same tap.', 'A backup holds only each line\'s latest state. The nightly import takes care of this.'],
    ], T2)]),
    ('Quick Start', [('table', ['When…', 'Go To'], [
        ['A keg delivery arrives', '[[receive|Receiving a Keg Delivery]]'],
        ['A keg runs out and the next one goes on', '[[onsituations|Situations: A Keg Goes On]]'],
        ['A keg comes off early (bad, stale, moved)', '[[offsituations|Situations: A Keg Comes Off]]'],
        ['A cost, size, date or name is wrong', '[[editkeg|Editing a Keg]]'],
        ['Deciding what to order', '[[lowkegs|Highlighting Kegs Running Low]]'],
        ['The month has ended', '[[eomproduce|Producing the Month-End Report]]'],
        ['Something looks odd', '[[trouble|Troubleshooting]]'],
    ], T2)]),
])

h2('Daily and Monthly Checks', 'checks')
blocks([
    ('Introduction', 'With the nightly import set up, these short checks keep the figures ready for month-end.'),
    ('Every Morning', [('bullets', [
        'The **Latest Keg / Sales Data** badge shows yesterday. If not, import by hand and read the import bar\'s message.',
        'The **Kegs Missing Cost** tile shows 0. If not, enter the real costs.',
        'The **Live 30-Tap Wall** has no keg showing **$0 – set cost**, and no keg that went on is still in the cooler.',
        'Yesterday\'s deliveries are received.',
    ])]),
    ('Last Day of the Month', [('bullets', [
        'Enter that day\'s deliveries and any keg changes PourMyBev didn\'t record, with their real times.',
        'Nothing else: the nightly import picks up the whole day.',
    ])]),
    ('First of the Month', [('bullets', [
        'Confirm the last import ran: the badge shows the month\'s last day (or the 1st).',
        'Clear the **Kegs Missing Cost** tile and the month\'s rows on the **Unassigned Pours** tab.',
        'On the **Month-End (EOM)** tab, clear the warnings, then download the Excel workbook.',
        'Make sure a copy of the database from today is safe (the daily copy, or a download).',
    ])]),
    ('Note', 'Kegs that run across month end need no special handling: monthly totals split them by the ounces poured each day.'),
])

# ==================================================================================
h1('Getting Started', 'start')
blocks([
    ('Introduction', 'This section explains the ways PMB Inventory Manager can be used, how to install it, and how to build its database from a first PMB backup.'),
    ('Purpose', 'The purpose of this section is to get PMB Inventory Manager installed and showing your tap wall.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[ways|Ways to Use PMB Inventory Manager]]', 'The live system, laptop copies, and browsers on the network.'],
        ['[[install|Installing PMB Inventory Manager]]', 'The installers and what they set up.'],
        ['[[firstdb|Building the Database]]', 'The first import from a PMB backup.'],
        ['[[copybackup|Copying a PMB Backup to Another Computer]]', 'Zipping your own PMB backup to try it elsewhere.'],
        ['[[demodata|Trying It with Demo Data]]', 'Made-up data, without a PourMyBev system.'],
        ['[[openpage|Opening the Page]]', 'The address, the password, and stopping it.'],
    ], T2)]),
])

h2('Ways to Use PMB Inventory Manager', 'ways')
blocks([
    ('Introduction', 'One copy is the live system; every other computer either opens the live system in a browser or opens its own copy of last night\'s data.'),
    ('Ways', [('table', ['Where', 'What It Is', 'Changes'], [
        ['**The PMB computer**', 'The live system. Runs all the time, imports the PMB backup every night, saves a daily database copy.', 'Saved for everyone'],
        ['**Any browser on the network**', 'Opens the live system, for example at **PMB-PC:8586**, with the page password.', 'Saved for everyone'],
        ['**A laptop**', 'Opens a **copy** of last night\'s database from a cloud-synced folder, for reports away from the venue.', 'Stay on that laptop'],
    ], T3E)]),
    ('Label', 'A label next to the version on the page says which one you are on: green **LIVE** on the live system, amber **LOCAL COPY** with the date of the copy on a laptop.'),
    ('Related', '[[away|Working Away from the Venue]]'),
])

h2('Installing PMB Inventory Manager', 'install')
blocks([
    ('Introduction', 'PMB Inventory Manager is one Python file. The installers set up Python, the program and its start-up; **INSTALL.md** in the project gives every step.'),
    ('Installers', [('table', ['Installer', 'For', 'What It Sets Up'], [
        ['…-PMB-Server-Setup.exe', 'The PMB computer (Windows)', 'Python and its packages, the program, the page password, the start-up task, the nightly import and backup copy, the 2:00 am backup zip'],
        ['…-Laptop-Setup.exe', 'A Windows laptop', 'Python, the program, the cloud folder with the daily copies, a Desktop icon'],
        ['…-Linux.run', 'A Linux laptop', 'A private Python environment, the program, the backups folder, a menu entry'],
    ], T3)]),
    ('Requirements', [('bullets', [
        'Python 3.9 or newer (the installers add it if missing).',
        '**openpyxl** for the Excel downloads, and **tzdata** on Windows for time zones (the installers add both).',
        'A PMB backup: a folder, or a zip, holding data_raw.sqlite3 and config.sqlite3.',
    ])]),
    ('Without an Installer', 'Put beer_manager.py in a folder, install the packages with **pip install openpyxl tzdata**, and start it from a terminal in that folder (see [[firstdb|Building the Database]]).'),
    ('Note', 'Windows shows **Windows protected your PC** the first time, because the installers are not code-signed: click **More info**, then **Run anyway**.'),
])

h2('Building the Database', 'firstdb')
blocks([
    ('Introduction', 'The first import builds the database from a PMB backup: the products, every pour, and one keg on each tap from what PourMyBev says is pouring now.'),
    ('Before Starting', 'Decide whether to keep all history or start from a date. Starting from a date means fewer old pours to tie to kegs (see [[purge|Purging Older Data]]).'),
    ('Building the Database', [('steps', [
        ('**Terminal**: open a terminal in the folder that holds beer_manager.py.', 'The prompt shows that folder.'),
        ('Type **python3 beer_manager.py --sync <PMB backup>** (on Windows, **python**). To start from a date, add **--purge-before 2026-07-01**.', 'The import runs and prints [INGEST SUCCESS].'),
        ('Wait for the line **Starting PMB Inventory Manager**.', 'The page is being served on port 8586.'),
        ('**Browser**: open **localhost:8586**.', 'The Live 30-Tap Wall shows a keg on each tap.'),
        ('**Kegs Missing Cost** tile: click it and enter each keg\'s cost.', 'The tile shows 0.'),
    ])]),
    ('Results', [('bullets', [
        'The database master_beer.sqlite3 is created in the folder.',
        'Kegs the first import creates have $0 cost and the note **COST UNKNOWN, edit keg cost**.',
        'Pours from kegs that finished before this backup are listed on the **Unassigned Pours** tab.',
    ])]),
])

h2('Copying a PMB Backup to Another Computer', 'copybackup')
blocks([
    ('Introduction', 'To try PMB Inventory Manager on another computer with your own data, copy the newest PMB backup as one zip file and import it there.'),
    ('Where the Backups Are', 'On the PMB computer, PourMyBev saves a backup every night in **C:\\Program Files (x86)\\Table Tap Go Server\\backups**: one folder per night, named by date and time (for example 2026-12-03_00-44), each holding data_raw.sqlite3 and config.sqlite3.'),
    ('Zipping a Backup', [('steps', [
        ('**PMB computer → File Explorer**: open the backups folder.', 'One folder per night is listed.'),
        ('Click the **Name** heading so the newest folder is at the top.', ''),
        ('Right-click the newest folder → **Compress to ZIP file** (Windows 10: **Send to → Compressed (zipped) folder**).', 'Windows asks to put the zip on the Desktop, because it cannot write in Program Files.'),
        ('Click **Yes**.', 'The zip (for example 2026-12-03_00-44.zip) is on the Desktop.'),
        ('Copy the zip to a USB drive or a cloud folder.', ''),
    ])]),
    ('Importing It', [('steps', [
        ('**Other computer → PMB Inventory Manager → import bar**: click **Choose File** and pick the zip.', ''),
        ('Click **Import Selected File**.', 'The products, every pour and the kegs on tap now are imported.'),
    ])]),
    ('Notes', [('bullets', [
        'With the PMB-Server installer, the 2:00 am task already saves these zips in **C:\\PMB Backups**: copy one from there instead.',
        'The zip holds your sales and card data: keep it private.',
        'Pours from kegs finished before the backup are not tied to a keg yet (see [[purge|Purging Older Data]]).',
    ])]),
])

h2('Trying It with Demo Data', 'demodata')
blocks([
    ('Introduction', 'A year of made-up data for a 30-tap wall: fake PMB backups, keg delivery invoices, and a demo database built from them. No PourMyBev system is needed.'),
    ('Ready-Made', 'Each release on GitHub has a **…-Demo-Data.zip**. Unzip it, then either restore its **master_beer.sqlite3** with **Backup / Offline Copy → Restore a copy** (never on the PMB computer: it replaces the database), or import its **PMB backup ….zip** into an empty copy ([[copybackup|Copying a PMB Backup to Another Computer]]).'),
    ('Making It Yourself', [('steps', [
        ('**Terminal**, in the project folder: **python3 demo/make_pmb_backups.py**', 'Fake PMB backups are in demo-data/PMB Backups, and delivery CSV files in demo-data/Keg Deliveries.'),
        ('**python3 demo/build_demo_db.py**', 'About a minute later, demo-data/master_beer.sqlite3 holds the year, imported the same way as at a venue.'),
        ('**python3 beer_manager.py --db demo-data/master_beer.sqlite3 --backup-dir "demo-data/PMB Backups"**', 'The page at **localhost:8586** shows the demo.'),
    ])]),
    ('What It Holds', [('bullets', [
        'Invented breweries and beers, seasonal beers on six rotating taps, wine, margaritas and root beer.',
        'About 140 pours a day, busier on weekends and in summer; staff comps, weekly line cleaning, monthly happy hours.',
        'A few kegs that ran dry early, went bad (with a credit) or went stale, and one keg that was never received.',
    ])]),
    ('Note', 'demo/README.md lists the options, for example **--years 2** for a longer history (slower to build).'),
])

h2('Opening the Page', 'openpage')
blocks([
    ('Introduction', 'While PMB Inventory Manager runs, its page can be opened from any browser on the same network.'),
    ('Addresses', [('table', ['From', 'Address'], [
        ['The computer running it', '**localhost:8586**'],
        ['Another computer on the network', 'The computer\'s name or address and the port, for example **PMB-PC:8586**'],
    ], T2)]),
    ('Opening the Page', [('steps', [
        ('**Browser**: type the address and press Enter.', 'A password box appears if a page password is set.'),
        ('Type the page password (any user name) and click **Sign in**.', 'The page opens on the **Live 30-Tap Wall** tab.'),
    ])]),
    ('Notes', [('bullets', [
        'Without a page password anyone on the network can change kegs. The PMB computer installer always sets one; it is kept in keg_password.txt in the data folder.',
        'Several people can use the page at once. It updates itself within a second when someone else saves a change, and waits while you are typing.',
        'Never expose the page to the internet.',
    ])]),
])

# ==================================================================================
h1('The Main Screen', 'mainscreen')
blocks([
    ('Introduction', 'The page has four layers, top to bottom: the header, the import bar, the summary tiles, and a row of tabs with their reports (see the Main Screen).'),
    ('Purpose', 'The purpose of this section is to introduce the parts of the main screen.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[header|The Header]]', 'The title, the data badges, and the buttons for receiving, swapping, exporting, backups, settings and help.'],
        ['[[import|The Import Bar]]', 'Importing PMB backups and setting the data start date.'],
        ['[[tiles|The Summary Tiles]]', 'Counts that need attention, each a shortcut to the list behind it.'],
        ['[[tabs|The Tabs]]', 'The tap wall, the cooler, the history and every report.'],
    ], T2)]),
    ('Scope', 'The remaining parts of this section provide details on each part. Each tab has its own section later in the guide.'),
])
screen_page('The Main Screen', 'main.png', 'mainshot')

h2('The Header', 'header')
blocks([
    ('Introduction', 'The header shows the version, which copy you are on, how fresh the data is, and the buttons for tasks that are not tied to one tab.'),
    ('Header', ('image', 'header.png', 4.8)),
    ('Badges', [('table', ['Item', 'What It Shows'], [
        ['**LIVE** / **LOCAL COPY** label', 'Green on the live system; amber on a laptop copy, with the computer and time the copy was taken. Hover for details.'],
        ['**Latest Keg / Sales Data**', 'The newest pour imported and the PMB backup it came from. More than a day old means the nightly import didn\'t run.'],
        ['**Latest Inventory Update**', 'When a keg was last received, tapped or changed.'],
    ], T2)]),
    ('Buttons', [('table', ['Button', 'Description'], [
        ['**+ Receive Keg Delivery**', '[[receive|Receiving a Keg Delivery]]'],
        ['**+ Receive Bottles**', '[[bottles|Receiving Bottles]]'],
        ['**Tap / Swap Keg (1-30)**', '[[swap|Swapping a Keg]]'],
        ['**Browse & Export CSVs**', '[[export|Exporting Reports]]'],
        ['**Backup / Offline Copy**', '[[backup|Backing Up and Restoring]]'],
        ['**Settings**', '[[settings|The Settings Window]]'],
        ['**Stop / Restart**', '[[power|Stopping and Restarting]]'],
        ['**Help / Guide**', 'Opens this guide (PDF) in a new browser tab.'],
    ], T2)]),
])

h2('The Import Bar', 'import')
blocks([
    ('Introduction', 'The import bar reads a PMB backup into PMB Inventory Manager. On the live system the nightly import does this by itself; import by hand when you want today\'s numbers.'),
    ('Import Bar', ('image', 'importbar.png', 4.8)),
    ('Parts', [('table', ['Part', 'Description'], [
        ['Status line', 'When the last import ran, from which backup, the data start date, and the automatic import schedule.'],
        ['**Import from POS folder**', 'The live system only: the backups in PourMyBev\'s backup folder, newest first.'],
        ['**Choose File** + **Import Selected File**', 'A PMB backup zip from this computer.'],
        ['**Import Folder…**', 'A PMB backup that is a folder (the one holding data_raw.sqlite3 and config.sqlite3).'],
        ['**Data starts on** + **Purge Older Data**', '[[purge|Purging Older Data]]'],
    ], T2)]),
    ('Importing a Backup', [('steps', [
        ('**PMB Inventory Manager → import bar**: pick the newest backup in the list, or click **Choose File** or **Import Folder…**.', 'The backup is selected.'),
        ('Click **Import from POS folder** (or **Import Selected File**).', 'A green banner lists the new pours, the kegs swapped from PourMyBev, and pours still not tied to a keg.'),
    ])]),
    ('Notes', [('bullets', [
        'Each PMB backup holds every pour since PourMyBev was installed, so the newest one is enough. Importing a backup again does no harm.',
        'An import never changes costs, sizes, notes or times you entered.',
    ])]),
])

h2('The Summary Tiles', 'tiles')
blocks([
    ('Introduction', 'The tiles count what needs attention. Click a tile to go to the list behind it.'),
    ('Summary Tiles', ('image', 'tiles.png', 4.8)),
    ('Tiles', [('table', ['Tile', 'Shows'], [
        ['Active Taps', 'Taps with a keg on, out of 30.'],
        ['Cooler Backup Kegs', 'Kegs waiting in the cooler (and bottle stock).'],
        ['Low Taps', 'Kegs below the % set on the tap wall, plus taps that are OUT. Click to show only those.'],
        ['Run Out Within N Days', 'Kegs forecast to run out within the days set on the tap wall, and how many have no spare.'],
        ['Active Revenue', 'Sales so far on the kegs now on tap.'],
        ['Kegs Missing Cost', 'Kegs with a $0 cost. Click to open the ledger.'],
        ['Pours Not Tied to a Keg', 'Unassigned pours and their sales. Click to open that tab.'],
        ['Latest Sales / Keg Data', 'The newest sale date and the newest tapping.'],
    ], T2)]),
    ('Note', 'Red figures flag something to check, such as a $0 keg cost or a finished keg whose yield is under 70% or over 115%.'),
])

h2('The Tabs', 'tabs')
blocks([
    ('Introduction', 'Each tab shows one report. Its settings bar and column headings stay at the top while its rows scroll.'),
    ('Tabs', [('table', ['Tab', 'What It Lists'], [
        ['[[tapwall|Live 30-Tap Wall]]', 'Each tap\'s keg: what is left, pour rate, run-out date, spare, cost per ounce, profit.'],
        ['[[cooler|Cooler Inventory]]', 'Kegs in the cooler, and bottles on hand.'],
        ['[[ledger|Keg Ledger]]', 'Every keg ever on a tap, newest first.'],
        ['[[unassigned|Unassigned Pours]]', 'Runs of pours with no keg.'],
        ['[[daily|Daily Sales Summary]]', 'Sales per day, tap and keg.'],
        ['[[archive|Kicked Keg Archive]]', 'Finished kegs: yield, velocity, revenue, net profit.'],
        ['[[eom|Month-End (EOM)]]', 'One month\'s opening and closing stock, purchases, sales and pour cost.'],
        ['[[cards|Cards by Day]]', 'Pours per day for each named PourMyBev card.'],
        ['[[planning|Planning]]', 'What sells best each season and what to buy next.'],
    ], T2)]),
    ('Edit Log', 'The **Edit Log** tab lists every correction, with what changed from and to (see [[ledger|The Keg Ledger and Edit Log]]).'),
])

# ==================================================================================
h1('The Live Tap Wall', 'tapwall')
blocks([
    ('Introduction', 'The **Live 30-Tap Wall** tab shows the keg on each tap right now, and highlights kegs that need attention (see the Live 30-Tap Wall screen).'),
    ('Purpose', 'The purpose of this section is to introduce the tap wall\'s columns, its highlights and its buttons.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[tapcols|Columns of the Tap Wall]]', 'What each column shows.'],
        ['[[tapbuttons|Row Buttons and Downloads]]', 'Edit, Swap, Move, PMB level, and the two downloads.'],
        ['[[lowkegs|Highlighting Kegs Running Low]]', 'The % left and days settings, and ordering from them.'],
        ['[[freshwarn|Freshness Warnings]]', 'Kegs past, or likely to go past, their freshness.'],
    ], T2)]),
    ('Scope', 'The remaining parts of this section provide details on each part.'),
])
screen_page('The Live 30-Tap Wall', 'tapwall.png', 'tapwallshot')

h2('Columns of the Tap Wall', 'tapcols')
blocks([
    ('Introduction', 'Each row is one tap and the keg on it now.'),
    ('Columns', [('table', ['Column', 'Description'], [
        ['Tap, Keg ID, PLU', 'The tap number, PMB Inventory Manager\'s keg number, and PourMyBev\'s product number.'],
        ['Beverage, Brewery / Vendor', 'The keg\'s name, with any warning under it; who makes it and who sold it.'],
        ['Tapped At, Size (oz)', 'When the keg went on, and its size in ounces.'],
        ['Poured, Rem (oz), % Left', 'Ounces poured so far (paid and comps), ounces left, and the share left.'],
        ['Velocity (oz/day)', 'The pour rate used for the forecast, with the period it was measured over.'],
        ['Runs out in', 'Days left and the expected date. "May be empty now" means the date has passed.'],
        ['Spare', 'Kegs of the same product in the cooler; **none – order** names the vendor.'],
        ['Cost/oz, Profit', 'Keg cost ÷ size; sales so far minus the cost of what was poured.'],
    ], T2)]),
    ('Note', 'A tap that shows **OUT – no keg on this tap** has had its keg marked finished while PourMyBev still has a beer on the line. The next import clears it once the new keg is set on the PMB Wall.'),
])

h2('Row Buttons and Downloads', 'tapbuttons')
blocks([
    ('Introduction', 'Each row has buttons for that tap\'s keg, and the settings bar has two downloads.'),
    ('Row Buttons', [('table', ['Button', 'Description'], [
        ['**Edit**', 'Opens the keg editor: [[editkeg|Editing a Keg]].'],
        ['**Swap**', 'Puts a cooler keg on this tap: [[swap|Swapping a Keg]].'],
        ['**Move**', 'Moves this keg to another tap: [[move|Moving a Keg to Another Tap]].'],
        ['**PMB level**', 'Works out the capacity and % full to set on the PMB Wall: [[sizes|When a Keg\'s Size Was Wrong]].'],
    ], T2)]),
    ('Downloads', [('table', ['Button', 'Description'], [
        ['**Pricing planner**', 'An Excel workbook to try prices and happy hours: [[pricing|The Pricing Planner]].'],
        ['**Run-out forecast CSV**', 'Every keg with its days left, run-out date, spare and vendor, for a spreadsheet or an email to the distributor.'],
    ], T2)]),
    ('Note', 'The forecast is only as fresh as the last import. When the newest pour is more than 2 days old, a warning says so.'),
])

h2('Highlighting Kegs Running Low', 'lowkegs')
blocks([
    ('Introduction', 'Two settings at the top of the tab highlight kegs that need ordering or replacing. Each browser remembers its own values.'),
    ('Settings', [('table', ['Setting', 'Highlights'], [
        ['**below __ % left**', 'Kegs with less than that share left: red.'],
        ['**running out within __ days**', 'Kegs expected to run out within that many days: amber.'],
        ['(always)', 'Taps that are OUT: red.'],
    ], T2)]),
    ('Ordering from the Tap Wall', [('steps', [
        ('**PMB Inventory Manager → Live 30-Tap Wall**: set **running out within** to your delivery lead time plus a few days.', 'Kegs that will run out by then turn amber.'),
        ('Tick **show only highlighted**.', 'Only the highlighted taps are listed, with a **Show all 30 taps** button.'),
        ('Order every keg whose **Spare** column says **none – order**.', 'The column names the vendor to order from.'),
        ('Optional: click **Run-out forecast CSV**.', 'The same list downloads as a file.'),
    ])]),
    ('Notes', [('bullets', [
        'Leave a box empty to turn that check off. A keg that meets both shows red.',
        'The pour rate is the last 14 days of imported data; a keg on tap under 3 days uses its average since tapping.',
    ])]),
])

h2('Freshness Warnings', 'freshwarn')
blocks([
    ('Introduction', 'Every drink has a freshness life once tapped. Kegs that pour slowly can outlast it, so the tap wall warns about them.'),
    ('Warnings', [('table', ['Warning', 'Meaning and What to Do'], [
        ['Red **past its freshness – test it**', 'The keg has been on tap longer than its life. Pour a taste; if it is off, swap it as **Old / stale**.'],
        ['Orange **may go stale before empty**', 'At its pace the keg runs out after its freshness date. Promote it, or buy a smaller keg next time.'],
    ], T2)]),
    ('Default Freshness (days)', [('table', ['Planning Group', 'Days'], [
        ['Light lager / easy-drinking; Dark / malty / seasonal; Cider / seltzer', '90'],
        ['Wheat / fruit beer; Wine; Other', '60'],
        ['IPA / pale ale', '45'],
        ['Margaritas', '180'],
        ['Non-alcoholic (cold brew, kombucha); root beer and sodas', '30; 120'],
    ], T2)]),
    ('Note', 'Change the days for your venue on the **Planning** tab (see [[styles|Styles, Seasonals and Freshness]]).'),
])

# ==================================================================================
h1('Receiving Stock', 'receiving')
blocks([
    ('Introduction', 'Every keg and case of bottles is received in PMB Inventory Manager from its invoice. Receiving gives the keg its cost, size and vendor.'),
    ('Purpose', 'The purpose of this section is to explain how to receive kegs and bottles.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[receive|Receiving a Keg Delivery]]', 'The Receive window, one product at a time.'],
        ['[[invoice|Reading an Invoice]]', 'What cost, size and date to enter.'],
        ['[[csv|Receiving a Delivery from a CSV File]]', 'Many kegs at once.'],
        ['[[pending|Kegs Without a PLU Yet]]', 'Kegs of a product PourMyBev doesn\'t have yet.'],
        ['[[newbeer|Adding a New Beer to PourMyBev]]', 'The PMB Portal steps for a brand-new product.'],
        ['[[bottles|Receiving Bottles]]', 'Bottles that are poured into custom kegs.'],
        ['[[fill|Filling a Keg from Bottles]]', 'Turning bottles into a keg.'],
    ], T2)]),
])

h2('Receiving a Keg Delivery', 'receive')
blocks([
    ('Introduction', 'Do this when the delivery arrives, from the invoice. One cooler row is created per keg.'),
    ('Button Action', ['Pressing **+ Receive Keg Delivery** displays this window, which adds kegs to the cooler.', ('image', 'receive.png', 2.4)]),
    ('Receiving a Keg', [('steps', [
        ('**PMB Inventory Manager → header**: click **+ Receive Keg Delivery**.', 'The Receive window opens.'),
        ('**PLU**: start typing the PLU or name and pick from the list. Leave it blank if PourMyBev doesn\'t have the product yet.', 'Name, brewery, category and retail $/oz fill in; the vendor last used is suggested.'),
        ('Enter **Quantity**, **Size (oz)**, **Keg Cost ($)** (one keg, no deposit) and **Received Date** (the invoice date).', 'The fields show what you typed.'),
        ('Check **Vendor (distributor)**, put the invoice number in **Notes**, and click **Save to Cooler**.', 'The kegs are listed on the **Cooler Inventory** tab.'),
    ])]),
    ('Notes', [('bullets', [
        'A PLU must be PourMyBev\'s real number. A keg with a wrong PLU never collects pours. When unsure, leave it blank.',
        'The Size, PLU and Vendor fields show their whole list when clicked; typing highlights the first match.',
    ])]),
])

h2('Reading an Invoice', 'invoice')
blocks([
    ('Introduction', 'An invoice line becomes one Receive with a quantity. These rules keep costs and months right.'),
    ('Rules', [('table', ['Field', 'Rule'], [
        ['Keg Cost', 'The unit price, not the deposit. Keg deposits and empty-keg credits come back separately; leave them out.'],
        ['Size', 'From the invoice description (table below).'],
        ['Received Date', 'The invoice date. It decides which month the keg counts as a purchase.'],
        ['Vendor', 'The distributor on the invoice; the invoice number goes in Notes.'],
    ], T2)]),
    ('Keg Sizes', [('table', ['Keg on the Invoice', 'Size to Enter (oz)'], [
        ['1/2 bbl (half barrel, 15.5 gal)', '1984'],
        ['1/4 bbl (quarter barrel, pony keg)', '992'],
        ['1/6 bbl (sixth barrel, sixtel)', '660'],
        ['5 gal (corny keg: wine, cold brew)', '640'],
        ['50 L (European keg)', '1690'],
    ], T2)]),
    ('Already on Tap?', 'If the keg went on before the invoice was entered (the import created it at $0), don\'t receive it: open it with **Edit** on the tap wall and enter the cost, size, received date and vendor there.'),
])

h2('Receiving a Delivery from a CSV File', 'csv')
blocks([
    ('Introduction', 'For a delivery of many kegs, fill in one CSV file instead of the form once per beer. Each row is one beer; **quantity** is how many kegs of it.'),
    ('Columns', [('table', ['Column', 'What to Put'], [
        ['beverage_name', 'The beer\'s name (required unless the PLU is one PourMyBev knows)'],
        ['quantity, size', 'Number of kegs (blank = 1); ounces or 1/2 bbl, 1/4 bbl, 1/6 bbl, 5 gal, 50 L (required)'],
        ['keg_cost_each', 'The cost of ONE keg (required)'],
        ['plu', 'PourMyBev\'s PLU, if it has the product (blank = PLU pending)'],
        ['brewery, distributor, category, retail_per_oz', 'As in the form; blanks are filled from PourMyBev when the PLU is known'],
        ['received_date, notes', '2026-11-25 or 11/25/2026 (blank = today); the invoice number'],
    ], T2)]),
    ('Importing a Delivery CSV', [('steps', [
        ('**PMB Inventory Manager → header → + Receive Keg Delivery**: click **CSV template**.', 'keg_delivery_template.csv downloads.'),
        ('**Spreadsheet program**: replace the EXAMPLE rows with the delivery and save as CSV.', 'The file is ready.'),
        ('**Receive window**: click **Import a delivery CSV…** and pick the file.', 'A green message lists the kegs added, or a box lists each row\'s problem.'),
    ])]),
    ('Rules', [('bullets', [
        'A file is all or nothing: if any row has a problem, nothing from it is added.',
        'The same file is never imported twice, and rows starting with EXAMPLE are skipped.',
    ])]),
    ('Watched Folder', 'On the live system, a CSV dropped in the **Keg Deliveries** folder (inside the daily-copy folder) is imported within a few minutes and moved to **Imported**, or to **Problems** with a note.'),
])

h2('Kegs Without a PLU Yet', 'pending')
blocks([
    ('Introduction', 'A keg can arrive before its product exists in PourMyBev. Receive it with the PLU blank; the cooler shows **pending**. The import fills the PLU in when the keg goes on tap.'),
    ('How the Import Finds the Keg', [('numbered', [
        'A cooler keg with the same PLU, oldest delivery first; if none,',
        'a PLU-pending keg whose name matches PourMyBev\'s product name.',
    ])]),
    ('Matching Names', [('bullets', [
        'Capitals, punctuation and spaces inside words are ignored.',
        'Two names match when one contains the other ("Hazy Days" and "Riverbend Hazy Days"), or they share two words of three letters or more.',
        'Generic words count too, so receive the keg under the brewery\'s product name, the same name typed into the PMB Portal.',
    ])]),
    ('Who Wins', [('table', ['Detail', 'Comes From'], [
        ['PLU', 'PourMyBev: the import writes it onto the keg.'],
        ['Name, brewery, vendor, category, size, cost, date', 'What you entered. The import never overwrites them.'],
        ['Retail $/oz', 'PourMyBev, only if you left it blank.'],
    ], T2)]),
    ('If No Keg Matched', 'The import puts a $0 keg on and your keg stays in the cooler. Fix it with **Edit** on that tap → **Is this really a keg from the cooler?** → pick your keg → **Use this cooler keg**.'),
])

h2('Adding a New Beer to PourMyBev', 'newbeer')
blocks([
    ('Introduction', 'Before a keg of a beer you have never sold can go on the PMB Wall, PourMyBev needs the product. Do this when you order the beer.'),
    ('Adding a Product', [('steps', [
        ('**PMB Portal → product list**: search for the beer.', 'If it is there (from a past rotation), check it is active and its price is current; go to step 4.'),
        ('**PMB Portal**: add the product: name, brewery, style, ABV, description, image, product type, price per oz.', 'PourMyBev gives the product a PLU.'),
        ('**PMB Portal**: click **Send config update notification to all clients**.', 'The PMB Wall screens know the new beer.'),
        ('**PMB Inventory Manager → + Receive Keg Delivery**: receive the keg with the new PLU.', 'The keg is in the cooler.'),
        ('**PMB Wall → admin card → Configure Valves**: the new beer and keg size on the line; then **Set Keg Levels** 100%.', 'The next import puts the keg on that tap.'),
    ])]),
    ('Product Type', 'PourMyBev\'s product type sets the category on Month-End: Beer, Wine, Liquor or Non-Alcoholic.'),
    ('Style and ABV', 'Fill in the style and ABV: Planning uses them to group beers and plan keg sizes.'),
])

h2('Receiving Bottles', 'bottles')
blocks([
    ('Introduction', 'Some drinks, such as a margarita mix, come in bottles that are poured into a custom keg. PMB Inventory Manager keeps the bottles in stock by count until you pour them into a keg.'),
    ('Button Action', ['Pressing **+ Receive Bottles** displays this window.', ('image', 'bottles.png', 2.8)]),
    ('Receiving Bottles', [('steps', [
        ('**PMB Inventory Manager → header**: click **+ Receive Bottles**.', 'The Receive Bottles window opens.'),
        ('Pick the **PLU** (or type the product), then the **Bottle size**.', 'Name, brand and vendor fill in. Category stays Liquor.'),
        ('Enter **Bottles**, **Cost per bottle** (no deposit), **Received** and **Notes**.', 'The window shows the total ounces and cost.'),
        ('Click **Save bottles**.', 'A lot (L1, L2, …) appears under **Bottles on hand** on the Cooler Inventory tab.'),
    ])]),
    ('Bottle Sizes', [('table', ['Bottle', 'Ounces'], [['1.75 L', '59.2'], ['1 L', '33.8'], ['750 mL', '25.4'], ['375 mL', '12.7']], T2)]),
])

h2('Filling a Keg from Bottles', 'fill')
blocks([
    ('Introduction', 'Filling turns bottles into a cooler keg with exactly those bottles\' ounces and cost. Each fill of the custom keg is one keg.'),
    ('Button Action', ['Pressing **Fill keg from bottles** on the Cooler Inventory tab displays this window.', ('image', 'fill.png', 3.3)]),
    ('Filling a Keg', [('steps', [
        ('**PMB Inventory Manager → Cooler Inventory**: click **Fill keg** on the bottle line.', 'The Fill keg window opens.'),
        ('Enter **Bottles poured in** (part of a bottle is fine, for example 6.5) and **Filled at**.', 'The line below shows the keg\'s size and cost.'),
        ('Click **Fill keg**.', 'A keg is in the cooler; the bottles leave stock, oldest delivery first.'),
        ('**PMB Wall → admin card → Set Keg Levels**: the line, 100%.', 'The next import puts the fill on tap.'),
    ])]),
    ('Other Bottle Tasks', [('table', ['Task', 'Where'], [
        ['Top up a keg without emptying it', '**Edit** on its tap → **Top up from bottles** → **Add to this keg**'],
        ['Correct a lot, or record a broken bottle', 'Cooler Inventory → **Edit** on the lot (**Count correction**)'],
    ], T2)]),
    ('Note', 'Deleting a keg that was filled from bottles puts its bottles back in stock.'),
])

# ==================================================================================
h1('Kegs Going On and Coming Off', 'onoff')
blocks([
    ('Introduction', 'Normally a keg change takes one step on the PMB Wall; the next import makes the change in PMB Inventory Manager. This section explains how, and what to do when something is different.'),
    ('Purpose', 'The purpose of this section is to explain keg changes, swaps and moves.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[importswap|How the Import Changes Kegs]]', 'How the import tells a new keg from a correction.'],
        ['[[pmbwall|What to Do on the PMB Wall]]', 'Configure Valves and Set Keg Levels for each case.'],
        ['[[swap|Swapping a Keg]]', 'Recording a keg change in PMB Inventory Manager.'],
        ['[[reasons|Why a Keg Came Off]]', 'The reasons and how each counts.'],
        ['[[move|Moving a Keg to Another Tap]]', 'Grouping beers without losing a keg\'s history.'],
        ['[[onsituations|Situations: A Keg Goes On]]', 'Step lists for kegs going on.'],
        ['[[offsituations|Situations: A Keg Comes Off]]', 'Step lists for kegs coming off.'],
        ['[[sizes|When a Keg\'s Size Was Wrong]]', 'Ran dry early, or PourMyBev\'s capacity was wrong.'],
    ], T2)]),
])

h2('How the Import Changes Kegs', 'importswap')
blocks([
    ('Introduction', 'Each import compares every line in the PMB backup with the keg on that tap in PMB Inventory Manager.'),
    ('Process', [('table', ['When the Backup Shows', 'The Import'], [
        ['A different beer on the line', 'Closes the old keg and puts on the received keg from the cooler.'],
        ['The same beer, with the level set back up or a new date', 'Decides whether a new keg went on (below), using PMB Inventory Manager\'s own usage.'],
        ['A beer gone from one tap and on another', 'Treats it as a move, if the keg had more than 10% left.'],
        ['No change', 'Keeps counting pours against the keg on tap.'],
    ], T2)]),
    ('New Keg or Correction?', [('bullets', [
        'New date on the line (Configure Valves): a new keg if the level was set to 85% or more and a keg of that beer waits in the cooler or the old keg is at least half used.',
        'Level raised only (Set Keg Levels): a new keg if a keg of that beer waits in the cooler and the old one is at least 70% used.',
        'Either way: a new keg if the old one is at least 90% used. Otherwise it is a level correction.',
    ])]),
    ('Why', 'PourMyBev counts cleaning pours (mostly water) against its level, so staff often set levels back up on a keg that still has beer in it.'),
    ('Which Keg Goes On', 'A cooler keg with the same PLU, then a PLU-pending keg with a matching name, oldest delivery first. With none, a new keg is created at $0 with the note **Auto-created from POS backup**.'),
])

h2('What to Do on the PMB Wall', 'pmbwall')
blocks([
    ('Introduction', 'PourMyBev has two keg functions, on the PMB Wall with an admin card and in the PMB Portal: **Configure Valves** (which beer and keg size is on a line) and **Set Keg Levels** (how full the keg is).'),
    ('Situations', [('table', ['Situation', 'On the PMB Wall'], [
        ['New keg of the same beer', '**Set Keg Levels** to 100%'],
        ['New keg of a different beer', '**Configure Valves** (beer and keg size), then **Set Keg Levels** to 100%'],
        ['Move a keg to another tap', 'Photo of the level first; **Configure Valves** on the new line, **Set Keg Levels** to that %'],
        ['Level or size was wrong', 'Fix it only if you must; a small level change is kept as the same keg'],
    ], T2)]),
    ('Rule', 'Make the PMB Wall change every time a keg goes on. Without it the backup shows no change, and pours keep counting against the old keg.'),
    ('Rule', 'Import at least once between two keg changes on the same tap. A keg that goes on and comes off between two imports is missed.'),
])

h2('Swapping a Keg', 'swap')
blocks([
    ('Introduction', 'Use **Swap** to record the exact time of a keg change (always for a keg pulled early), when the PMB Wall wasn\'t updated, or to update the page before the next import.'),
    ('Button Action', ['Pressing **Swap** on a tap (or **Tap / Swap Keg (1-30)** in the header) displays this window.', ('image', 'swap.png', 2.3)]),
    ('Swapping a Keg', [('steps', [
        ('**PMB Inventory Manager → Live 30-Tap Wall**: click **Swap** on the tap\'s row.', 'The Swap window opens for that tap.'),
        ('**Select Replacement Keg from Cooler**: pick the keg; **Tapped Timestamp**: when it went on.', ''),
        ('**Why is the keg coming off?**: pick the reason (see [[reasons|Why a Keg Came Off]]).', 'A line shows how much the old keg poured of its size.'),
        ('Click **Confirm Keg Swap**.', 'The old keg moves to the Kicked Keg Archive.'),
        ('**PMB Wall → admin card → Set Keg Levels** the same day, if not done.', ''),
    ])]),
    ('Notes', [('bullets', [
        'A Swap and a PMB Wall change within 24 hours count as one keg change. A PMB change more than a day later counts as another new keg.',
        'The tapped time must be later than the outgoing keg\'s tapped time.',
    ])]),
])

h2('Why a Keg Came Off', 'reasons')
blocks([
    ('Introduction', 'Every Swap records why the old keg came off. The reason decides how the beer left in it counts.'),
    ('Reasons', [('table', ['Reason', 'How It Counts'], [
        ['**Empty (normal)**', 'Anything left shows as Unaccounted on Month-End.'],
        ['**Ran dry early – it held less**', 'The keg\'s size becomes what it poured: no waste.'],
        ['**Bad keg – distributor credit expected**', 'Waste in the month it came off; enter the credit when it comes ([[credit|Recording a Distributor Credit]]).'],
        ['**Old / stale – spoiled**', 'Waste in the month it came off, labelled on Month-End. Planning learns from it.'],
        ['**Other**', 'Waste, with your note.'],
    ], T2)]),
    ('Rule', 'Only **Ran dry early** changes a keg\'s size. It warns when more than half the keg is unpoured, and is refused for a keg with a credit, so a bad or stale keg cannot be hidden by mistake.'),
    ('Changing It Later', '**Keg Ledger** → **Edit** on the finished keg → **Came off because**.'),
])

h2('Moving a Keg to Another Tap', 'move')
blocks([
    ('Introduction', 'Moving keeps a keg the same keg: its cost, size and what it has poured go with it. Use it to group like beers together.'),
    ('Button Action', ['Pressing **Move** on a tap displays this window. If the new tap has a keg, choose whether they swap places or it is finished.', ('image', 'move.png', 2.9)]),
    ('Moving a Keg', [('steps', [
        ('**PMB Inventory Manager**: import a fresh PMB backup.', 'Each keg\'s pours up to now are in.'),
        ('**PMB Wall**: photograph the keg\'s level, then move the keg to the new valve.', ''),
        ('**PMB Wall → admin card → Configure Valves** on the new line, then **Set Keg Levels** to the % it had.', ''),
        ('**PMB Wall**: set up the old line right away (another moved keg, a new keg, or clear it).', 'Both lines are right before the next backup.'),
        ('**PMB Inventory Manager**: let the next import find the move, or click **Move** on the keg\'s row now.', 'The tap wall shows **from N** under the tap number.'),
    ])]),
    ('Mistakes', '**Edit** on the moved keg → **Undo last move** puts it back (and any keg it swapped with).'),
])

h2('Situations: A Keg Goes On', 'onsituations')
blocks([
    ('Introduction', 'Find the situation, then follow its steps. Steps marked optional record the exact time; without them the import estimates it from the pours.'),
    ('Same Beer Goes On', [('steps', [
        ('**PMB Wall → admin card → Set Keg Levels**: the line, 100%.', ''),
        ('Optional, same day: **PMB Inventory Manager → Live 30-Tap Wall → Swap**, with the time.', ''),
        ('After the next import: check the tap shows a new Keg ID with its real cost.', 'The keg is gone from the cooler.'),
    ])]),
    ('Different Beer Goes On', [('steps', [
        ('**PMB Wall → admin card → Configure Valves**: the line, the new beer and its keg size.', ''),
        ('**PMB Wall → Set Keg Levels**: the line, 100%.', ''),
        ('Optional, same day: **PMB Inventory Manager → Swap**, with the time.', ''),
        ('After the next import: check the tap shows the new beer with its real cost.', ''),
    ])]),
    ('Brand-New Beer', 'Add it in the PMB Portal first ([[newbeer|Adding a New Beer to PourMyBev]]), then follow **Different Beer Goes On**.'),
    ('Nobody Updated the PMB Wall', 'Signs: % left below zero, or a yield far over 100%. Use **Swap** with the real time, then set the PMB Wall the same day.'),
])

h2('Situations: A Keg Comes Off', 'offsituations')
blocks([
    ('Introduction', 'Kegs that come off before they are empty need the reason recorded, so Month-End counts them right.'),
    ('Bad Keg Pulled Early', [('steps', [
        ('**PMB Wall → Set Keg Levels** for the replacement (Configure Valves first for a different beer).', ''),
        ('**PMB Inventory Manager → Swap**: the replacement, the time, reason **Bad keg**.', 'The bad keg\'s beer shows as waste.'),
        ('When the credit memo arrives: record it ([[credit|Recording a Distributor Credit]]).', ''),
    ])]),
    ('Ran Dry with Beer Still Showing', [('steps', [
        ('**PMB Wall**: put the next keg on as usual.', ''),
        ('**PMB Inventory Manager → Swap**: reason **Ran dry early**.', 'Its size becomes what it poured.'),
    ])]),
    ('Partly Full Keg Kept for Later', [('steps', [
        ('Note the keg\'s **Keg ID** and **Rem (oz)**, then swap the replacement on as usual.', ''),
        ('When it goes back on: **+ Receive Keg Delivery** with Size = ounces left and that share of its cost.', ''),
    ])]),
    ('Wrong Keg Swapped', '**Edit** on the tap → **Undo Tap (back to cooler)**, then **Swap** the right keg.'),
])

h2('When a Keg\'s Size Was Wrong', 'sizes')
blocks([
    ('Introduction', 'PourMyBev\'s capacity for a line is often wrong, so a keg can run dry early or show empty with plenty left. PMB Inventory Manager\'s own size is what counts for stock and Month-End.'),
    ('Button Action', ['Pressing **PMB level** on a tap displays this window.', ('image', 'level.png', 2.9)]),
    ('Setting PourMyBev\'s Capacity', [('steps', [
        ('**PMB Inventory Manager → Live 30-Tap Wall**: click **PMB level** on the tap.', 'The window shows the keg\'s size and the ounces poured.'),
        ('**New capacity**: type the capacity to set.', 'It shows the capacity and % full to enter on the PMB Wall.'),
        ('Tick **Also set this keg\'s size…** if the keg really holds that much, then **Done**.', ''),
        ('**PMB Wall → admin card → Set Keg Levels**: the capacity and % shown.', ''),
    ])]),
    ('Capacity Changed Without the Helper', 'The next import keeps the same keg and shows a blue box on the tap wall: **Apply** gives the keg the new size; **Dismiss** keeps it.'),
    ('Note', 'A keg\'s cost never changes; cost per ounce = cost ÷ size, so a new size changes what each pour cost.'),
])

# ==================================================================================
h1('Correcting Kegs', 'correcting')
blocks([
    ('Introduction', 'Every report is rebuilt from the keg ledger, so correcting a keg corrects every report.'),
    ('Purpose', 'The purpose of this section is to explain how to fix keg details, tie unassigned pours to kegs, and undo mistakes.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[editkeg|Editing a Keg]]', 'The keg editor.'],
        ['[[notreceived|A Keg That Went On Without Being Received]]', 'Kegs the import created.'],
        ['[[credit|Recording a Distributor Credit]]', 'Credits for bad kegs.'],
        ['[[unassigned|Assigning Unassigned Pours]]', 'Creating kegs for pours with none.'],
        ['[[ledger|The Keg Ledger and Edit Log]]', 'The history of every keg and every change.'],
        ['[[undo|Undoing Mistakes]]', 'What to use for each kind of mistake.'],
    ], T2)]),
])

h2('Editing a Keg', 'editkeg')
blocks([
    ('Introduction', 'The keg editor changes any detail of a keg on tap or in history. Sales, yields and the archive recalculate when you save.'),
    ('Button Action', ['Pressing **Edit** on the tap wall, the Keg Ledger or the Kicked Keg Archive displays this window.', ('image', 'kegedit.png', 2.1)]),
    ('Editing a Keg', [('steps', [
        ('**PMB Inventory Manager**: click **Edit** on the keg.', 'The Edit Keg window opens.'),
        ('Change what is wrong: tap, PLU, name, size, cost, dates, notes.', 'Yellow warnings explain any problem.'),
        ('Leave **move the adjoining keg on this tap with it** ticked when changing a time.', 'The keg before or after moves to match.'),
        ('Click **Save Changes**.', 'Every report updates.'),
    ])]),
    ('Other Parts of the Window', [('bullets', [
        '**Credit from the distributor**, **Top up from bottles**, **Is this really a keg from the cooler?**',
        '**Delete Keg**, **Undo Tap (back to cooler)**, **Move to another tap**, **Ran dry early: size = poured**.',
    ])]),
    ('Cooler Kegs', 'Use **Edit / Delete** on the Cooler Inventory tab: **Update Keg** or **Delete / Void Keg**.'),
])

h2('A Keg That Went On Without Being Received', 'notreceived')
blocks([
    ('Introduction', 'When no cooler keg matches, the import still puts a keg on, with PourMyBev\'s size, $0 cost (red on the tap wall) and the note **Auto-created from POS backup**.'),
    ('Entering the Invoice Details', [('steps', [
        ('**PMB Inventory Manager**: click **Edit** on the keg (tap wall, or Keg Ledger once finished).', 'The Edit Keg window opens.'),
        ('Enter **Keg Cost**, **Size**, **Received Date**, **Vendor** and the invoice number in **Notes**.', ''),
        ('Click **Save Changes**.', 'Pours, % left, cost per ounce, yields and Month-End update.'),
    ])]),
    ('If the Keg Was Received', [('steps', [
        ('**Edit** on the auto-created keg → **Is this really a keg from the cooler?**: pick the received keg.', ''),
        ('Click **Use this cooler keg**.', 'Its details are copied over and the duplicate leaves the cooler.'),
    ])]),
    ('Note', 'If the month was already closed, download its Month-End workbook again after the correction.'),
])

h2('Recording a Distributor Credit', 'credit')
blocks([
    ('Introduction', 'Record a credit on the keg; don\'t lower its cost, which would change the earlier months it was on tap.'),
    ('Recording a Credit', [('steps', [
        ('**PMB Inventory Manager → Keg Ledger**: find the keg and click **Edit**.', 'The Edit Keg window opens.'),
        ('**Credit from the distributor**: enter **Credit ($)**, **Credit date** and the memo number.', ''),
        ('Click **Save credit**.', 'The keg shows the credit.'),
        ('**Month-End (EOM)**: pick the month of the credit date.', 'The keg\'s row shows the credit, and the summary shows it under Credits $.'),
    ])]),
    ('Results', [('bullets', [
        'That month\'s book usage and Unaccounted $ are lower by the credit. Earlier months don\'t change.',
        'The Kicked Keg Archive\'s net profit includes the credit.',
    ])]),
    ('Notes', [('bullets', [
        'To remove a credit, set it to 0 and save. A credit can\'t be more than the keg\'s cost.',
        'A credit dated in a later month shows in that month\'s Month-End with only the credit on the row.',
    ])]),
])

h2('Assigning Unassigned Pours', 'unassigned')
blocks([
    ('Introduction', 'The **Unassigned Pours** tab lists runs of pours with no keg: one product on one controller between two dates. They have no cost, so profit is overstated until they are tied to a keg.'),
    ('Unassigned Pours Tab', ('image', 'unassigned.png', 4.8)),
    ('Creating a Keg for a Run', [('steps', [
        ('**PMB Inventory Manager → Unassigned Pours**: click **Create Keg** on a run.', 'The form fills in the product, the first pour as tapped time and the last as kicked time.'),
        ('Pick the **Tap** (the note names the 3 taps that controller feeds).', ''),
        ('Enter the real **Size (oz)** and **Keg Cost ($)**, or pick **Use a keg from the cooler**.', ''),
        ('For a run that was several kegs, tick **split it automatically**.', 'A new keg starts each time the pours add up to the size.'),
        ('Click **Add Keg**.', 'The run disappears; its pours now carry cost.'),
    ])]),
    ('Note', 'To enter a keg that is not shown as a run, use **+ Add Historical Keg** on the Keg Ledger tab.'),
])

h2('The Keg Ledger and Edit Log', 'ledger')
blocks([
    ('Introduction', 'The **Keg Ledger** tab lists every keg that has been on a tap, newest first. The **Edit Log** tab lists every change.'),
    ('Keg Ledger', ('image', 'ledger.png', 4.6)),
    ('Ledger Columns', [('table', ['Column', 'Description'], [
        ['Keg, Tap, PLU, Beverage', 'The keg and where it was (a moved keg shows its path, for example 4→10).'],
        ['Size, Keg Cost, Cost/oz', 'As received.'],
        ['Tapped At, Kicked At', 'When it went on and came off (ON TAP while it is on).'],
        ['Pours, Poured oz, Yield, Revenue', 'What it poured and earned; yield = poured ÷ size.'],
    ], T2)]),
    ('Using the Ledger', 'Filter by tap or search by name, brewery or vendor; click **Edit** to correct a keg; **+ Add Historical Keg** adds a keg the import missed.'),
    ('Edit Log', 'Every correction, import swap, credit and purge, with the values before and after. Use it to see what to put back after a mistake.'),
])

h2('Undoing Mistakes', 'undo')
blocks([
    ('Introduction', 'Most mistakes have a direct fix in PMB Inventory Manager. The Edit Log shows the values before each change.'),
    ('Fixes', [('table', ['Mistake', 'Fix'], [
        ['Wrong details on a cooler keg', 'Cooler Inventory → **Edit / Delete** → **Update Keg**'],
        ['Wrong details on a tapped or finished keg', '**Edit** → change → **Save Changes**'],
        ['Swapped the wrong keg', '**Edit** the new keg → **Undo Tap (back to cooler)**'],
        ['Moved a keg by mistake', '**Edit** → **Undo last move**'],
        ['A keg that should not exist', '**Edit** → **Delete Keg** (its pours become unassigned)'],
        ['Purged too much', 'An earlier data start date and a re-import, or restore the before-purge copy'],
        ['Anything else', 'Restore a database copy ([[backup|Backing Up and Restoring]])'],
    ], T2)]),
    ('Rules That Protect the Data', [('bullets', [
        'One tap never has two kegs at once, and kegs on a tap never overlap in time.',
        'A kicked time must be after its tapped time.',
        'A failed check cancels the whole change; nothing is half-saved.',
    ])]),
])

# ==================================================================================
h1('Reports', 'reports')
blocks([
    ('Introduction', 'Besides the tap wall and Month-End, PMB Inventory Manager has several reports, each on its own tab, and exports them all as CSV files.'),
    ('Purpose', 'The purpose of this section is to introduce the report tabs and downloads.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[cooler|Cooler Inventory]]', 'Kegs and bottles waiting to go on.'],
        ['[[daily|Daily Sales Summary]]', 'Sales per day, tap and keg.'],
        ['[[archive|Kicked Keg Archive]]', 'How each finished keg did.'],
        ['[[cards|Cards by Day]]', 'Comps and cleaning by card.'],
        ['[[pricing|The Pricing Planner]]', 'Trying prices and happy hours in Excel.'],
        ['[[export|Exporting Reports]]', 'Every report as CSV files.'],
    ], T2)]),
])

h2('Cooler Inventory', 'cooler')
blocks([
    ('Introduction', 'The **Cooler Inventory** tab lists received kegs not yet on a tap, and the bottles on hand.'),
    ('Cooler Inventory Tab', ('image', 'cooler.png', 4.8)),
    ('Kegs', [('table', ['Part', 'Description'], [
        ['PLU', 'PourMyBev\'s number, **pending** if blank, or a red **?** if PourMyBev doesn\'t have that PLU.'],
        ['Size, Keg Cost, Cost/oz, Received Date', 'As received.'],
        ['**Edit / Delete**', 'Correct the keg (**Update Keg**) or remove it (**Delete / Void Keg**).'],
    ], T2)]),
    ('Bottles on Hand', [('table', ['Part', 'Description'], [
        ['Lot, Product, Bottle, Left / received', 'Each delivery of bottles and how many are left.'],
        ['$/bottle, Value left', 'Its cost and the value still in stock.'],
        ['**Fill keg**, **Edit**', '[[fill|Filling a Keg from Bottles]]; correct the lot or record a recount.'],
    ], T2)]),
])

h2('Daily Sales Summary', 'daily')
blocks([
    ('Introduction', 'The **Daily Sales Summary** tab lists sales per day, tap and keg, newest first (the latest 500 rows; the CSV export has more).'),
    ('Daily Sales Summary Tab', ('image', 'daily.png', 4.8)),
    ('Columns', [('table', ['Column', 'Description'], [
        ['Date, Tap, Keg, Beverage', 'One row per keg per day. A swap day has two rows for the tap.'],
        ['Pours, Ounces', 'Everything poured from the keg that day.'],
        ['Sales, COGS, Profit', 'Money charged; paid ounces × cost per ounce; the difference.'],
        ['Comps, Cleaning', 'Staff pours and (if counted) cleaning, at cost.'],
        ['Happy hour sales', 'Paid pours during a PourMyBev happy-hour event.'],
    ], T2)]),
    ('Note', 'Pours of a product not on the wall and not in any keg show as **Off-wall**, with no tap.'),
])

h2('Kicked Keg Archive', 'archive')
blocks([
    ('Introduction', 'The **Kicked Keg Archive** tab shows how each finished keg did. It is rebuilt from the ledger after every change.'),
    ('Kicked Keg Archive Tab', ('image', 'archive.png', 4.8)),
    ('Columns', [('table', ['Column', 'Description'], [
        ['Tapped, Kicked, Days', 'When the keg was on tap, and for how long.'],
        ['Size, Poured', 'Its size and the ounces poured from it.'],
        ['Yield %', 'Poured ÷ size. Red under 70% or over 115%: check the size and times.'],
        ['Velocity', 'Ounces per day on tap.'],
        ['Keg Cost, Revenue, Net Profit', 'Revenue minus the full keg cost, plus any credit.'],
    ], T2)]),
    ('Note', 'A yield far over 100% usually means a keg change was missed; under 100% is beer that left without a pour (Unaccounted).'),
])

h2('Cards by Day', 'cards')
blocks([
    ('Introduction', 'The **Cards by Day** tab shows, for each day, every named PourMyBev card (staff and cleaning cards) on its own line, and all customer cards on one line.'),
    ('Cards by Day Tab', ('image', 'cards.png', 4.4)),
    ('Showing a Date Range', [('steps', [
        ('**PMB Inventory Manager → Cards by Day**: set **From** and **To**.', 'It opens on the last 7 days of data.'),
        ('Click **Show**.', 'Totals per card come first, then each day.'),
        ('Optional: click **CSV**.', 'Both tables download.'),
    ])]),
    ('Columns', 'Pours, ounces, dollars charged, and the beer cost (each pour at its keg\'s cost per ounce).'),
    ('Notes', [('bullets', [
        'Card names come from the PMB backup and are refreshed on every import.',
        'A deleted staff card shows as **Unnamed card …1234** (the last four digits).',
    ])]),
])

h2('The Pricing Planner', 'pricing')
blocks([
    ('Introduction', 'The **Pricing planner** button on the tap wall downloads an Excel workbook built from your data, to try prices and a happy hour before changing them in the PMB Portal.'),
    ('Sheets', [('table', ['Sheet', 'What It Is For'], [
        ['Settings', 'The assumptions, in yellow: how strongly sales react to price (elasticity), share of lost ounces that move to other taps, happy-hour terms.'],
        ['Price Planner', 'One row per tap: type a new price and see ounces per week, sales, profit, pour cost, days a keg lasts, and a suggested price.'],
        ['Price Curve', 'Profit from 30% below to 30% above today\'s price, for one beer.'],
        ['Happy Hour', 'Weekly profit with and without a discount, and the extra visitors needed to break even.'],
        ['Evidence', 'What your own data shows about past price changes and discount days.'],
    ], T2)]),
    ('How It Predicts', 'Weekly ounces come from sales since the current price began (at most 180 days). At a new price: ounces × (new price ÷ old price) ^ elasticity.'),
    ('Guideline', 'The elasticity is an assumption until tested. Change a few prices, keep them 3–4 weeks, compare their velocity, and enter what you saw.'),
])

h2('Exporting Reports', 'export')
blocks([
    ('Introduction', 'Every report can be saved as CSV files in a folder on the computer that runs PMB Inventory Manager.'),
    ('Button Action', ['Pressing **Browse & Export CSVs** displays this window.', ('image', 'export.png', 3.3)]),
    ('Exporting', [('steps', [
        ('**PMB Inventory Manager → header**: click **Browse & Export CSVs**.', 'The export window opens.'),
        ('Browse to a folder, or type a name and click **+ Create Folder**.', ''),
        ('Click **Export CSVs to This Folder**.', 'Nine CSV files are written.'),
    ])]),
    ('Files', 'Keg_Runout_Forecast, Live_Tap_Velocity_Profit, Active_Keg_Inventory, Historical_Keg_Ledger, Keg_Archive_Performance, Daily_Tap_Sales_Summary, Monthly_EOM_Rollup, Unassigned_Pours, Keg_Edit_Log.'),
    ('Google Sheet (Optional)', 'With the gspread package and a Google service-account key (service_account.json), the same tables are also pushed to a Google Sheet named **Tap & PLU Transaction Tracker**.'),
])

# ==================================================================================
h1('The Month-End Report', 'eom')
blocks([
    ('Introduction', 'The **Month-End (EOM)** tab values every keg at the start and end of the month, adds what was received and sold, and totals by category (see the Month-End screen).'),
    ('Purpose', 'The purpose of this section is to explain how to produce and read the Month-End report.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[eomproduce|Producing the Month-End Report]]', 'The steps on the 1st of the month.'],
        ['[[eomincomplete|When the Month Is Incomplete]]', 'The box that appears before a download.'],
        ['[[eomcols|Keg Columns]]', 'What each keg column means.'],
        ['[[eomsummary|The Summary]]', 'Book usage, COGS, Unaccounted and pour cost.'],
    ], T2)]),
])
screen_page('The Month-End (EOM) Report', 'eom.png', 'eomshot')

h2('Producing the Month-End Report', 'eomproduce')
blocks([
    ('Introduction', 'Close the month on the morning of the 1st, after the nightly import has picked up the last day.'),
    ('Producing the Report', [('steps', [
        ('**PMB Inventory Manager → header**: check the **Latest Keg / Sales Data** badge shows the month\'s last day (or the 1st).', 'If not, import the newest PMB backup first.'),
        ('Click the **Month-End (EOM)** tab.', 'It opens on last month; pick another from **Month** if needed.'),
        ('Read the yellow warnings and fix them with the **Edit** buttons, or on the Unassigned Pours tab.', 'The report refreshes after each save.'),
        ('Check the five totals at the top.', ''),
        ('Click **Excel workbook** (or **CSV**).', 'EOM_Mon_YYYY.xlsx downloads.'),
    ])]),
    ('Notes', [('bullets', [
        'A month counts as complete once any pour from after it is imported.',
        'PMB Inventory Manager does not lock a closed month. If you correct a past keg, download the workbook again.',
        'Without the page: **python3 beer_manager.py --eom 2026-11 --out EOM_Nov_2026**.',
    ])]),
])

h2('When the Month Is Incomplete', 'eomincomplete')
blocks([
    ('Introduction', 'If the imported data ends before the month ended, or the month is still running, the download asks first.'),
    ('Button Action', ['Pressing **Excel workbook** or **CSV** for an incomplete month displays this window.', ('image', 'eomdl.png', 3.3)]),
    ('Choices', [('table', ['Button', 'What It Does'], [
        ['**Cancel**', 'Nothing is downloaded.'],
        ['**Import data now**', 'Shows the backup list, **Choose backup file (.zip)…** and **Choose backup folder…**. After the import the file downloads by itself if the month is now complete.'],
        ['**Export anyway**', 'The file downloads with a red banner: **INCOMPLETE MONTH – NOT FINAL** or **MONTH NOT OVER YET – PARTIAL FIGURES**.'],
    ], T2)]),
    ('Note', 'If the month is still incomplete after an import, the box opens again showing how far the data now runs, so a wrong backup is caught before anything downloads.'),
])

h2('Keg Columns', 'eomcols')
blocks([
    ('Introduction', 'Each keg on tap, in the cooler or finished during the month has a row.'),
    ('Columns', [('table', ['Column', 'Meaning'], [
        ['Line', 'Tap number; a spare keg shows as Cooler.'],
        ['Keg cost, Oz, Cost/oz', 'Keg cost, keg size, cost ÷ size.'],
        ['BOM oz, BOM $', 'Stock on the 1st at 00:00: full size in the cooler, size minus poured on tap.'],
        ['Sold oz, Sold $ (COGS)', 'Paid ounces poured this month, and their cost.'],
        ['Comps, Cleaning', 'Staff pours and (if counted) cleaning, in ounces and at cost.'],
        ['EOM oz, EOM $', 'Stock at the end of the last day; 0 for a finished keg.'],
        ['Sales $, Markup', 'Actual sales this month; retail price per oz ÷ cost per oz.'],
        ['Purchases $, Credits $', 'Keg cost if received this month; a distributor credit dated this month.'],
        ['Unaccounted oz, $', 'For a keg finished this month: size minus everything poured from it.'],
    ], T2)]),
    ('Bottles', 'Bottles in stock appear as their own lines. Pouring bottles into a keg is a transfer, not a purchase: the two lines cancel out within a category.'),
])

h2('The Summary', 'eomsummary')
blocks([
    ('Introduction', 'Below the totals is one row per category and a total, like a hand-kept EOM sheet but with the full picture.'),
    ('Figures', [('table', ['Figure', 'Calculation'], [
        ['Book usage', 'BOM value + purchases − credits − EOM value'],
        ['COGS', 'Paid ounces × cost per oz'],
        ['Unaccounted', 'Book usage − COGS − comps − cleaning waste'],
        ['Pour cost %', 'COGS ÷ sales'],
        ['Actual pour cost %', 'Book usage ÷ sales'],
    ], T2)]),
    ('Principle', 'This month\'s EOM is next month\'s BOM exactly, so months chain together with no re-entry.'),
    ('Reading It Well', [('bullets', [
        'A large Unaccounted amount on one keg usually means a wrong keg size or kicked time: edit the keg and refresh.',
        'A small one on a keg that ran dry is normal loss: note it on the keg.',
        'Clear unassigned pours before closing, or profit is overstated.',
        'A physical count (typed into the workbook) catches meter drift.',
    ])]),
])

# ==================================================================================
h1('Planning', 'planning')
blocks([
    ('Introduction', 'The **Planning** tab works out which beers sell best each season and what to buy for the next three seasons, and writes its findings out in plain sentences.'),
    ('Purpose', 'The purpose of this section is to explain the Planning tab and the details it depends on.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[planparts|Parts of the Planning Tab]]', 'The summary boxes, season plans and downloads.'],
        ['[[styles|Styles, Seasonals and Freshness]]', 'Grouping beers and setting how long each stays fresh.'],
        ['[[forecast|How the Forecast Works]]', 'Where the expected ounces and keg sizes come from.'],
    ], T2)]),
])
screen_page('The Planning Tab', 'planning.png', 'planshot')

h2('Parts of the Planning Tab', 'planparts')
blocks([
    ('Introduction', 'The tab opens with four boxes of findings, then the plans and lists behind them.'),
    ('Boxes', [('table', ['Box', 'Description'], [
        ['What the data says overall', 'Busiest and quietest season, best month, trend against last year, style mix, how long a top seller\'s keg lasts.'],
        ['Top picks per season', 'For each of the next three seasons, the ten beers expected to sell most, with ounces per week and keg size.'],
        ['Worth knowing for profit', 'Best and thinnest margins, beers with no keg cost, seasonal beers held back, past favorites.'],
        ['How much to trust it', 'Months of history, gaps, and beers that sold much faster at first than later.'],
    ], T2)]),
    ('Other Parts', [('table', ['Part', 'Description'], [
        ['Season plans', 'Every beer with ounces per week, keg size, weeks per keg, kegs to buy, margin and expected profit.'],
        ['Missing information', 'Beers with no style or ABV in PourMyBev, or no keg cost, and where to fix each.'],
        ['**Excel workbook**', 'The same as a workbook, to take to the distributor.'],
        ['**Rebuild history…**', 'Reloads the sales history from the newest PMB backup.'],
    ], T2)]),
    ('Note', 'The sales history is kept even after a purge: each import refreshes it from the whole PMB backup.'),
])

h2('Styles, Seasonals and Freshness', 'styles')
blocks([
    ('Introduction', 'Planning groups beers by style, plans seasonal beers only in their season, and sizes kegs so they empty while fresh.'),
    ('Styles', 'Each beer\'s group (Light lager, IPA, Wheat / fruit, Dark / malty, Cider / seltzer, Margaritas, Wine, Non-alcoholic) comes from its style in PourMyBev, or its name. Pick another group in **Beer styles and seasonals** to override it.'),
    ('Seasonals', 'Set a seasonal beer to its season (for example an Oktoberfest to Fall). It is then planned only in that season.'),
    ('Setting Freshness', [('steps', [
        ('**PMB Inventory Manager → Planning → Freshness**: change the days for a group.', ''),
        ('Click **Save freshness**.', 'The tap-wall warnings and keg sizes use the new days.'),
        ('For one beer: **Beer styles and seasonals** → **Fresh for (days)**.', 'Blank uses its group\'s days.'),
    ])]),
    ('Learning Your Numbers', 'Each keg swapped as **Old / stale** is remembered with its days on tap, and Planning suggests a shorter life when a beer keeps going stale early.'),
])

h2('How the Forecast Works', 'forecast')
blocks([
    ('Introduction', 'The plans come from the sales history: daily totals per product from every pour in the PMB backups.'),
    ('Process', [('numbered', [
        'Expected ounces per week = the average of the beer\'s rate in the same season last year and its rate over the last 13 weeks, scaled to the season.',
        'Rates count only weeks the beer was actually poured.',
        'Keg size = the largest keg the beer empties while still fresh (weeks per keg = size ÷ ounces per week).',
        'Beers not poured in the last 150 days are listed as past favorites instead of being planned.',
    ])]),
    ('Example', 'A beer expected to pour 100 oz a week with a 45-day life gets a 1/6 bbl (660 oz, about 6.6 weeks).'),
    ('Note', 'The plans are only as good as the product details: fill in styles and ABV in the PMB Portal, and keg costs in PMB Inventory Manager.'),
])

# ==================================================================================
h1('Settings and Maintenance', 'maint')
blocks([
    ('Introduction', 'This section covers the settings that change how pours count, and looking after the program and its data.'),
    ('Purpose', 'The purpose of this section is to explain the Settings window, backups, purging, restarting and updates.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[settings|The Settings Window]]', 'Updates, line cleaning, card types and happy hours.'],
        ['[[pourkinds|Paid, Comp and Cleaning Pours]]', 'How each kind of pour counts.'],
        ['[[backup|Backing Up and Restoring]]', 'Copies of the database.'],
        ['[[purge|Purging Older Data]]', 'Starting the history at a date.'],
        ['[[power|Stopping and Restarting]]', 'The Stop / Restart window.'],
        ['[[updates|Updates]]', 'Installing new versions.'],
    ], T2)]),
])

h2('The Settings Window', 'settings')
blocks([
    ('Introduction', 'The **Settings** window controls how $0 pours count and shows the update status. Saving recalculates every report.'),
    ('Button Action', ['Pressing **Settings** in the header displays this window.', ('image', 'settings.png', 2.8)]),
    ('Parts', [('table', ['Part', 'Description'], [
        ['Updates', 'The version, the last check, **Check for a new version**, **Install now**, and overnight updates on or off ([[updates|Updates]]).'],
        ['Line cleaning', 'Whether cleaning pours count as beer taken from the keg, and the beer lost per line at each cleaning.'],
        ['Card types', 'Whether a $0 pour on each card type is a comp or cleaning.'],
        ['Happy hours', 'PourMyBev\'s happy-hour events, reported as happy-hour sales.'],
    ], T2)]),
    ('Note', 'Opening hours and alert levels are stored settings too; they are used by the trends and waste-watch requests (docs/API.md).'),
])

h2('Paid, Comp and Cleaning Pours', 'pourkinds')
blocks([
    ('Introduction', 'Every pour is one of three kinds, and each has its own cost line, so giveaways don\'t look like over-pouring.'),
    ('Kinds', [('table', ['Kind', 'How It Is Recognised', 'Counts'], [
        ['Paid', 'Charged more than $0', 'Sales and COGS'],
        ['Comp', '$0 on a staff or admin card', 'Against the keg, as Comps $'],
        ['Cleaning', '$0 on a cleaning card', 'Against the keg only if Settings says so, as Cleaning waste $'],
    ], T3)]),
    ('Why Cleaning Is Off by Default', 'Cleaning pours are mostly water and cleaner. Counting them as beer drives keg levels below zero.'),
    ('Beer Lost per Cleaning', 'Set **Beer lost per line each time it\'s cleaned (oz)** in Settings. Each day a cleaning card pours on a line, that many ounces come off the keg there, as cleaning waste.'),
    ('Discounts', 'PourMyBev records the amount actually charged, so happy-hour and discounted pours are already counted at their real price.'),
])

h2('Backing Up and Restoring', 'backup')
blocks([
    ('Introduction', 'Your own entries (deliveries, costs, corrections) cannot be rebuilt from a PMB backup, so keep copies of the database. On the live system a checked copy is saved every night.'),
    ('Button Action', ['Pressing **Backup / Offline Copy** displays this window.', ('image', 'backup.png', 2.9)]),
    ('Downloading a Copy', [('steps', [
        ('**PMB Inventory Manager → header**: click **Backup / Offline Copy**.', 'The Backup window opens.'),
        ('Click **Download database copy**.', 'A consistent copy downloads; no need to stop anything.'),
    ])]),
    ('Restoring a Copy', [('steps', [
        ('**Backup window → Restore a copy onto this machine**: choose the file.', ''),
        ('Click **Restore** and confirm.', 'The current database is saved first, then replaced.'),
    ])]),
    ('Note', 'Keep the PMB backups too: pours can always be re-imported from them.'),
])

h2('Purging Older Data', 'purge')
blocks([
    ('Introduction', 'PourMyBev keeps every pour since it was installed, but no record of which keg was on which tap. Pours from kegs finished before your first import arrive with no keg. Purging sets a data start date so you only fix the history you need.'),
    ('Purging', [('steps', [
        ('**PMB Inventory Manager → import bar → Data starts on**: the first day to keep.', ''),
        ('Click **Purge Older Data** and confirm.', 'A copy of the database is saved first (master_beer.before-purge-….sqlite3).'),
    ])]),
    ('Results', [('bullets', [
        'Kegs finished on or before the date are deleted, with their pours.',
        'Pours of kegs still on tap on that date are kept, so their totals stay right.',
        'Future imports skip older pours. Planning\'s sales history is kept.',
    ])]),
    ('Undoing a Purge', 'Set an earlier date and re-import a PMB backup (deleted kegs must be re-entered), or restore the before-purge copy.'),
])

h2('Stopping and Restarting', 'power')
blocks([
    ('Introduction', 'PMB Inventory Manager can be restarted from any browser, and stopped from the computer it runs on.'),
    ('Button Action', ['Pressing **Stop / Restart** displays this window.', ('image', 'power.png', 2.9)]),
    ('Buttons', [('table', ['Button', 'What It Does'], [
        ['**Restart PMB Inventory Manager**', 'Closes it cleanly and starts a fresh copy a few seconds later; every open page reconnects. Anyone can use it.'],
        ['**Stop PMB Inventory Manager**', 'Shuts it down. Only a browser on the computer running it can, because only that computer can start it again.'],
    ], T2)]),
    ('Note', 'An import or save in progress finishes first. In a terminal, Ctrl+C does the same.'),
])

h2('Updates', 'updates')
blocks([
    ('Introduction', 'PMB Inventory Manager can install new versions by itself from an **update channel**: a web folder holding latest.json and the program. With no channel set, updates are off.'),
    ('How It Works', [('table', ['Computer', 'When It Updates'], [
        ['Live system', 'Every night at 3:30 am, while nothing is being saved.'],
        ['Laptops', 'Each time the laptop launcher starts it.'],
        ['Any browser', '**Settings → Updates → Check for a new version**, then **Install now**.'],
    ], T2)]),
    ('Safety', [('bullets', [
        'The download is checked (fingerprint, and a trial start) before anything is replaced.',
        'A database copy is saved first, and the old program is kept as beer_manager.prev.py.',
        'If the new version doesn\'t start, the old one is put back and update_failed.txt says why.',
    ])]),
    ('Setting a Channel', 'Start the program with **--update-channel** and the channel\'s address (README.md explains publishing one).'),
    ('Note', 'An update replaces only the program, its changelog and this guide. Database changes are made by the new version on its first start.'),
])

# ==================================================================================
h1('Running the Live System', 'live')
blocks([
    ('Introduction', 'The live system usually runs on the PMB computer, where the PMB backups are. Everyone else opens it in a browser, or opens a copy on a laptop.'),
    ('Purpose', 'The purpose of this section is to explain how the live system runs and how to use the data away from the venue.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[pmbsetup|The PMB Computer Setup]]', 'Folders, the start script and the tasks.'],
        ['[[schedule|What Runs When]]', 'The nightly timetable.'],
        ['[[away|Working Away from the Venue]]', 'Daily copies in a cloud-synced folder, opened on a laptop.'],
        ['[[options|Command-Line Options]]', 'Every start-up option.'],
    ], T2)]),
])

h2('The PMB Computer Setup', 'pmbsetup')
blocks([
    ('Introduction', 'The PMB-Server installer sets up the folders, the start script and two Task Scheduler tasks. These are its defaults.'),
    ('Folders', [('table', ['Folder', 'Holds'], [
        ['C:\\pmb_inventory_manager', 'The program and scripts, and site_settings.cmd (this computer\'s settings).'],
        ['C:\\PMB Reports', 'The database, keg_password.txt, the logs and exports. Never replaced by an update.'],
        ['C:\\PMB Backups', 'Daily database copies and zipped PMB backups; sync it to a cloud service.'],
        ['PourMyBev\'s backup folder', 'PourMyBev\'s own nightly backups (read only).'],
    ], T2)]),
    ('Tasks', [('table', ['Task', 'What It Does'], [
        ['**PMB Inventory Manager Service**', 'Starts PMB Inventory Manager when the computer starts, even with nobody logged in.'],
        ['**PMB Backup to Google Drive**', 'At 2:00 am, zips PourMyBev\'s newest backup into C:\\PMB Backups (any cloud service can sync it).'],
    ], T2)]),
    ('Self-Repair', 'PMB Inventory Manager is not a Windows service. A minute after starting, and daily, it checks the start-up task and re-creates it if missing; **Settings → Updates** shows the result.'),
    ('Changing a Setting', 'Run the installer again, or edit site_settings.cmd and use **Stop / Restart → Restart**.'),
])

h2('What Runs When', 'schedule')
blocks([
    ('Introduction', 'On the live system everything runs by itself overnight. The times below are the installer\'s defaults.'),
    ('Process', [('table', ['Time', 'What Happens'], [
        ['At startup', 'PMB Inventory Manager Service starts PMB Inventory Manager.'],
        ['Just after midnight', 'PourMyBev writes its nightly backup.'],
        ['1:30 am', 'PMB Inventory Manager imports it and saves master_beer-backup-YYYY-MM-DD.sqlite3 to C:\\PMB Backups (newest 30 kept).'],
        ['2:00 am', 'The backup task zips PourMyBev\'s backup into C:\\PMB Backups (newest 45 kept).'],
        ['3:30 am', 'If an update channel is set, a newer version is installed.'],
        ['Every 2 minutes', 'Delivery CSVs in the Keg Deliveries folder are imported.'],
        ['All the time', 'A cloud sync program uploads C:\\PMB Backups.'],
    ], T2)]),
    ('Each Morning', 'The **Latest Keg / Sales Data** badge should show yesterday. If not, the import didn\'t run: import by hand and read the import bar\'s message.'),
])

h2('Working Away from the Venue', 'away')
blocks([
    ('Introduction', 'The nightly database copy can be synced to a cloud storage service, so a laptop anywhere can open last night\'s data for daily reports, Month-End, Planning and exports.'),
    ('How It Works', [('numbered', [
        'The live system saves a checked copy of the database to C:\\PMB Backups every night.',
        'A cloud sync program on the PMB computer uploads that folder.',
        'The same service on the laptop downloads it.',
        'The laptop launcher copies the newest daily copy and opens it in PMB Inventory Manager.',
    ])]),
    ('Cloud Services', [('table', ['Service', 'On the PMB Computer and Laptop'], [
        ['Google Drive (example)', 'Google Drive for desktop: add C:\\PMB Backups under **My Computer**; on the laptop it appears under **Other computers**.'],
        ['Others', 'OneDrive, Dropbox, iCloud Drive, Nextcloud, or Linux tools such as rclone: any service that keeps a folder in step on both computers.'],
    ], T2)]),
    ('Setting Up a Laptop', [('steps', [
        ('**PMB computer → sync program**: sync C:\\PMB Backups (share it with the laptop\'s account if different).', 'Daily copies appear in the cloud.'),
        ('**Laptop**: install the same sync program and check the folder appears.', ''),
        ('**Laptop**: run the Laptop installer and point it at that folder.', 'A Desktop icon opens the newest copy.'),
    ])]),
    ('Principle', 'A laptop copy is for reading and downloads: changes made there stay on that laptop and are replaced at its next start. Make real changes on the live system.'),
])

h2('Command-Line Options', 'options')
blocks([
    ('Introduction', 'PMB Inventory Manager is started with **python3 beer_manager.py [options]**; **--help** lists them. With none, it uses master_beer.sqlite3 in the current folder on port 8586.'),
    ('Database and Page', [('table', ['Option', 'What It Does'], [
        ['--db PATH, --port N', 'The database file; the page\'s port (8586).'],
        ['--password WORD', 'The page asks for this password.'],
        ['--tz ZONE', 'The venue\'s time zone (America/New_York by default).'],
    ], T2)]),
    ('Importing', [('table', ['Option', 'What It Does'], [
        ['--backup-dir FOLDER', 'PourMyBev\'s backup folder (the import bar\'s list).'],
        ['--sync FILE | latest, --import-only', 'Import a backup before starting; import and exit.'],
        ['--auto-import HH:MM', 'Import the newest backup every day at that time.'],
        ['--purge-before DATE', 'Set the data start date.'],
    ], T2)]),
    ('Copies, Reports and Updates', [('table', ['Option', 'What It Does'], [
        ['--backup-to FOLDER, --keep-backups N', 'Save a daily checked copy there; how many to keep (30).'],
        ['--eom YYYY-MM, --out FOLDER', 'Write that month\'s report and exit.'],
        ['--update-channel URL, --no-auto-update', 'Where updates come from; no overnight updates.'],
        ['--allow-remote-stop, --no-supervisor', 'Stop from any computer; run without the restart helper.'],
    ], T2)]),
])

# ==================================================================================
h1('How the Numbers Are Calculated', 'calc')
blocks([
    ('Introduction', 'Every figure is recalculated from the stored pours and the keg ledger. This section explains where the pours come from and how each figure is worked out.'),
    ('Purpose', 'The purpose of this section is to make the reports checkable.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[readbackup|Reading the PMB Backup]]', 'What is read from PourMyBev.'],
        ['[[matching|Matching Pours to Kegs]]', 'How each pour finds its keg.'],
        ['[[formulas|Formulas]]', 'Every calculated figure.'],
    ], T2)]),
])

h2('Reading the PMB Backup', 'readbackup')
blocks([
    ('Introduction', 'A PMB backup is a folder (sometimes zipped) of SQLite files. Two of them are read.'),
    ('Files', [('table', ['File', 'What Is Read'], [
        ['data_raw.sqlite3', 'Every pour (taptransactions): card, time, PLU, controller, ounces, money charged.'],
        ['config.sqlite3', 'Products (PLU, name, brewery, type, price per oz, style, ABV), the lines on each controller, the current keg on each line, staff cards and happy hours.'],
    ], T2)]),
    ('Facts', [('bullets', [
        'Times are stored in UTC and converted to the venue\'s time zone; days are calendar days there.',
        'Volume is stored in thousandths of an ounce, money in cents.',
        'Product type sets the category: 1 Beer, 2 Wine, 3 Liquor, 4 Non-Alcoholic.',
        'A pour is identified by card, start time and PLU, so it is never stored twice.',
    ])]),
    ('Note', 'PourMyBev keeps no history of past line assignments, which is why older pours start out unassigned.'),
])

h2('Matching Pours to Kegs', 'matching')
blocks([
    ('Introduction', 'Each pour is tied to the keg that was on its tap when it was poured, so it carries that keg\'s cost per ounce.'),
    ('Rule', [('numbered', [
        'The keg\'s tap is fed by the controller that recorded the pour.',
        'The keg\'s PLU equals the pour\'s PLU.',
        'The pour time is at or after the keg\'s tapped time and before its kicked time.',
    ])]),
    ('Result', 'A pour that matches no keg is unassigned: it counts in sales but has no cost.'),
    ('Same Beer, New Price', 'Each keg keeps its own cost per ounce. A new keg of the same beer at a new price is costed at its own price from the moment it goes on; a swap day has two rows for the tap.'),
    ('Moved Kegs', 'A moved keg collects pours on both taps, each counted on the tap it was poured from.'),
])

h2('Formulas', 'formulas')
blocks([
    ('Introduction', 'These are the calculations behind every report.'),
    ('Per Keg', [('table', ['Figure', 'Calculation'], [
        ['Cost per oz', 'Keg cost ÷ keg size (oz)'],
        ['Remaining oz, % left', 'Size − ounces poured; remaining ÷ size × 100'],
        ['Velocity', 'Ounces poured ÷ days on tap'],
        ['Yield %', 'Ounces poured ÷ size × 100'],
        ['Net profit (archive)', 'Sales − full keg cost (+ credit)'],
    ], T2)]),
    ('Per Day and Month', [('table', ['Figure', 'Calculation'], [
        ['COGS', 'Paid ounces × cost per oz'],
        ['Gross profit, margin %', 'Sales − COGS; profit ÷ sales × 100'],
        ['Pour cost %', 'COGS ÷ sales'],
    ], T2)]),
    ('Run-Out Forecast', [('bullets', [
        'Pour rate = ounces poured in the last 14 days of data ÷ days on tap in that period (since tapping for kegs under 3 days).',
        'Days left = remaining oz ÷ pour rate, counted from the end of the latest imported day.',
    ])]),
])

# ==================================================================================
h1('Troubleshooting', 'trouble')
blocks([
    ('Introduction', 'Most problems trace back to a wrong PLU, a $0 cost, or a keg missing from the ledger.'),
    ('Sections', [('table', ['Section Title', 'Description'], [
        ['[[troubleimport|Page and Import Problems]]', 'The page, imports and the live system.'],
        ['[[troublenumbers|Keg and Number Problems]]', 'Figures that look wrong.'],
        ['[[faq|Questions]]', 'Common questions.'],
    ], T2)]),
])

h2('Page and Import Problems', 'troubleimport')
blocks([
    ('Introduction', 'Find the symptom, then do what the table says.'),
    ('The Page', [('table', ['Symptom', 'What to Do'], [
        ['The page will not load', 'Start PMB Inventory Manager again; if port 8586 is taken, use --port with another number.'],
        ['Other computers can\'t reach the page', 'Allow Python through the computer\'s firewall on the port.'],
        ['The browser keeps asking for a password', 'Type the page password (keg_password.txt); any user name.'],
        ['Times are off by several hours', 'Start with --tz set to the venue\'s zone; on Windows install tzdata.'],
    ], T2)]),
    ('Imports', [('table', ['Symptom', 'What to Do'], [
        ['The badge date didn\'t move overnight', 'Import by hand; check the automatic import time is after PourMyBev\'s backup.'],
        ['"No data_raw.sqlite3 found"', 'Pick the PMB backup zip or backup folder itself.'],
        ['The Import from POS folder list is empty', 'Check the --backup-dir folder.'],
        ['"Another import is already running"', 'Wait a few seconds and try again.'],
    ], T2)]),
    ('Updates', [('table', ['Symptom', 'What to Do'], [
        ['"update check failed"', 'No internet, or no update channel set; it tries again the next night.'],
        ['update_failed.txt next to the program', 'A new version wouldn\'t start; the old one was put back. Send its lines to whoever maintains the program.'],
    ], T2)]),
])

h2('Keg and Number Problems', 'troublenumbers')
blocks([
    ('Introduction', 'Find the symptom, then do what the table says.'),
    ('Kegs', [('table', ['Symptom', 'Likely Cause and Fix'], [
        ['A tapped keg shows 0 poured', 'Its PLU doesn\'t match PourMyBev, or its tapped time is too late: **Edit** the keg.'],
        ['A keg I tapped vanished after an import', 'Its PLU didn\'t match the line: fix the PLU, or Undo Tap and re-tap.'],
        ['A received keg stays in the cooler after it went on', 'Its name or PLU didn\'t match: **Edit** the import\'s keg → **Use this cooler keg**.'],
        ['"overlaps keg #N" when saving', 'Adjust that keg\'s times first, or tick the adjoining-keg option.'],
    ], T2)]),
    ('Figures', [('table', ['Symptom', 'Likely Cause and Fix'], [
        ['Profit looks far too high', 'Kegs with $0 cost, or unassigned pours: clear both tiles.'],
        ['A yield shows in red', 'Wrong size or times, or one keg covering several: edit or split it.'],
        ['A keg ran dry with beer still showing', 'Unmetered loss or a wrong size: swap it as **Ran dry early**.'],
        ['% left goes below zero', 'A keg change wasn\'t set on the PMB Wall: **Swap** with the real time.'],
    ], T2)]),
])

h2('Questions', 'faq')
blocks([
    ('Introduction', 'Answers to questions that come up often.'),
    ('Do I need to import every backup?', 'No. Each PMB backup holds all pours, so the latest one is enough.'),
    ('Will an import undo my corrections?', 'No. Imports never change costs, sizes, notes or times you entered. They add pours, refresh the products, and change a keg only when PourMyBev shows a different product or a new keg.'),
    ('Why do new kegs from an import have $0 cost?', 'The import only knows what PourMyBev knows. Receive kegs before they go on, and the import uses your cost.'),
    ('Can two people use the page at once?', 'Yes. The page updates itself when someone else saves a change, and waits while you are typing.'),
    ('Does PMB Inventory Manager change PourMyBev?', 'No. It only reads PourMyBev\'s backups.'),
    ('Where is my data?', 'In master_beer.sqlite3 in the data folder (C:\\PMB Reports on the PMB computer), with daily copies in C:\\PMB Backups.'),
])

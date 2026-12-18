# Page-view logging: set up and read

This guide shows how to record page views of an MD-CMS site, and how to read the records.

## Choose a receiver

The renderer sends each record to the URL in `log-url:`. A receiver at that URL stores the record. MD-CMS has three receivers. They accept the same record and store the same seven columns.

| Receiver | File | Stores in | You need | Setup |
|---|---|---|---|---|
| Python script | `tools/log_receiver.py` | CSV file on your server | A Linux server, a domain, an HTTPS proxy | Sections 2–9 |
| Cloudflare Pages Function | `tools/cloudflare/functions/mdcms-log.js` | Cloudflare D1 (SQLite) | A site hosted on Cloudflare Pages | [Section 10](#10-receiver-on-cloudflare-pages-and-d1) |
| Google Apps Script | `tools/google-apps-script/mdcms-log.gs` | A Google Sheet | A Google account | [Section 11](#11-receiver-on-google-sheets-apps-script) |

The Python script keeps all data on a machine that you control. The other two store the data with Cloudflare or Google, under their terms. Name that company in your privacy notice. The reference for the `log-url:` key is in [reference-config.md → Page-view logging](reference-config.md#page-view-logging).

---

## 1. How it works

```mermaid
flowchart LR
    A["Reader opens a page"] --> B["Renderer (index.html)"]
    B -- "POST one JSON record<br>(sendBeacon, text/plain)" --> C["HTTPS reverse proxy<br>(Caddy or nginx)"]
    C -- "http://127.0.0.1:8090" --> D["tools/log_receiver.py"]
    D -- "append 1 row" --> E[("pageviews.csv")]
```

- The renderer sends one record each time it shows a page. It sends nothing when `log-url:` is not set.
- The receiver writes one CSV row for each record. It writes no IP address and no access log.
- The CSV file is an open, plain-text format. You can read it with any spreadsheet, `sqlite3`, Python or a text editor.

One record:

```json
{"time": "2026-12-17T09:52:50.120Z", "site": "My Docs", "page": "pages/guides/start.nb.md",
 "folder": "pages/guides", "section": "guides", "category": "nb", "session": "3f6c0a52-…"}
```

| Column | Content |
|---|---|
| `time` | Time of the view, UTC, ISO 8601. |
| `site` | `sitename` from `config.yml`. Use it to separate sites that share one receiver. |
| `page` | The file that the reader saw. A category variant keeps its suffix (`start.nb.md`). |
| `folder` | The directory of `page`. |
| `section` | The page's `section-id`. Empty if the page has none. |
| `category` | The active category code. Empty when categories are off. |
| `session` | A random id for one visit (one browser tab). A reload keeps it. A new tab gets a new id. |

---

## 2. Requirements

- A Linux server with Python 3.8 or later. The receiver uses the standard library only.
- A domain name that points to the server.
- An HTTPS reverse proxy. If your site uses HTTPS, the browser blocks a plain `http://` log URL.

The examples use these values. Replace them with your own.

| Value | Example |
|---|---|
| Log host | `log.example.org` |
| Log URL | `https://log.example.org/mdcms-log` |
| Receiver port | `8090` |
| CSV file | `/var/lib/mdcms-log/pageviews.csv` |

---

## 3. Install the receiver

Do these steps on the server.

1. Create a system user for the receiver:

   ```bash
   sudo useradd --system --no-create-home --shell /usr/sbin/nologin mdcms-log
   ```

2. Create the data directory:

   ```bash
   sudo install -d -o mdcms-log -g mdcms-log -m 750 /var/lib/mdcms-log
   ```

3. Download the receiver script:

   ```bash
   sudo curl -fsSL -o /usr/local/bin/mdcms-log-receiver \
     https://raw.githubusercontent.com/kbenestad/mdcms/main/tools/log_receiver.py
   sudo chmod 755 /usr/local/bin/mdcms-log-receiver
   ```

4. Read the script before you run it. It is 60 lines:

   ```bash
   less /usr/local/bin/mdcms-log-receiver
   ```

5. Create the systemd service file `/etc/systemd/system/mdcms-log.service`:

   ```ini
   [Unit]
   Description=MD-CMS page-view log receiver
   After=network.target

   [Service]
   User=mdcms-log
   Group=mdcms-log
   ExecStart=/usr/bin/python3 /usr/local/bin/mdcms-log-receiver --host 127.0.0.1 --port 8090 --file /var/lib/mdcms-log/pageviews.csv
   Restart=on-failure
   NoNewPrivileges=yes
   ProtectSystem=strict
   ProtectHome=yes
   ReadWritePaths=/var/lib/mdcms-log

   [Install]
   WantedBy=multi-user.target
   ```

6. Start the service:

   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now mdcms-log
   ```

7. Make sure that the service runs:

   ```bash
   systemctl status mdcms-log
   ```

   The status must show `active (running)`.

8. Send a test record to the receiver:

   ```bash
   curl -i -X POST -H 'Content-Type: text/plain' \
     --data '{"time":"2026-01-01T00:00:00Z","site":"test","page":"pages/test.md"}' \
     http://127.0.0.1:8090/
   ```

   The response must be `HTTP/1.0 204 No Content`.

9. Look at the CSV file:

   ```bash
   sudo cat /var/lib/mdcms-log/pageviews.csv
   ```

   The file must have a header row and one row for `pages/test.md`.

10. Remove the test row. Delete the file, and the receiver creates it again with a new header:

    ```bash
    sudo rm /var/lib/mdcms-log/pageviews.csv
    ```

The receiver listens on `127.0.0.1` only. Do not open port 8090 in the firewall. The reverse proxy in step 4 is the only public access.

---

## 4. Put HTTPS in front of the receiver

Use one of the two options.

### Option A: Caddy

Caddy gets a Let's Encrypt certificate automatically. Add this block to `/etc/caddy/Caddyfile`:

```
log.example.org {
    handle /mdcms-log {
        reverse_proxy 127.0.0.1:8090
    }
    handle {
        respond 404
    }
}
```

Reload Caddy:

```bash
sudo systemctl reload caddy
```

### Option B: nginx

Add this `location` to the `server` block for `log.example.org`. That block must already have a TLS certificate (for example from `certbot --nginx`).

```nginx
location = /mdcms-log {
    access_log off;
    client_max_body_size 4k;
    proxy_pass http://127.0.0.1:8090;
}
```

Test and reload nginx:

```bash
sudo nginx -t && sudo systemctl reload nginx
```

`access_log off` stops nginx from writing IP addresses to its own log. Caddy writes no access log unless you add a `log` directive. If you keep the proxy log, the IP addresses are stored there, not in the CSV.

### Test from outside the server

Do this step on your own computer:

```bash
curl -i -X POST -H 'Content-Type: text/plain' \
  --data '{"time":"2026-01-01T00:00:00Z","site":"test","page":"pages/test.md"}' \
  https://log.example.org/mdcms-log
```

The response must be `204`. Then delete the test row again (section 3, step 10).

---

## 5. Turn on logging in the site

1. Open the site's `config.yml`.
2. Add this line, or remove the `#` from the commented-out line:

   ```yaml
   log-url: "https://log.example.org/mdcms-log"
   ```

   Or use the CLI. Run `mdcms config <site-name>`, select **Page-view logging**, answer `y`, and type the URL.

3. Publish `config.yml` the same way that you publish the site (for example `git push`). You do not need to run `mdcms build`: the renderer reads `config.yml` when the page loads.

### Make sure that it works

1. Open the site in a browser.
2. Open the developer tools (F12) and select the **Network** tab.
3. Open a page of the site.
4. Find a request to `mdcms-log`. Its type is `ping` or `beacon`, and its status is `204`.
5. On the server, look at the last row of the CSV file:

   ```bash
   sudo tail -n 3 /var/lib/mdcms-log/pageviews.csv
   ```

### Turn off logging

Remove the `log-url:` line from `config.yml` and publish it. The renderer then sends nothing.

Or run `mdcms config <site-name>`, select **Page-view logging**, and answer `n`. This sets `log-url: ""`, which also turns logging off.

---

## 6. Read the data

The CSV file has one header row and one row per page view:

```
time,site,page,folder,section,category,session
2026-12-17T09:52:50.120Z,My Docs,pages/home.md,pages,,en,3f6c0a52-…
```

Copy the file from the server to your computer first:

```bash
scp server.example.org:/var/lib/mdcms-log/pageviews.csv .
```

If your user cannot read the file, add your user to the `mdcms-log` group on the server: `sudo usermod -aG mdcms-log $USER`, then log in again.

### Option A: a spreadsheet

1. Open `pageviews.csv` in LibreOffice Calc (or any spreadsheet).
2. In the import dialog, set **Separated by** to **Comma** and the character set to **UTF-8**.
3. Select the header row and turn on the filter (**Data → AutoFilter**).
4. Filter on `site`, `folder`, `section` or `category`.
5. For counts, insert a pivot table (**Insert → Pivot Table**): put `page` in **Row Fields** and `page` again in **Data Fields** with the function **Count**.

### Option B: SQLite

SQLite is a public-domain, single-file database. You need version 3.32 or later for `.import --csv`. Install it with `sudo apt install sqlite3` (Debian, Ubuntu, Raspberry Pi OS) or `brew install sqlite` (macOS).

1. Import the CSV into a database file:

   ```bash
   sqlite3 pageviews.db ".import --csv pageviews.csv views"
   ```

   The first row becomes the column names. To import again after you copy a new CSV, delete `pageviews.db` first.

2. Open the database:

   ```bash
   sqlite3 -box pageviews.db
   ```

3. Run the queries that you need. Each query is one command.

Views per page, most viewed first:

```sql
SELECT page, COUNT(*) AS views
FROM views GROUP BY page ORDER BY views DESC LIMIT 20;
```

Views per day:

```sql
SELECT substr(time, 1, 10) AS day, COUNT(*) AS views
FROM views GROUP BY day ORDER BY day;
```

Views and visits per site:

```sql
SELECT site, COUNT(*) AS views, COUNT(DISTINCT session) AS visits
FROM views GROUP BY site;
```

Views per category (for example per language):

```sql
SELECT category, COUNT(*) AS views
FROM views GROUP BY category ORDER BY views DESC;
```

Views per section:

```sql
SELECT section, COUNT(*) AS views
FROM views GROUP BY section ORDER BY views DESC;
```

Pages per visit (average):

```sql
SELECT ROUND(AVG(n), 1) AS pages_per_visit
FROM (SELECT COUNT(*) AS n FROM views WHERE session != '' GROUP BY session);
```

First page of each visit (entry pages):

```sql
SELECT page, COUNT(*) AS entries
FROM views v
WHERE time = (SELECT MIN(time) FROM views WHERE session = v.session)
  AND session != ''
GROUP BY page ORDER BY entries DESC LIMIT 20;
```

Export a result to a new CSV file:

```bash
sqlite3 -csv -header pageviews.db \
  "SELECT page, COUNT(*) AS views FROM views GROUP BY page ORDER BY views DESC;" > top-pages.csv
```

### Times

`time` is in UTC. To show the local time in a query, add an offset. This example is for Thailand (UTC+7):

```sql
SELECT datetime(substr(time, 1, 19), '+7 hours') AS local_time, page FROM views;
```

---

## 7. Keep the file small and delete old data

The receiver opens the file again for each record. You can move the file while the receiver runs. The receiver then starts a new file with a new header.

Start a new file each month:

```bash
sudo mv /var/lib/mdcms-log/pageviews.csv /var/lib/mdcms-log/pageviews-$(date +%Y-%m).csv
```

Delete monthly files that are older than 12 months:

```bash
sudo find /var/lib/mdcms-log -name 'pageviews-*.csv' -mtime +365 -delete
```

To do both automatically, put the two commands in a monthly cron job for root (`sudo crontab -e`):

```
0 0 1 * * mv /var/lib/mdcms-log/pageviews.csv /var/lib/mdcms-log/pageviews-$(date -d yesterday +\%Y-\%m).csv; find /var/lib/mdcms-log -name 'pageviews-*.csv' -mtime +365 -delete
```

Set the retention time that your privacy notice gives. See the privacy note in [reference-config.md → Page-view logging](reference-config.md#page-view-logging).

---

## 8. Limits

- **Not every view arrives.** Ad blockers and some privacy settings block requests to log URLs. A browser without `navigator.sendBeacon` sends nothing. Treat the counts as a lower limit.
- **No bot filter.** Crawlers that run JavaScript can create rows.
- **No security on the endpoint.** Anybody who knows the log URL can post fake rows. The receiver accepts records of 4 KB or less and cuts each field to 500 characters, so a flood cannot write very large rows, but it can fill the disk over time. Use the retention steps in section 7, and rate-limit the URL in the proxy if this is a risk.
- **One file, one process.** The receiver handles one request at a time. This is sufficient for a documentation or blog site. For a site with many views per second, use a different collector.

---

## 9. Troubleshooting

| Symptom | Cause | Action |
|---|---|---|
| No `mdcms-log` request in the Network tab | `log-url:` is not in the published `config.yml`, or the browser shows an old copy | Open `config.yml` on the live site and look for the key. Reload the page with Ctrl+Shift+R. |
| Request is blocked (`blocked:mixed-content`) | The site uses HTTPS and the log URL uses HTTP | Use an `https://` log URL (section 4). |
| Request is blocked by the client (`ERR_BLOCKED_BY_CLIENT`) | An ad blocker in your browser | Test in a private window without extensions. |
| Status `502` | The receiver does not run | `systemctl status mdcms-log` and `journalctl -u mdcms-log -n 50`. |
| Status `400` | The record is not JSON, or it has no `page` | Look at the request body in the Network tab. |
| Status `413` | The record is empty or larger than 4 KB | Look at the request body in the Network tab. |
| Status `404` | The path in the proxy does not match the path in `log-url:` | Make the two paths the same (`/mdcms-log`). |
| `Permission denied` in the journal | The service user cannot write the data directory | `sudo chown mdcms-log:mdcms-log /var/lib/mdcms-log` |

---

## 10. Receiver on Cloudflare Pages and D1

Use this receiver when Cloudflare Pages hosts the site. The function runs on the same domain as the site, so you need no extra server, domain or HTTPS proxy. D1 is Cloudflare's SQLite database.

```mermaid
flowchart LR
    A["Renderer"] -- "POST /mdcms-log" --> B["functions/mdcms-log.js<br>(Pages Function)"]
    B -- "INSERT 1 row" --> C[("D1 database<br>table pageviews")]
```

### Requirements

- A Cloudflare account and a Pages project for the site.
- Node.js 18 or later on your computer, for the `wrangler` command (`npx wrangler` downloads it).

### Install

Do these steps on your computer.

1. Log in to Cloudflare:

   ```bash
   npx wrangler login
   ```

2. Create the database. `--location apac` keeps it near readers in Asia. Other values: `weur`, `eeur`, `oc`, `wnam`, `enam`. To keep the data inside the EU, use `--jurisdiction eu` instead.

   ```bash
   npx wrangler d1 create mdcms-log --location apac
   ```

3. Create the table:

   ```bash
   npx wrangler d1 execute mdcms-log --remote --file tools/cloudflare/schema.sql
   ```

4. Copy the function into the Pages project. The `functions/` folder goes in the project root: the root of the Git repository if Cloudflare builds from Git, or the folder where you run `wrangler pages deploy`.

   ```bash
   mkdir -p functions
   cp tools/cloudflare/functions/mdcms-log.js functions/
   ```

   The file name sets the URL: `functions/mdcms-log.js` answers `https://<your-site>/mdcms-log`.

5. Connect the database to the function. In the Cloudflare dashboard, go to **Workers & Pages** > your project > **Settings** > **Bindings** > **Add** > **D1 database bindings**. Set **Variable name** to `DB`. Set **D1 database** to `mdcms-log`. Save.

6. Publish the site again (for example `git push`, or `npx wrangler pages deploy <site-folder>`). The binding works only after a new deployment.

7. Set the log URL in `config.yml`, then publish again:

   ```yaml
   log-url: "https://<your-site>/mdcms-log"
   ```

   Or run `mdcms config <site-name>` and select **Page-view logging**.

### Make sure that it works

1. Open a page of the site. In the developer tools (F12), **Network** tab, find the `mdcms-log` request. Its status must be `204`.
2. Read the last rows:

   ```bash
   npx wrangler d1 execute mdcms-log --remote --command "SELECT * FROM pageviews ORDER BY id DESC LIMIT 5"
   ```

### Read the data

Run a query in D1 directly:

```bash
npx wrangler d1 execute mdcms-log --remote --command "SELECT page, COUNT(*) AS views FROM pageviews GROUP BY page ORDER BY views DESC LIMIT 20"
```

Or copy all data to a local SQLite file, then use the queries in section 6, Option B. In those queries, change the table name `views` to `pageviews`.

```bash
npx wrangler d1 export mdcms-log --remote --table pageviews --output pageviews.sql
sqlite3 pageviews.db < pageviews.sql
sqlite3 -box pageviews.db
```

### Delete old data

Delete rows that are older than 12 months:

```bash
npx wrangler d1 execute mdcms-log --remote --command "DELETE FROM pageviews WHERE time < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-12 months')"
```

### Limits

- **Free plan: 100,000 function requests per day** for all Pages Functions and Workers in the account. The count resets at 00:00 UTC. Static files (pages, images) do not count.
- **When the limit is reached**, the setting **Settings** > **Runtime** > **Fail open / closed** decides what happens. **Fail open** (the default) serves the site as usual, and log records are lost until 00:00 UTC. Keep it on **Fail open**, so that logging can never stop the site.
- **D1 free plan: 500 MB per database.** One row is approximately 200 bytes, so 500 MB holds more than 2 million views. Use the delete command above to stay below the limit.
- The other limits in section 8 also apply. Anybody can post fake rows to the URL.

### Troubleshooting

| Symptom | Cause | Action |
|---|---|---|
| Status `404` or `405` | The function is not deployed, or `functions/` is in the wrong folder | Look for the function in the dashboard: your project > **Functions**. Do step 4 again. |
| Status `500` | No `DB` binding, or no `pageviews` table | Do step 5 and publish again. Do step 3. |
| Status `404` on a day with many views, after it worked before | The daily limit was reached, and fail open now serves the site without the function | Wait until 00:00 UTC, or use a paid plan. |

---

## 11. Receiver on Google Sheets (Apps Script)

Use this receiver when you have no server and do not use Cloudflare. Each page view becomes one row in a Google Sheet. It works with a free Google account.

```mermaid
flowchart LR
    A["Renderer"] -- "POST" --> B["Apps Script web app<br>(script.google.com/…/exec)"]
    B -- "append 1 row" --> C[("Google Sheet<br>tab pageviews")]
```

### Install

1. Go to [sheets.new](https://sheets.new) and create an empty spreadsheet. Give it a name, for example `MD-CMS page views`.
2. Select **Extensions** > **Apps Script**.
3. Delete the code in `Code.gs`. Paste the full content of `tools/google-apps-script/mdcms-log.gs`. Select **Save** (Ctrl+S).
4. Select **Deploy** > **New deployment**.
5. Select the gear icon next to **Select type**, then select **Web app**.
6. Set **Execute as** to **Me**. Set **Who has access** to **Anyone**. The renderer sends no Google sign-in, so other values block every record.
7. Select **Deploy**. Select **Authorize access** and allow the script to edit your spreadsheets. Google shows "Google hasn't verified this app" because you wrote the script: select **Advanced** > **Go to … (unsafe)**.
8. Copy the **Web app URL**. It ends in `/exec`.
9. Set the log URL in `config.yml`, then publish the site:

   ```yaml
   log-url: "https://script.google.com/macros/s/<deployment-id>/exec"
   ```

   Or run `mdcms config <site-name>` and select **Page-view logging**.

The script creates the tab `pageviews` and its header row with the first record.

### Make sure that it works

1. Open a page of the site. In the developer tools (F12), **Network** tab, find the request to `script.google.com`. A status `302` is correct: Google sends a redirect after the script runs.
2. Open the spreadsheet. The tab `pageviews` has a new row.

To test without the site, run this on your computer. The reply must be `ok`:

```bash
curl -sL -H 'Content-Type: text/plain' \
  -d '{"time":"2026-12-18T00:00:00Z","site":"test","page":"pages/home.md"}' \
  'https://script.google.com/macros/s/<deployment-id>/exec'
```

The reply is `too large`, `bad json` or `no page` if the script refused the record. Then delete the test row in the sheet.

### Change the script

If you edit the script, the web app keeps the old code until you deploy a new version. Select **Deploy** > **Manage deployments** > the pencil icon > **Version** > **New version** > **Deploy**. The URL stays the same. **New deployment** makes a new URL, and then you must change `log-url:`.

### Read the data

- Use the sheet directly: **Data** > **Create a filter**, or **Insert** > **Pivot table** with `page` in **Rows** and `page` in **Values** (**COUNTA**).
- Or download it: **File** > **Download** > **Comma-separated values (.csv)**. The file has the same columns as the CSV of the Python receiver, so section 6 applies.

The script stores every value as plain text, so Sheets never changes a value into a date or a formula. `time` is in UTC (section 6, *Times*).

### Delete old data

Select the old rows, then right-click > **Delete rows**. Or download the sheet as CSV each month, then delete all rows below the header.

### Limits

- **A Google Sheet holds 10 million cells.** One view uses 7 cells, so one sheet holds approximately 1.4 million views. Delete old rows before then.
- **Slow.** Apps Script needs much more time per record than the other receivers. A free account runs at most 30 copies of the script at the same time, so a burst of more than 30 views at one time can lose records. This is sufficient for a small site.
- **Google stores the data.** Google does not give the reader's IP address to the script, but Google's servers receive the request. Name Google in your privacy notice.
- The other limits in section 8 also apply. Anybody who knows the URL can post fake rows.

### Troubleshooting

| Symptom | Cause | Action |
|---|---|---|
| Status `401` or `403`, or a Google sign-in page | **Who has access** is not **Anyone** | **Deploy** > **Manage deployments** > pencil > **Who has access** > **Anyone**. |
| `curl` reply is an HTML page "Script function not found: doPost" | The script was not saved before you deployed | Save, then deploy a new version (*Change the script*). |
| New code has no effect | The deployment still runs the old version | Deploy a new version (*Change the script*). |
| Rows stop after you changed the script | You used **New deployment**, and the URL changed | Put the new URL in `log-url:`, or use **Manage deployments** next time. |

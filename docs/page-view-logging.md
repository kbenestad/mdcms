# Page-view logging: set up and read

This guide tells you how to record the page views of an MD-CMS site. It also tells you how to read the records.

## Words in this guide

This guide uses each of these words with one meaning only.

| Word | Meaning |
|---|---|
| **renderer** | The file `index.html` of your site. It shows the pages in the browser of the reader. |
| **record** | The data about one page view. The renderer sends one record for each page view. |
| **log URL** | The web address that gets the records. You write it in `config.yml` as `log-url:`. |
| **receiver** | The program at the log URL. It stores each record as one row. |
| **row** | One stored record: one line in a CSV file, a database table or a spreadsheet. |

---

## 1. How page-view logging works

```mermaid
flowchart LR
    A["Reader opens a page"] --> B["Renderer<br>(index.html)"]
    B -- "1 record" --> C["Log URL"]
    C --> D["Receiver"]
    D -- "1 row" --> E[("Storage")]
```

1. A reader opens a page of your site.
2. The renderer sends one record to the log URL.
3. The receiver stores the record as one row.

The renderer sends nothing when `config.yml` has no log URL.

This is one record:

```json
{"time": "2026-12-17T09:52:50.120Z", "site": "My Docs", "page": "pages/guides/start.nb.md",
 "folder": "pages/guides", "section": "guides", "category": "nb", "session": "3f6c0a52-…"}
```

Each row has these 7 columns:

| Column | Content |
|---|---|
| `time` | The time of the page view. The time zone is UTC. The format is ISO 8601. |
| `site` | The `sitename` from `config.yml`. Use it when more sites send records to one receiver. |
| `page` | The file that the reader saw. A category variant keeps its suffix, for example `start.nb.md`. |
| `folder` | The folder of `page`. |
| `section` | The `section-id` of the page. It is empty when the page has no `section-id`. |
| `category` | The active category code. It is empty when categories are off. |
| `session` | A random id for one visit in one browser tab. A reload keeps the id. A new tab gets a new id. |

No receiver stores the IP address of the reader.

---

## 2. Choose a receiver

MD-CMS has 3 receivers. All 3 receivers accept the same record. All 3 receivers store the same 7 columns in a table with the name `pageviews`.

| | A. Python script | B. Cloudflare Pages Function | C. Google Apps Script |
|---|---|---|---|
| File | `tools/log_receiver.py` | `tools/cloudflare/functions/mdcms-log.js` | `tools/google-apps-script/mdcms-log.gs` |
| Storage | A CSV file on your server | A Cloudflare D1 database | A Google Sheet |
| You must have | A Linux server, a domain name, an HTTPS proxy | A site on Cloudflare Pages | A Google account |
| Who keeps the data | You | Cloudflare | Google |
| Setup | [Section 3](#3-receiver-a-python-script-on-your-server) | [Section 4](#4-receiver-b-cloudflare-pages-function) | [Section 5](#5-receiver-c-google-apps-script) |

Receiver A keeps all data on a computer that you control. Receivers B and C keep the data with a company. Write the name of that company in your privacy notice.

After you install a receiver, do [section 6](#6-turn-on-logging-in-the-site).

---

## 3. Receiver A: Python script on your server

```mermaid
flowchart LR
    A["Renderer"] -- "record" --> B["HTTPS proxy<br>(Caddy or nginx)"]
    B -- "http://127.0.0.1:8090" --> C["tools/log_receiver.py"]
    C -- "1 row" --> D[("pageviews.csv")]
```

### 3.1 Requirements

- A Linux server with Python 3.8 or later. The receiver uses only the Python standard library.
- A domain name that points to the server.
- An HTTPS proxy. When your site uses HTTPS, the browser blocks a log URL that starts with `http://`.

The examples use these values. Replace them with your values.

| Value | Example |
|---|---|
| Log host | `log.example.org` |
| Log URL | `https://log.example.org/mdcms-log` |
| Receiver port | `8090` |
| CSV file | `/var/lib/mdcms-log/pageviews.csv` |

### 3.2 Install the receiver

Do these steps on the server.

1. Create a system user for the receiver:

   ```bash
   sudo useradd --system --no-create-home --shell /usr/sbin/nologin mdcms-log
   ```

2. Create the data folder:

   ```bash
   sudo install -d -o mdcms-log -g mdcms-log -m 750 /var/lib/mdcms-log
   ```

3. Download the receiver:

   ```bash
   sudo curl -fsSL -o /usr/local/bin/mdcms-log-receiver \
     https://raw.githubusercontent.com/kbenestad/mdcms/main/tools/log_receiver.py
   ```

4. Make the receiver executable:

   ```bash
   sudo chmod 755 /usr/local/bin/mdcms-log-receiver
   ```

5. Read the receiver before you run it. It has 60 lines:

   ```bash
   less /usr/local/bin/mdcms-log-receiver
   ```

6. Create the file `/etc/systemd/system/mdcms-log.service` with this content:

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

7. Load the new service file:

   ```bash
   sudo systemctl daemon-reload
   ```

8. Start the service. The service also starts each time the server starts:

   ```bash
   sudo systemctl enable --now mdcms-log
   ```

9. Make sure that the service runs:

   ```bash
   systemctl status mdcms-log
   ```

   The status must show `active (running)`.

10. Send a test record to the receiver:

    ```bash
    curl -i -X POST -H 'Content-Type: text/plain' \
      --data '{"time":"2026-01-01T00:00:00Z","site":"test","page":"pages/test.md"}' \
      http://127.0.0.1:8090/
    ```

    The response must be `HTTP/1.0 204 No Content`.

11. Look at the CSV file:

    ```bash
    sudo cat /var/lib/mdcms-log/pageviews.csv
    ```

    The file must have a header row and one row for `pages/test.md`.

12. Delete the CSV file. This removes the test row. The receiver makes a new file with a header for the next record:

    ```bash
    sudo rm /var/lib/mdcms-log/pageviews.csv
    ```

The receiver accepts connections from `127.0.0.1` only. Do not open port 8090 in the firewall. The HTTPS proxy (section 3.3) is the only public access.

### 3.3 Put an HTTPS proxy in front of the receiver

Use option A or option B.

**Option A: Caddy.** Caddy gets a Let's Encrypt certificate automatically.

1. Add this block to `/etc/caddy/Caddyfile`:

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

2. Load the new configuration:

   ```bash
   sudo systemctl reload caddy
   ```

Caddy writes no access log when the Caddyfile has no `log` directive.

**Option B: nginx.** The `server` block for `log.example.org` must already have a TLS certificate, for example from `certbot --nginx`.

1. Add this `location` block to that `server` block:

   ```nginx
   location = /mdcms-log {
       access_log off;
       client_max_body_size 4k;
       proxy_pass http://127.0.0.1:8090;
   }
   ```

2. Test the configuration:

   ```bash
   sudo nginx -t
   ```

3. Load the new configuration:

   ```bash
   sudo systemctl reload nginx
   ```

`access_log off` stops nginx from writing IP addresses to its access log. When you keep a proxy access log, the IP addresses are in that log.

### 3.4 Test from outside the server

1. On your computer, send a test record:

   ```bash
   curl -i -X POST -H 'Content-Type: text/plain' \
     --data '{"time":"2026-01-01T00:00:00Z","site":"test","page":"pages/test.md"}' \
     https://log.example.org/mdcms-log
   ```

   The response must be `204`.

2. On the server, delete the CSV file again (section 3.2, step 12).

Then do [section 6](#6-turn-on-logging-in-the-site).

---

## 4. Receiver B: Cloudflare Pages Function

Use receiver B when Cloudflare Pages hosts your site. Receiver B runs on the same domain as your site. Thus you do not need a server, a domain name or an HTTPS proxy.

```mermaid
flowchart LR
    A["Renderer"] -- "record" --> B["https://docs.example.org/mdcms-log<br>(functions/mdcms-log.js)"]
    B -- "1 row" --> C[("D1 database mdcms-log<br>table pageviews")]
```

### 4.1 How a file becomes a URL

Cloudflare Pages looks for a folder with the name `functions` in your project. Each `.js` file in that folder becomes one URL on your site.

To get the URL, Cloudflare does 2 things to the file path:

1. It removes `functions/` from the start.
2. It removes `.js` from the end.

The remaining text is the path of the URL. Examples for the site `https://docs.example.org`:

| File in your project | URL on your site |
|---|---|
| `functions/mdcms-log.js` | `https://docs.example.org/mdcms-log` |
| `functions/stats.js` | `https://docs.example.org/stats` |
| `functions/api/hello.js` | `https://docs.example.org/api/hello` |

Receiver B is the file `mdcms-log.js`. Put it in `functions/`. Then the log URL is `https://<your-domain>/mdcms-log`.

The `functions` folder must be in the **project root**. The project root is a different folder for each publish method:

| How you publish | Project root |
|---|---|
| Cloudflare builds from your Git repository | The top folder of the repository |
| You run `npx wrangler pages deploy <folder>` | The folder where you run the command |

Example: your Git repository has the site in the folder `site/`. Cloudflare publishes `site/` (the **Build output directory**). Then the files are:

```
my-repository/            ← project root
├── functions/
│   └── mdcms-log.js      ← receiver B
└── site/                 ← build output directory
    ├── index.html
    ├── config.yml
    └── pages/
```

Example: your site is at the top of the Git repository. Then the files are:

```
my-repository/            ← project root and build output directory
├── functions/
│   └── mdcms-log.js      ← receiver B
├── index.html
├── config.yml
└── pages/
```

### 4.2 Requirements

- A Cloudflare account.
- A Cloudflare Pages project for your site.
- Node.js 18 or later on your computer. Node.js gives the command `npx wrangler`.

The examples use these values. Replace them with your values.

| Value | Example |
|---|---|
| Site | `https://docs.example.org` |
| Log URL | `https://docs.example.org/mdcms-log` |
| D1 database | `mdcms-log` |

### 4.3 Install the receiver

Do steps 1 to 6 on your computer, in the project root.

1. Log in to Cloudflare:

   ```bash
   npx wrangler login
   ```

2. Create the D1 database. `--location apac` puts the database near readers in Asia:

   ```bash
   npx wrangler d1 create mdcms-log --location apac
   ```

   Other locations: `weur`, `eeur`, `oc`, `wnam`, `enam`. To keep the data in the EU, use `--jurisdiction eu` and no `--location`.

3. Download the table definition:

   ```bash
   curl -fsSL -o schema.sql \
     https://raw.githubusercontent.com/kbenestad/mdcms/main/tools/cloudflare/schema.sql
   ```

4. Create the table `pageviews` in the database:

   ```bash
   npx wrangler d1 execute mdcms-log --remote --file schema.sql
   ```

5. Create the `functions` folder:

   ```bash
   mkdir -p functions
   ```

6. Download receiver B into the `functions` folder:

   ```bash
   curl -fsSL -o functions/mdcms-log.js \
     https://raw.githubusercontent.com/kbenestad/mdcms/main/tools/cloudflare/functions/mdcms-log.js
   ```

Do steps 7 to 13 in the Cloudflare dashboard. These steps connect the database to receiver B.

7. Open [dash.cloudflare.com](https://dash.cloudflare.com).
8. Select **Workers & Pages**.
9. Select your Pages project.
10. Select **Settings** > **Bindings** > **Add** > **D1 database bindings**.
11. In **Variable name**, type `DB`.
12. In **D1 database**, select `mdcms-log`.
13. Select **Save**.

14. Publish your site again, with the new `functions` folder. For Git: commit the folder, then push. For Wrangler: run `npx wrangler pages deploy <folder>`. The database connection works only after this new publish.

Then do [section 6](#6-turn-on-logging-in-the-site). Use the log URL `https://<your-domain>/mdcms-log`.

### 4.4 Set what happens at the daily limit

The free plan allows 100,000 function requests per day. When your account uses all of them, Cloudflare does one of 2 things:

| Setting | Result |
|---|---|
| **Fail open** (default) | Your site works. The records are lost until 00:00 UTC. |
| **Fail closed** | Your site shows an error page until 00:00 UTC. |

Keep **Fail open**. Then logging can never stop your site.

1. In your Pages project, select **Settings** > **Runtime**.
2. Make sure that **Fail open / closed** shows **Fail open**.

---

## 5. Receiver C: Google Apps Script

Use receiver C when you have no server and do not use Cloudflare. You need only a Google account. Receiver C writes each record as one row in a Google Sheet.

```mermaid
flowchart LR
    A["Renderer"] -- "record" --> B["https://script.google.com/macros/s/…/exec<br>(mdcms-log.gs)"]
    B -- "1 row" --> C[("Google Sheet<br>tab pageviews")]
```

### 5.1 Install the receiver

1. Open [sheets.new](https://sheets.new). Google makes a new, empty spreadsheet.
2. Give the spreadsheet a name, for example `MD-CMS page views`.
3. Select **Extensions** > **Apps Script**. A new browser tab opens with the file `Code.gs`.
4. Delete all text in `Code.gs`.
5. Open [mdcms-log.gs](https://raw.githubusercontent.com/kbenestad/mdcms/main/tools/google-apps-script/mdcms-log.gs). Copy all its text.
6. Paste the text into `Code.gs`.
7. Select **Save** (Ctrl+S).
8. Select **Deploy** > **New deployment**.
9. Select the gear icon next to **Select type**.
10. Select **Web app**.
11. Set **Execute as** to **Me**.
12. Set **Who has access** to **Anyone**. The renderer does not log in to Google. With other values, Google blocks all records. If **Anyone** is not in the list, read section 5.4.
13. Select **Deploy**.
14. Select **Authorize access**. Select your Google account.
15. Google shows "Google hasn't verified this app". This is because you wrote the script. Select **Advanced** > **Go to … (unsafe)**.
16. Select **Allow**.
17. Copy the **Web app URL**. It ends with `/exec`. This is your log URL.

Then do [section 6](#6-turn-on-logging-in-the-site). Use the Web app URL as the log URL.

Receiver C makes the tab `pageviews` and its header row when it gets the first record.

### 5.2 Test the receiver

1. On your computer, send a test record. Replace `<deployment-id>` with the text in your Web app URL:

   ```bash
   curl -sL -H 'Content-Type: text/plain' \
     -d '{"time":"2026-01-01T00:00:00Z","site":"test","page":"pages/test.md"}' \
     'https://script.google.com/macros/s/<deployment-id>/exec'
   ```

   The response must be `ok`.

2. Open the spreadsheet. The tab `pageviews` must have a row for `pages/test.md`.
3. Delete the test row.

Receiver C cannot send an HTTP error status. It sends one of these words:

| Response | Meaning |
|---|---|
| `ok` | Receiver C stored the record. |
| `too large` | The record is empty or larger than 4 KB. |
| `bad json` | The record is not JSON. |
| `no page` | The record has no `page`. |

### 5.3 Change the script

After you change the script, the Web app URL runs the old script. Do these steps to publish the change and keep the same URL:

1. Select **Deploy** > **Manage deployments**.
2. Select the pencil icon.
3. In **Version**, select **New version**.
4. Select **Deploy**.

Do not use **New deployment** for a change. **New deployment** makes a new URL. Then you must change the log URL in `config.yml`.

### 5.4 Google Workspace accounts

A Google Workspace account (business, education or nonprofit) has an administrator. The administrator can block receiver C. A personal Google account (`@gmail.com`) has no administrator, so these problems do not occur.

| Problem | Cause |
|---|---|
| **Extensions** has no **Apps Script**, or **Apps Script** opens an error page (also in a private window) | Apps Script is off for your account. |
| **Who has access** has no **Anyone**. It shows only **Only myself** and **Anyone within <your organization>**, or also **Anyone with Google account**. | Sharing outside your organization is off. |
| The Web app URL shows "Sorry, unable to open the file at this time" in a private browser window | One of the two causes above, or the deployment is not set to **Anyone**. |

An administrator of your organization must change these settings. Send the administrator this procedure.

To turn on Apps Script:

1. Open [admin.google.com](https://admin.google.com).
2. Select **Menu** > **Apps** > **Google Workspace** > **Drive and Docs**.
3. Select **Google Apps Script**.
4. Select **On for everyone**. Or select only your organizational unit at the left, then set **Service status** to **On**.
5. Select **Save**.

To allow **Anyone** for web apps:

1. Select **Menu** > **Apps** > **Google Workspace** > **Drive and Docs**.
2. Select **Sharing settings** > **Sharing options**.
3. Set **Sharing outside of <your organization>** to **ON**.
4. Select the option that lets users make files and published web content visible to anyone with the link.
5. Select **Save**.

A change can take up to 24 hours. After the change, do section 5.1 again from step 8.

Step 3 of the second procedure lets all users share Drive files outside the organization. Some organizations do not allow this. In that case, use receiver C with a personal Google account, or use receiver A or B.

---

## 6. Turn on logging in the site

Do this section after you install a receiver.

1. Open the `config.yml` of your site.
2. Find the line `# log-url:`. If there is no such line, go to step 4.
3. Remove the `#` and the space at the start of the line.
4. Set the line to your log URL:

   ```yaml
   log-url: "https://log.example.org/mdcms-log"
   ```

5. Publish `config.yml` in the usual way, for example with `git push`.

You can also do steps 1 to 4 with the CLI:

1. Run `mdcms config <site-name>`.
2. Select **Page-view logging**.
3. Type `y`.
4. Type your log URL.

You do not need `mdcms build`. The renderer reads `config.yml` each time a page loads.

### 6.1 Make sure that logging works

1. Open your site in a browser.
2. Push F12. The developer tools open.
3. Select the **Network** tab.
4. Open a page of your site.
5. Find the request to your log URL. Its type is `ping` or `beacon`.
6. Look at the status of the request:

   | Receiver | Correct status |
   |---|---|
   | A. Python script | `204` |
   | B. Cloudflare Pages Function | `204` |
   | C. Google Apps Script | `302`. Google sends a redirect after the script runs. |

7. Look at the storage. It must have a new row.

   | Receiver | Command or action |
   |---|---|
   | A | On the server: `sudo tail -n 3 /var/lib/mdcms-log/pageviews.csv` |
   | B | `npx wrangler d1 execute mdcms-log --remote --command "SELECT * FROM pageviews ORDER BY id DESC LIMIT 5"` |
   | C | Open the spreadsheet, tab `pageviews`. |

### 6.2 Turn off logging

1. Remove the `log-url:` line from `config.yml`.
2. Publish `config.yml`.

Or use the CLI:

1. Run `mdcms config <site-name>`.
2. Select **Page-view logging**.
3. Type `n`. The CLI sets `log-url: ""`. The renderer then sends nothing.

---

## 7. Read the data

### 7.1 Get the data

Get a CSV file or a SQLite database file from your receiver.

**Receiver A.** Copy the CSV file from the server to your computer:

```bash
scp server.example.org:/var/lib/mdcms-log/pageviews.csv .
```

If your user cannot read the file, add your user to the group `mdcms-log` on the server. Then log in again:

```bash
sudo usermod -aG mdcms-log $USER
```

**Receiver B.** Export the table to a SQL file:

```bash
npx wrangler d1 export mdcms-log --remote --table pageviews --output pageviews.sql
```

Then make a SQLite database file from it:

```bash
sqlite3 pageviews.db < pageviews.sql
```

Go to section 7.3, step 2.

**Receiver C.** In the spreadsheet, open the tab `pageviews`. Select **File** > **Download** > **Comma-separated values (.csv)**. Save the file as `pageviews.csv`.

Receiver C stores each value as text. Thus Sheets does not change a value into a date or a formula.

### 7.2 Option A: a spreadsheet

Use this option for a CSV file (receivers A and C). For receiver C, you can also do these steps in Google Sheets.

1. Open `pageviews.csv` in LibreOffice Calc or in a different spreadsheet program.
2. In the import window, set **Separated by** to **Comma**.
3. Set **Character set** to **UTF-8**.
4. Select the header row.
5. Select **Data** > **AutoFilter**.
6. Filter on `site`, `folder`, `section` or `category`.

To count the views of each page:

1. Select **Insert** > **Pivot Table**.
2. Put `page` in **Row Fields**.
3. Put `page` in **Data Fields**.
4. Set the function to **Count**.

### 7.3 Option B: SQLite

SQLite is a public-domain database in one file. You need SQLite 3.32 or later.

To install SQLite:

- Debian, Ubuntu, Raspberry Pi OS: `sudo apt install sqlite3`
- macOS: `brew install sqlite`

1. Import the CSV file into a database file (receivers A and C). The first row gives the column names:

   ```bash
   sqlite3 pageviews.db ".import --csv pageviews.csv pageviews"
   ```

   To import a new CSV file, delete `pageviews.db` first.

2. Open the database:

   ```bash
   sqlite3 -box pageviews.db
   ```

3. Type a query. Each query is one command.

Views per page, most views first:

```sql
SELECT page, COUNT(*) AS views
FROM pageviews GROUP BY page ORDER BY views DESC LIMIT 20;
```

Views per day:

```sql
SELECT substr(time, 1, 10) AS day, COUNT(*) AS views
FROM pageviews GROUP BY day ORDER BY day;
```

Views and visits per site:

```sql
SELECT site, COUNT(*) AS views, COUNT(DISTINCT session) AS visits
FROM pageviews GROUP BY site;
```

Views per category, for example per language:

```sql
SELECT category, COUNT(*) AS views
FROM pageviews GROUP BY category ORDER BY views DESC;
```

Views per section:

```sql
SELECT section, COUNT(*) AS views
FROM pageviews GROUP BY section ORDER BY views DESC;
```

Average number of pages per visit:

```sql
SELECT ROUND(AVG(n), 1) AS pages_per_visit
FROM (SELECT COUNT(*) AS n FROM pageviews WHERE session != '' GROUP BY session);
```

First page of each visit:

```sql
SELECT page, COUNT(*) AS entries
FROM pageviews v
WHERE time = (SELECT MIN(time) FROM pageviews WHERE session = v.session)
  AND session != ''
GROUP BY page ORDER BY entries DESC LIMIT 20;
```

To write a result to a new CSV file, run this command in the terminal (not in `sqlite3`):

```bash
sqlite3 -csv -header pageviews.db \
  "SELECT page, COUNT(*) AS views FROM pageviews GROUP BY page ORDER BY views DESC;" > top-pages.csv
```

For receiver B, you can also send a query to D1 directly:

```bash
npx wrangler d1 execute mdcms-log --remote --command "SELECT page, COUNT(*) AS views FROM pageviews GROUP BY page ORDER BY views DESC LIMIT 20"
```

### 7.4 Local time

The `time` column is in UTC. To show the local time, add the offset of your time zone. This example is for Thailand (UTC+7):

```sql
SELECT datetime(substr(time, 1, 19), '+7 hours') AS local_time, page FROM pageviews;
```

---

## 8. Delete old data

Keep the data only for the time that your privacy notice gives. Also read the privacy note in [reference-config.md → Page-view logging](reference-config.md#page-view-logging).

### 8.1 Receiver A

The receiver opens the CSV file again for each record. Thus you can move the file while the receiver runs. The receiver then makes a new file with a header.

1. Move the current file to a monthly file:

   ```bash
   sudo mv /var/lib/mdcms-log/pageviews.csv /var/lib/mdcms-log/pageviews-$(date +%Y-%m).csv
   ```

2. Delete the monthly files that are older than 12 months:

   ```bash
   sudo find /var/lib/mdcms-log -name 'pageviews-*.csv' -mtime +365 -delete
   ```

To do steps 1 and 2 automatically each month:

1. Open the cron table of root:

   ```bash
   sudo crontab -e
   ```

2. Add this line:

   ```
   0 0 1 * * mv /var/lib/mdcms-log/pageviews.csv /var/lib/mdcms-log/pageviews-$(date -d yesterday +\%Y-\%m).csv; find /var/lib/mdcms-log -name 'pageviews-*.csv' -mtime +365 -delete
   ```

### 8.2 Receiver B

Delete the rows that are older than 12 months:

```bash
npx wrangler d1 execute mdcms-log --remote --command "DELETE FROM pageviews WHERE time < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-12 months')"
```

### 8.3 Receiver C

1. In the spreadsheet, select the old rows. Do not select the header row.
2. Right-click the rows.
3. Select **Delete rows**.

---

## 9. Limits

### 9.1 All receivers

- **Some views do not arrive.** Ad blockers and some privacy settings block the records. A browser without `navigator.sendBeacon` sends no records. Thus the counts are a minimum.
- **No filter for bots.** A crawler that runs JavaScript can make rows.
- **No access control.** A person who knows the log URL can send false records. Each receiver accepts records of 4 KB or less. Each receiver cuts each value to 500 characters. But a large number of false records can fill the storage. Delete old data regularly (section 8).

### 9.2 Receiver A

- The receiver does one request at a time. This is sufficient for a documentation site or a blog. For many views each second, use a different receiver.
- To stop a flood of false records, set a rate limit for the log URL in the HTTPS proxy.

### 9.3 Receiver B

- **100,000 function requests per day** on the free plan. This limit is for all Pages Functions and Workers in your Cloudflare account. The count starts again at 00:00 UTC. Static files, for example pages and images, are not in the count.
- **500 MB for each D1 database** on the free plan. One row is approximately 200 bytes. Thus 500 MB holds more than 2 million rows.

### 9.4 Receiver C

- **10 million cells for each Google spreadsheet.** One row uses 7 cells. Thus one spreadsheet holds approximately 1.4 million rows.
- **Slow.** Receiver C needs more time for each record than receivers A and B. A free Google account runs a maximum of 30 copies of the script at the same time. When more than 30 records arrive at the same time, some records are lost. This is sufficient for a small site.
- **Google gets the request.** Google does not give the IP address of the reader to the script. But the servers of Google get the request.

---

## 10. Troubleshooting

### 10.1 All receivers

| Problem | Cause | Action |
|---|---|---|
| The **Network** tab shows no request to the log URL | The published `config.yml` has no log URL, or the browser shows an old copy | Open `config.yml` on the live site. Look for `log-url:`. Push Ctrl+Shift+R to load the page again. |
| The request is blocked with `blocked:mixed-content` | The site uses HTTPS and the log URL starts with `http://` | Use a log URL that starts with `https://`. |
| The request is blocked with `ERR_BLOCKED_BY_CLIENT` | An ad blocker in your browser | Test in a private window without extensions. |

### 10.2 Receiver A

| Problem | Cause | Action |
|---|---|---|
| Status `502` | The receiver does not run | Run `systemctl status mdcms-log`. Run `journalctl -u mdcms-log -n 50`. |
| Status `400` | The record is not JSON, or the record has no `page` | Look at the request body in the **Network** tab. |
| Status `413` | The record is empty or larger than 4 KB | Look at the request body in the **Network** tab. |
| Status `404` | The path in the proxy is not the same as the path in the log URL | Use the same path in both, for example `/mdcms-log`. |
| `Permission denied` in the journal | The user `mdcms-log` cannot write to the data folder | Run `sudo chown mdcms-log:mdcms-log /var/lib/mdcms-log`. |

### 10.3 Receiver B

| Problem | Cause | Action |
|---|---|---|
| Status `404` or `405` | The `functions` folder is not in the project root, or you did not publish again | Read section 4.1. Look for `mdcms-log` in your Pages project > **Functions**. |
| Status `500` | The binding `DB` is missing, or the table `pageviews` is missing | Do section 4.3, steps 7 to 14. Do section 4.3, step 4. |
| Status `404` on a day with many views, and it worked before | The account used all 100,000 requests for the day. **Fail open** now shows the site without receiver B. | Wait until 00:00 UTC, or use a paid plan. |

### 10.4 Receiver C

| Problem | Cause | Action |
|---|---|---|
| **Extensions** > **Apps Script** opens an error page, for example "Sorry, unable to open the file at this time" | You are logged in to more than one Google account in this browser, and Apps Script opens the wrong account | Open a private browser window. Log in only to the account that owns the spreadsheet. Open the spreadsheet and do section 5.1 again from step 3. |
| **Extensions** > **Apps Script** opens an error page in a private window too | Your Google Workspace administrator turned off Apps Script | Read section 5.4. |
| **Anyone** is not in **Who has access**, or **Extensions** has no **Apps Script** | Your Google Workspace administrator blocks it | Read section 5.4. |
| Status `401` or `403`, or a Google login page | **Who has access** is not **Anyone** | Select **Deploy** > **Manage deployments** > pencil icon. Set **Who has access** to **Anyone**. |
| The `curl` response is an HTML page with "Script function not found: doPost" | You did not save the script before you deployed it | Save the script. Then do section 5.3. |
| A change to the script has no effect | The Web app URL runs the old version | Do section 5.3. |
| No new rows after a change to the script | You used **New deployment**, and the URL changed | Put the new URL in `log-url:`. Next time, do section 5.3. |

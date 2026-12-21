---
title: Benchmark results
sort: 150
section-id: guides
keywords: benchmark, performance, requests per second, latency, p99, runtime
description: Every benchmark run since Velox 2.4 — throughput and latency by version, runtime, OS and scenario
language: en
---

# Benchmark results

The Velox CI runs the full benchmark suite on every release: 8 scenarios, 4 runtimes, 4 operating systems and 3 concurrency levels, twice each. The table below holds **every run since 2.4.0**, loaded from one CSV file, `assets/data/benchmarks.csv` (about 5,400 rows).

The table loads the file in the browser. Nothing is pre-rendered.

- **Filter.** Pick a column in the dropdown, or keep "All columns", and type. Try `Bun`, `arm64` or `3.1.0`.
- **Sort.** Click a column header: ascending, descending, then file order. Number columns sort as numbers.
- **Page.** 25 rows per page, with First, Previous, Next, Last and Go to page.
- **Shrink / Maximise.** The table starts full-width (`view: full-width`). Shrink it to the text column, or give it the full window.
- **Download.** Get the CSV to load it in a spreadsheet.

On a phone, tap a row to see all its fields.

```mdcms table
source: assets/data/benchmarks.csv
title: All runs
rows: 25
filter: select Version; Runtime; OS; Scenario; Route
columns: Date; Version; Runtime; OS; Scenario; Route; Concurrency=Conn.; Requests/s; p50 ms; p99 ms; Errors
download: yes
view: full-width
row-detail: table
```

## How to read it

| Column | Meaning |
|---|---|
| Conn. | Open connections held by the load generator (`autocannon -c`). |
| Requests/s | Mean throughput over a 30-second run, after a 10-second warm-up. |
| p50 ms, p99 ms | Median and 99th-percentile response time. |
| Errors | Non-2xx responses and socket errors. Anything above 0 is investigated before release. |

The `Run` column is in the CSV but hidden here: `columns:` lists the columns to show, in order, and can rename them.

```mdcms callout-info
title: Numbers are illustrative
This is a sample site. The data is generated, not measured.
```

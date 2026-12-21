---
title: Code and images
sort: 140
section-id: new
description: Copy buttons on code blocks, syntax colours loaded on demand, and centred images.
keywords: code, copy button, highlight.js, images, centred, lazy loading
---

# Code and images

## A copy button on every code block

Every fenced code block has a copy button in its top-right corner. Click it: the icon changes to a tick for a moment, and the code is on your clipboard.

```bash
mdcms register docs ~/sites/docs
mdcms build docs
python3 -m http.server 8800
```

```python
from pathlib import Path

for page in sorted(Path("pages").glob("*.md")):
    print(page.stem)
```

To remove the buttons from a site, set `code-copy: no` in `config.yml`.

## Syntax colours load when they are needed

The renderer loads highlight.js only when a page has a code block with a language. The search library (Fuse.js) loads on the first search, and the CSV parser (PapaParse) on the first table. The search index (`search.json`) loads after the page is shown. A page without code, tables or search shows sooner.

## Images

An image on a line of its own is centred:

![How MD-CMS works: Markdown files go into index.html, which renders the site in the browser](assets/images/how-it-works.svg)

An image inside a sentence stays where it is in the text, like this small icon ![](assets/images/favicon.png) here. Images never grow wider than the text column.

```markdown
![How MD-CMS works](assets/images/how-it-works.svg)

An image inside a sentence, like this ![](assets/images/favicon.png), stays inline.
```

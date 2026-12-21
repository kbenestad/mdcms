---
title: Språk
sort: 110
section-id: new
description: Automatisk språkvalg, avgrensede kategorier og daterte sideversjoner.
---

# Språk

Du ser den norske versjonen. Kom du hit uten å velge *Norsk*? Da er nettleseren din satt til norsk, og `categories-autoselect: yes` valgte språket for deg.

```yaml
categories-autoselect: yes
categories:
  - code: nb
    name: Norsk
    lang: [nb, "no", nn]
```

Rekkefølgen er:

1. `?cat=` i adressen.
2. Språket du sist valgte i velgeren.
3. Det første nettleserspråket som passer med en `lang:`.
4. `default-category`.

Den engelske versjonen av siden forklarer også avgrensede kategorier (`section-id:`) og daterte sideversjoner (`categories-dates`).

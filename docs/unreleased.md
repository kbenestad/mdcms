# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## Theme library

- **Font review.** Body text in 144 themes moves from weight 300 to 400, so it no longer looks faint. Anglican themes set body text in EB Garamond (Cormorant Garamond stays for headings). Children's themes use Andika, a font made for beginning readers. `term-teletype` uses Courier Prime, `lcd-ticker` body text uses IBM Plex Mono, and the two Red Hat themes use Red Hat Text for body. The five themes that loaded fonts from Google Fonts now load the same fonts from Bunny Fonts, so no theme in the library contacts Google. `map-osm` uses Noto Sans (the OpenStreetMap map font), `map-nyc-subway` uses Inter (closest open match to Helvetica), and `med-wellness` uses the softer Source Sans 3. Flag, airline and institution themes take an identity font where an open one matches: Canada (Lato/Noto Sans, as Canada.ca), China (Noto Sans/Serif SC), South Korea (Noto Sans KR/Nanum Myeongjo), Thailand (Sarabun), Italy and ITA (Titillium Web), Norway (Inter, as Designsystemet), UN (Roboto), US (Source Sans 3/Merriweather, as USWDS), EU (Arimo/EB Garamond), UK (Arimo), Gulf airlines (Cairo/Amiri, Tajawal, Almarai), BA (Caslon headings).

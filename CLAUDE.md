# landolakeslocal.com: working notes

Static site. Everything under `Published/` deploys to landolakeslocal.com through Netlify when `main` is pushed to GitHub.

## Before publishing any new or changed page: compliance check (required)

Jennifer Rose is a Florida real estate licensee with **Real Broker, LLC**. Florida rule 61J2-10.025 requires the licensed brokerage name in all real estate advertising. For websites, the name must sit next to, or just above or below, the contact info. Treat every page on this site as advertising, because the menu links to "Jennifer Rose, Realtor."

Check every new or edited page for these:

- [ ] **Brokerage name on the page.** "Real Broker, LLC" appears in the footer **and** next to any contact info on the page (email, phone, contact form, "Questions?" lines).
  Standard line: `Jennifer Rose, Realtor&reg; &middot; Real Broker, LLC &middot; Licensed in FL &amp; CO`
- [ ] **Name as registered.** Wherever she is named as a Realtor, her last name must match her FREC registration ("Rose"). Use "Jennifer Rose" to stay consistent with the rest of the site.
- [ ] **No misleading claims.** No guarantees or unverifiable "best/#1" claims about her services, and nothing presented as official county or HOA information unless it is.
- [ ] **Fair housing.** Neighborhood, school and community content describes amenities and facts, never who "should" live somewhere. No wording about protected classes (race, religion, familial status, disability, etc.).
- [ ] **Privacy on community features.** Never publish submitters' names or emails (lights map, directory forms). Only approved, public-facing fields go live.
- [ ] **Realtor® mark.** "Realtor" refers to her as a member. Use "Realtor&reg;" in the brokerage line.

If unsure whether something counts as advertising, include the brokerage line anyway. It costs nothing.

## Other conventions

- Brand: navy / pink / teal / black palette; Playfair Display + DM Sans.
- She is presented as a "Land O' Lakes neighbor."
- Holiday Lights Map: see `apps-script/README-holiday-lights-map.md`.

## News index, homepage "Latest" and sitemap (generated)

- Every article (weekly posts, guides, neighborhood pages, spotlights) gets an entry in `Published/data/posts.json` (url, title, date, section, summary).
- After adding or changing an entry, or adding any new page, run `python3 scripts/build_site_indexes.py`. It rebuilds `Published/news/index.html`, the cards between the `LATEST` markers on the homepage, and `Published/sitemap.xml`. Don't hand-edit those generated parts.
- New pages get the standard nav (News, Pasco Growth, Directory, Guides, Schools, Realtor button), a canonical URL, Open Graph tags and schema.org JSON-LD.

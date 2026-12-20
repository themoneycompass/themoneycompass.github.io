# Money Compass

Free money lessons, quizzes and calculators: budgeting, saving, interest, credit and the economy in plain words.

- Lessons live in `lessons.json` (each has level, order, date, body blocks p / h / ul / ol / tip / ex, a quiz and sources).
- Site settings (name, address, contact email, AdSense client id) live in `site.json`.
- Run `python3 build.py` after any change to rebuild every page, the sitemap and robots.txt.

Live at https://themoneycompass.github.io

Earlier sites in this repository (AutoMécano, Mind & Psychology) remain in the git history.
- `python3 tools/make_pin.py <slug>` makes the Pinterest image for a lesson (assets/pins/<slug>.jpg) and sets its "pin" field; `feed.xml` (RSS) lists the newest lessons with their pin images.
- Newsletter: the signup box posts to the Make webhook set in `site.json` (`newsletter_webhook`). Make stores subscribers in the Google Sheet "Money Compass - Newsletter subscribers", sends a welcome email, and every evening emails the day's new lessons (read from `feed.xml`).

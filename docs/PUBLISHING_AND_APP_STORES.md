# Publishing Jobwise: web, Android, iPhone

Prices and store rules change. Check each store's current requirements before you pay or submit.

## 1. Publish the website (do this first)
1. Buy a domain (for example `jobwise.com.ng`) from any registrar.
2. Rent a small Ubuntu server (VPS) and note its IP address.
3. At the registrar, add an **A record** pointing your domain (or `www`/`jobs`) to the server IP.
4. On the server install Docker, then:
   ```
   git clone https://github.com/YOURNAME/jobwise.git && cd jobwise
   cp .env.example .env && nano .env
   ```
   Fill in `SECRET_KEY`, `DOMAIN`, `ADMIN_EMAIL`, `SMTP_*`, `FLW_*`, `BANK_*`.
5. `docker compose up -d --build`. HTTPS is issued automatically.
6. Add the webhook URL in Flutterwave: `https://YOURDOMAIN/webhooks/flutterwave`.
7. Register, confirm your email, turn on two-factor login, and make a small test payment in each currency.

Full detail: `docs/GITHUB_VSCODE_GUIDE.md`, Part 4.

## 2. The app, the quick way (works today)
Open the live site on a phone and choose **Add to Home Screen** (Chrome on Android, Share menu in Safari on iPhone). Jobwise then opens full-screen with its own icon. No store, no fees, and payments keep working as they do on the website.

## 3. Users download their own data
Profile and settings, then **Download my data (JSON)**. The file contains their profile, CV, jobs, letters, interviews, follow-ups and payment records. It never includes password hashes or two-factor secrets. The same page has **Delete my account**.

## 4. Google Play (Android)
**Costs and account.** One-time registration fee (about $25). Choose an **organization account** for Interfig Resource Global Ltd: it needs a D-U-N-S number (free from Dun & Bradstreet, can take days to weeks) and a verified website. A personal account created after 13 Nov 2023 must first run a **closed test with at least 12 testers for 14 continuous days** before production access.

**Make the Android app (a Trusted Web Activity wraps your website).**
1. Go to pwabuilder.com, enter your live site URL, and choose **Package for stores > Android**.
2. Set a package name such as `ng.com.interfig.jobwise`, app name Jobwise, and let it create a signing key. **Back up the key file and its passwords. If you lose them you cannot update the app.**
3. Download the package. You will get an `.aab` file.
4. In Play Console: **Setup > App signing**, copy the **SHA-256 fingerprint** (Google's app signing key). Also keep your own upload-key fingerprint.
5. In the server `.env` set `ANDROID_PACKAGE=ng.com.interfig.jobwise` and `ANDROID_SHA256=` both fingerprints separated by a comma. Redeploy.
6. Check `https://YOURDOMAIN/.well-known/assetlinks.json` shows your package and fingerprints. Without this, the app shows a browser address bar.
7. Create the app in Play Console and upload the `.aab` to a closed test (or production for organization accounts).
8. Complete the store listing: short and full description, 512x512 icon, 1024x500 feature graphic, at least 2 phone screenshots, your **Privacy Policy URL** (`/privacy`), the **Data safety** form, content rating, and target audience (18+).
9. Submit for review. Reviews often take a few days.

## 5. Apple App Store (iPhone)
**Costs and account.** Apple Developer Program, about $99 a year. Enrolling as an organization needs a D-U-N-S number and someone with legal authority for Interfig. You also need a **Mac with Xcode** to build and upload.

**Make the iPhone app.**
1. Wrap the site with **Capacitor** (capacitorjs.com) or use PWABuilder's iOS package. Build in Xcode on the Mac.
2. Beware **Guideline 4.2 (minimum functionality)**. Apple often rejects apps that are only a website in a frame. Add real app features (for example push notifications for interview reminders, a native sign-in screen) and explain them in the review notes.
3. Use **TestFlight** to test on real phones.
4. In App Store Connect create the listing: description, screenshots for required iPhone sizes, privacy policy URL, **App Privacy** answers, age rating, and a demo login for the reviewer.
5. Apple requires apps that create accounts to offer **in-app account deletion**. Jobwise already has it.
6. Submit for review.

## 6. Important: payments inside store apps
Both stores require their own billing for digital subscriptions sold inside an app:
- **Apple:** subscriptions that unlock features in the app must use Apple In-App Purchase. Links or buttons to outside payment (such as Flutterwave) are only permitted on the US storefront. Elsewhere they can get the app rejected, and Apple has rejected apps over account-registration links that lead to outside payment.
- **Google:** apps distributed on Google Play must use Google Play Billing for digital goods and subscriptions, with limited regional exceptions.
- Both take a commission on in-app sales (often 15% for small developers, higher otherwise. Check current terms).

**What this means for you.**
- **Website and home-screen app:** keep Flutterwave and bank transfer exactly as built. No store commission.
- **Store apps:** the app needs In-App Purchase / Play Billing added, and the server must verify those purchases and activate the plan. This is a separate piece of work (a service such as RevenueCat can simplify it). Until then, release the store apps as free-plan-only and remove the Plan and payment screens inside them, or delay the store launch.
Ask the stores' review teams or a specialist if unsure, because rejections here are common.

## 7. Suggested order
1. Launch the website and test payments with a few real users.
2. Promote **Add to Home Screen** to users.
3. Open the Google Play organization account (start the D-U-N-S request now).
4. Add store billing, then submit Android, then iPhone.

## 8. Pricing
Dollar prices are the source: Free, **Pro $4 a month**, Premium $10 a month. Naira prices are worked out as dollars x `NGN_PER_USD` in `.env` (default 1500), so Pro is **6,000 naira** and Premium **15,000 naira**, and both always stay equivalent. Annual billing is 10 months' price (Pro: 60,000 naira or $40). The free plan includes 7 drafted letters a month.
The market rate was roughly 1,330 to 1,400 naira per dollar in late 2026. Using 1500 leaves a cushion for rate swings and payment fees. Change `NGN_PER_USD` any time the market moves, then restart the app.

## 9. Collecting feedback and complaints
The live app has a public **/feedback** page (no account needed) linked in every footer. Messages are saved, emailed to `ADMIN_EMAIL`, and listed for you under **Feedback** when you are signed in as admin, where you can mark each one handled.

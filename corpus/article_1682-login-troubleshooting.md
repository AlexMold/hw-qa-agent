---
url: https://help.taxdome.com/article/1682-login-troubleshooting
category: Reference & support
title: Login troubleshooting
---

# Login troubleshooting

This guide helps you resolve common sign-in and account access issues across TaxDome’s web, mobile and desktop apps, plus your Stripe dashboard.

## Quick reference

| What you’re seeing | Go to |
| You don’t remember your password | Forgotten password |
| The password reset email doesn’t arrive | Password reset email doesn’t arrive |
| You’re locked out after too many sign-in attempts | Locked out after too many attempts |
| The email verification code doesn’t arrive | Email code doesn’t arrive |
| TaxDome doesn’t accept your authenticator app code | Authenticator app code doesn’t work |
| You can’t access your email or phone anymore | Lost access to email or phone |
| Multiple sessions in progress pop-up | Multiple sessions in progress |

## Password issues

### Forgotten password

Tip

 If your firm is part of the Beta program, you can log in with a login link (Beta) instead of resetting your password.

To reset your password:

- On the login page, click Forgot password?, or open the password reset page directly. Enter your email address, then click Get reset link.

- Open the email from TaxDome and click Reset password. The link works for 24 hours. If it has expired, click it anyway: a new tab opens where you can request a new one.

- Enter a new password twice, then click Set new password. The password must meet the password requirements.

TaxDome updates your password and opens your account. If you use authenticator app 2FA, enter the code from your app first.

### Password reset email doesn’t arrive

- Check that you entered your email address correctly, with no missing letters or typos.
- Check your spam folder.
- Add security@taxdome.com to your contacts or safe senders, then request the reset link again.
- If the email still doesn’t arrive, your address may be on TaxDome’s suppression list. Contact support to request removal.

### Locked out after too many attempts

After 10 unsuccessful sign-in attempts, your account is locked for 30 minutes.

Fix: Wait 30 minutes, then sign in again. You can also contact support, but this may not restore access sooner.

## Verification code issues

### Email code doesn’t arrive

- Check your spam folder.
- Wait up to 10 minutes for delivery.
- Click Resend code (available every minute). A new code cancels all codes sent before it.
- Try SMS backup if you’ve set it up.
- If you received the code but see a generic error when you enter it, try an incognito or private browsing window. This rules out browser extensions or cached session data as the cause.
- If none of the above help, your address may be on TaxDome’s suppression list. Contact support to request removal.

Note

 After a certain number of incorrect code entries, you’ll need to request a new code. If you request a certain number of codes without successfully logging in with any of them, your account is temporarily locked. When one method’s limits are exhausted, you’re offered another available method. If limits for both email and SMS are exceeded, contact your firm owner or admin, or click Contact us.

### Authenticator app code doesn’t work

The code in the app changes every 30 seconds, and codes rely on Universal Time (UTC). If your device’s clock is out of sync, codes may not work.

- Wait for a new code and try again.
- Check your device’s Date & time settings and make sure Set time automatically is turned on.

- If you see a generic error rather than an invalid code message, try a private or incognito browser window. This rules out browser extensions or cached session data as the cause.
- If the issue persists, contact your firm owner or admin. Firm owners can contact TaxDome Support.

### Verification prompt doesn’t appear

If you selected Remember this device for 30 days or Don’t ask for 30 days when logging in, your browser saved a token that skips the verification prompt on that device. This applies to both email verification and authenticator app 2FA.

Fix: Clear your browser’s cookies and cached data for the TaxDome site, then log in as usual.

### Authenticator app on a new phone

If you use an authenticator app, transfer your account to your new device.

On the old device:

- Open Google Authenticator (instructions vary for other apps).
- Tap the three horizontal lines in the upper-left corner.
- Select Transfer accounts.
- Tap Export accounts.
- Choose the TaxDome account and tap Next.
- A QR code appears on screen.

On the new device:

- Install Google Authenticator.
- Open the app and tap Get Started.
- Select Import existing accounts.
- Scan the QR code from your old device.

Note

If your authenticator app doesn’t offer a transfer or export option, you can’t migrate the existing code. Team members and clients: Ask your firm owner or admin to reset your two-factor authentication, then set up the app again on your new device. Firm owners: Submit a 2FA reset request instead.

### Lost access to email or phone

Firm owners: Submit a 2FA reset request. TaxDome support will verify your identity and help restore access to your account.

Team members and clients: Contact your firm owner or admin. They can help you regain access depending on your situation:

- If you know your password but can’t receive the email verification code, your firm owner or admin can grant you a one-time bypass. This allows you to sign in once without entering the code. After signing in, set up SMS backup for future emergencies.
- If you’ve forgotten your password and can’t access your email, your firm owner or admin needs to manually reset your password and update your email address.
- If you use authenticator app 2FA and no longer have access to it, your firm owner or admin needs to reset the 2FA for your account. You can then sign in and set it up again.

## Session and app issues

### Multiple sessions in progress

Coming soon!

 A session per user limitation is being gradually rolled out to all users. Once it’s enabled for your account, each user will be limited to one active web session and two active desktop sessions at a time—logging in beyond these limits will pause your previous session, which you can resume at any time.

TaxDome tracks login sessions as a security measure and shows your active sessions so you can monitor access. This pop-up appears when you have multiple active sessions, which can happen if a previous session didn’t close properly or if you’re logging in from a different browser or device.

Fix: Review the sessions in the pop-up, including the IP addresses and devices shown. If you recognize all of them, select one and click Sign out of selected session to continue logging in. If you see a session you don’t recognize, contact support to review your account access.

Note

 You can open as many tabs as you need within a single browser session. The limit applies only to separate browser sessions.

### Mobile app login fails

The app version may be outdated, or its cached data may be corrupted.

Fix: Open the App Store or Google Play and find the TaxDome app. If an update is available, install it. If the app is up to date, delete it from your device and install it again.

### Windows app login fails

If your firm set up a custom domain for its portal, you may have entered it instead of the original portal name.

Fix: When logging in to the Windows app, enter the firm’s TaxDome URL you chose during registration, not the custom domain.

## Portal address issues

### Login page won’t load

If your firm uses a custom or white-labeled portal domain, that domain can stop resolving if your registrar no longer confirms the CNAME record as valid. When that happens, TaxDome removes the custom domain on its side, so the address stops working even though TaxDome’s default portal address still works.

- Sign in at your firm’s default TaxDome address (yourfirm.taxdome.com) instead of the custom domain.
- If the default address loads, check whether your CNAME is valid and contact your registrar to fix it.

### Security warning with “ www.”

TaxDome issues security certificates for firmname.taxdome.com, but these certificates don’t cover www.firmname.taxdome.com due to how security certificates work on the web. This isn’t TaxDome-specific—other sites show the same error when you add “ www.” before a subdomain (for example, https://domain.wordpress.com loads, but https://www.domain.wordpress.com returns an SSL error).

Fix: Type your portal URL without “ www.”: your firm’s name followed by.taxdome.com. Using “ www.” in URLs is largely obsolete, and some sites don’t work with it at all (try https://www.finance.google.com or https://www.m.facebook.com ).

## Stripe dashboard sign-in

Your Stripe dashboard uses separate sign-in credentials from your TaxDome account, so TaxDome password resets and 2FA settings don’t apply here.

### Lost access to your registered email

If a firm loses access to the email address registered with TaxDome Payments—for example, if it was entered with a typo and the mailbox doesn’t exist—request an email update directly from Stripe:

- Sign out of Stripe entirely, or open an incognito window.
- Go to Stripe’s contact page.
- Click I can’t sign in, then select Can’t log in / lost backup code.

- Hover over Recover account until the thumbs up/down icons appear, then click the thumbs down icon.
- Click Contact support agent, select Other, then Send us an email 24h.
- In the Your email address field, enter the new, correct email.
- In the message body, include: The email address the account is registered with. Your Stripe account ID, if possible (found in Settings > Business > Account details, starting with acct_). This exact message: “The registered login email has a typo and the mailbox does not exist. Requesting the Account Lockout email update process with PII verification.”

Note

 PII (personally identifiable information) is data that can identify a specific individual—such as a name, date of birth, or Social Security number. Stripe requests it here to confirm you’re the account owner before changing the registered email. Find out more on Stripe’s handling of personal information.

Once Stripe receives your request, they start PII verification to complete the email change.

### Lost access to your phone number

Stripe sends a verification code to your phone number each time you sign in.

Fix: On the verification screen, click I no longer have access to this phone number and follow the prompts to verify with your email instead.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

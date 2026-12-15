---
url: https://help.taxdome.com/article/ach-bank-account-verification
category: Run your firm
title: Instant ACH bank verification
---

# Instant ACH bank verification

Clients can pay by bank the same day they add their account, usually by signing in to their bank. Bank details can also be entered manually, by the client or by your team, for example to turn a client’s check into an ACH payment. For details clients enter themselves, you decide whether they pay right away or verify with microdeposits first.

## Link a bank by signing in

When a client pays an invoice by ACH, they search for their bank, sign in to it and pick an account (Stripe Financial Connections). The account is verified on the spot, and the client can pay right away. This is the default, and it’s included with TaxDome Payments. Most US banks and credit unions support signing in this way.

## Pay right away without microdeposits

When a client enters their account and routing numbers manually, for example because their bank can’t be linked by signing in, you can let them pay right away without microdeposit verification. To turn this on:

- Go to Settings > Integrations and open the Payments tab.
- In the Manual bank account entry section, select Allow clients to add bank accounts without verification.

- Click Save.

Note

 This setting is available to the firm owner and admins.

When it’s on, clients who enter bank details in the client portal or mobile app can pay immediately. Each change to this setting is recorded in the Activity feed.

Important

 By turning this on, your firm is responsible and liable for returned payments, disputes and losses from incorrect or fraudulent account details.

## Microdeposit verification

If a client enters bank details manually and your firm hasn’t turned on the setting above, Stripe verifies that the client owns the account with microdeposits. This happens when the client’s bank isn’t supported for signing in, or when they prefer not to sign in. It works for US bank accounts.

- The client enters their routing number and account number (twice, to confirm).

- Stripe emails the client that verification has started.
- Stripe sends two small deposits to the bank account and a second email with a verification link. Both arrive within 1–2 business days. The deposits stay in the client’s account.
- The client clicks the link and enters the two amounts shown on their bank statement.

The client has 10 days to finish. If the link expires, they add the bank account again. After 3 failed attempts, the account is locked, and the client adds it again.

Note

 When a client signs a proposal or recurring invoice with bank details entered manually, automatic payments are charged once the account is verified. No payment attempts appear in Stripe while verification is pending.

After the client pays, the payment shows Verifying payment until the bank confirms it, usually in about 4 business days. For common problems, see the bank account verification fixes.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

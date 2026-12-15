---
url: https://help.taxdome.com/article/payment-issues-troubleshooting
category: Reference & support
title: Payment issues and troubleshooting
---

# Payment issues and troubleshooting

This guide helps you resolve common payment errors, and troubleshoot processor-specific issues with TaxDome Payments and Stripe.

## Quick reference

| What you’re seeing | Go to |
| Payment stuck in Verifying payment or Incomplete | Payment statuses |
| Payment status doesn’t update | Status doesn’t update |
| Card declined, expired or “insufficient funds” | Card payment errors |
| Client paid by ACH, then the payment failed days later | ACH payment failed after the client paid |
| Microdeposits missing or verification failed | Bank account verification |
| Payment unavailable or Payment method unavailable | Payment unavailable |
| Refund fails with Insufficient balance or Refund not available in TaxDome | Refund errors |
| Payout later than expected | Payout delays |
| Payout smaller than the payments in it | Payout smaller than expected |
| Invoice was paid, then the money was taken back | Payment reversed after payout |

## Payment statuses

Each payment shows where it is:

| Status | What it means |
| Verifying payment | The bank is confirming the payment. For ACH, this takes about 4 business days. The linked invoice shows In progress. |
| Incomplete | The client needs to finish authorizing the payment. |
| Failed | The payment was declined or verification failed. |
| Successful | The payment went through. |

Note

 If a payment stays in Verifying payment or Incomplete for more than 7 days, it may be stuck. Unlink it from the invoice so the client can pay another way.

### Status doesn’t update

- Wait up to 7 days. Updates can take time to reach TaxDome.
- Ask the client to check their email, including spam. They may need to finish card authentication.
- If the payment is still stuck, unlink it from the invoice.

Important

 Before you record an offline payment for an invoice with an ACH payment in Verifying payment, unlink the pending payment first. Otherwise, the client may be charged twice.

## Card payment errors

| Error message | What to do |
| Your card was declined | Ask the client to call the number on the back of the card or pay another way. |
| Your card has insufficient funds | Ask the client to use another card or pay by bank. |
| Your card has expired | Ask the client to save a new card. |
| Your card’s security code is incorrect | Ask the client to re-enter the CVV. |
| An error occurred while processing your card | Ask the client to try again in a few minutes. If it still fails, ask them to contact their card issuer or pay another way. If the error keeps happening, contact support. |

## Bank payment (ACH) issues

The client’s bank takes about 4 business days to confirm an ACH payment, so some problems show up after the client pays. Bank details entered manually may also need microdeposit verification before the first payment.

### ACH payment failed after the client paid

ACH payments can fail up to about 4 business days after the client pays, once the client’s bank reviews them, for example because of insufficient funds or a closed account. The payment status changes to Failed. If someone on your team started the payment, they get an Inbox+ notification and an email. If the client started it, the client gets an email. Ask the client to check with their bank or pay another way.

### Bank account verification

| Issue | What to do |
| The deposits never arrived | Check the account and routing numbers. Deposits take 1–2 business days. |
| Verification link expired | Ask the client to add the bank account again. |
| Amounts entered but verification failed | Amounts must match exactly. After 3 failed attempts, the account is locked. |
| Account locked | Ask the client to add the bank account again. |
| Bank account shows Action required | Ask the client to open Stripe’s verification email and enter the two deposit amounts. |

To let clients pay without microdeposits, turn on manual bank account entry.

## Payment unavailable with your own Stripe account

If you or a client see Payment unavailable or Payment method unavailable with your own Stripe account, disconnect Stripe and connect it again.

## Refund errors

| Error | What to do |
| Insufficient balance | Your balance doesn’t have enough to cover the refund. Add funds in your Stripe dashboard: go to Balances, click Add funds and follow the steps. When the transfer arrives, which can take from a few hours to several business days, try the refund again. |
| Refund not available in TaxDome | The payment was made through a different Stripe connection, for example before you moved to TaxDome Payments. Refund it from that Stripe dashboard. To keep your records right, create an invoice for the refunded amount, then apply the client’s credit to it. This removes the refunded amount from the client’s available credit. |

## Payout issues

A payout sends your payments, minus processing fees, from Stripe to your bank account on a regular schedule. If a payout is late, smaller than you expected or taken back, check the causes below.

### Payout delays

A payout can arrive later than the regular schedule when:

- It’s your first payout: Stripe sends it 7–14 days after your first payment.
- A weekend or US bank holiday falls in between: payouts are sent and deposited on business days only.
- The payment was made by ACH: ACH payments take about 4 business days to clear before they’re paid out.
- Stripe needs more information: Stripe may pause payouts until you respond to the request above the TaxDome Payments card in Settings > Integrations > Payments.
- A refund or dispute left a negative balance: the amount is taken from your incoming payments, and payouts pause until your balance is positive again. If it stays negative, Stripe may debit your bank account.

If none of these apply, contact TaxDome Support.

### Payout smaller than expected

Processing fees are deducted before the payout. Refunds and open disputes are taken out of it too. ACH payments take longer to clear, so they may be in a later payout than card payments from the same day. Open the payout in the payouts list to see every payment in it.

### Payment reversed after payout

If an ACH payment fails, or a client disputes a payment, after it was paid out, the amount is taken from your incoming payments, and payouts pause until your balance is positive again. If it stays negative, Stripe may debit your bank account.

## Contact support

- TaxDome Payments: Contact TaxDome Support. TaxDome handles TaxDome Payments support and escalates to Stripe when needed.
- Your own Stripe account: Contact Stripe Support.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

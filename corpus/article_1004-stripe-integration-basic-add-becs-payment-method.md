---
url: https://help.taxdome.com/article/1004-stripe-integration-basic-add-becs-payment-method
category: Run your firm
title: Add BECS Direct Debit payment method to Stripe
---

# Add BECS Direct Debit payment method to Stripe

TaxDome offers all the standard methods for clients to pay—credit/debit card, electronic check, and even cash (if a client prefers paying in person). Here, we show you how to set up BECS Direct Debit, which allows your clients from Australia to send payments to your Stripe account from TaxDome.

Note

 Payment methods in Stripe are enabled by default for TaxDome Payments users—no additional setup required.

## BECS Direct Debit

Bulk Electronic Clearing System (BECS) Direct Debit clients pay using their bank account details. They must accept a mandate and authorize you to debit their account. The transaction takes up to 3 business days as BECS Direct Debit is a delayed notification payment method. For new users, BECS Direct Debit transactions have a default limit of 1,500 AUD per transaction and 4,500 AUD per week. If you need higher limits, contact Stripe support.

To learn more about Stripe transaction fees for BECS Direct Debit payments, go here.

## Step 1. Add BECS Direct Debit to Stripe

Setting this payment method up begins from the Stripe Dashboard.

Go to the Bank debits section and click Turn on to the far right of the BECS Direct Debit (AU) option.

## Step 2: Set up Stripe on TaxDome

After everything is set on Stripe, make sure of the following on your TaxDome portal:

- You’ve connected your Stripe account to TaxDome. For the instructions, go here.
- Either Bank Debits or Credit Card or Bank Debits payment method is selected in the Payments tab. This can be done only by a firm owner or admin. When you select both, you’ll be able to specify the preferred payment method for each invoice you issue or let the client choose.

## What does the client see?

Once you have enabled BECS Direct Debit payment, your clients will see the AU Direct Debit option in their payment window.

To make a payment, a client needs to enter their bank account details:

- BSB
- Account number
- Email
- Full name After a client clicks Pay, Stripe sends the information to the bank and waits for approval. The payment status remains In progress until it goes through. For more about statuses, go here.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

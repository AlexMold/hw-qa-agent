---
url: https://help.taxdome.com/article/1013-stripe-integration-basic-add-pads-payment-method
category: Run your firm
title: Add PADs payment method to Stripe
---

# Add PADs payment method to Stripe

Pre-authorized debit payments ( PADs ) let clients from Canada pay invoices in TaxDome from their bank accounts. Here’s how to set them up in Stripe.

Note

 Payment methods in Stripe are enabled by default for TaxDome Payments users—no additional setup required.

## PADs

Pre-authorized debit payments (PADs), available for Canadian firms only, allow your clients to pay using their bank account details. They must accept a mandate and authorize you to debit their account.

The transaction takes up to 5 business days as PADs is a delayed notification payment method. Maximum single payment amount: CAD 3,000.

Stripe charges transaction fees for PADs payments.

## Step 1. Add PADs to Stripe

In the Stripe Dashboard, go to the Bank debits section and click Turn on to the far right of Canadian pre-authorized debits.

## Step 2. Set up Stripe on TaxDome

After everything is set on Stripe, make sure of the following in TaxDome:

- You’ve connected your Stripe account to TaxDome
- Bank Debits or Credit Card or Bank Debits is selected as the payment method in the Payments tab

Note

 Only firm owners and admins can change payment methods.

When you select both, you’ll be able to specify the preferred payment method for each invoice you issue or let the client choose.

## Client view

Once you have enabled PADs direct debit payment, your clients will see this option in their payment window.

To make a payment, the client needs to enter their bank account details. After a client clicks Pay, Stripe sends the information to the bank and waits for approval. The payment status remains In progress until it goes through.

## Raise the CAD pre-authorized bank debit limit

Stripe sets this limit. To raise it, log in to your Stripe account and contact Stripe support by email with answers to these questions:

- What limit(s) are you looking for?
- Why do you need this higher limit?
- What is the volume that you expect weekly/monthly?
- Have you used PADs in the past?

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

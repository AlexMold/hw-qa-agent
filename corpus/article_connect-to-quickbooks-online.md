---
url: https://help.taxdome.com/article/connect-to-quickbooks-online
category: Run your firm
title: Set up QuickBooks integration for billing
---

# Set up QuickBooks integration for billing

Set up the QuickBooks integration so payments, invoices and services transfer automatically from TaxDome to QuickBooks Online.

Note

 Only a firm owner can set up or remove the connection.

## Before you start using the integration

Things to remember

- Edit and delete in TaxDome, not in QuickBooks. Changing or deleting a synced invoice or payment directly in QuickBooks causes sync errors in TaxDome.
- Records created in QuickBooks won’t appear in TaxDome automatically. If you need a QuickBooks-originated record in TaxDome, add it manually and copy the invoice number from QuickBooks. To suppress the duplicate-number error, see manually handling sync issues.
- Avoid duplicate payments. If you record a payment in QuickBooks and want to mirror it in TaxDome, clear the QuickBooks sync checkbox when creating the payment in TaxDome.

## Step 1: Connect to QuickBooks Online

To sync TaxDome and QuickBooks:

- Go to Settings > Integrations from the left menu bar and switch to the QuickBooks tab. Choose which accounts to sync and the sync date, then click Connect to QuickBooks.
- Enter your QuickBooks credentials, then click Sign in.
- Click Connect to give TaxDome access to your QuickBooks Online data.

Once the connection is established, you’re redirected to TaxDome and can start configuring settings immediately. Synchronization continues in the background and no longer blocks you from setting things up.

## Step 2: Choose accounts and sync start date

After connecting, you can choose which client accounts to sync to QuickBooks and from which date.

- Go to Settings > Integrations from the left menu bar, then select the QuickBooks tab. You will find three options there: Sync only accounts with invoices or payments (default): only accounts that have invoices or payments are synced. New invoices and payments automatically trigger the sync for their account. Sync all accounts: every TaxDome account is synced, including accounts without invoices or payments. Sync date: only accounts, invoices and payments dated on or after this date are synced.
- Click Save. TaxDome accounts begin syncing with QuickBooks.

If you get an error, see manually handling sync issues.

## Step 3: Configure invoice sync

- Under the Invoice sync section, configure the following:

- Service income account: select the QuickBooks account that new TaxDome services sync to. The default is Uncategorized Income; if that account doesn’t exist in your QuickBooks, line items sync to Sales instead.
- Sync invoice numbers with QuickBooks: when enabled, TaxDome checks the latest invoice number in QuickBooks and continues the sequence when generating new invoices. Edited invoice numbers automatically update in QuickBooks.
- Sync manually created payments with QuickBooks by default: when disabled, manually created payments stay in TaxDome only, preventing duplicate entries if you’ve already recorded them in QuickBooks. You can override this per payment when creating it, or sync and unsync payments manually afterward.
- Sync scheduled invoices: when enabled, scheduled invoices sync to QuickBooks before their issue date is reached.

- Click Save.

## Step 4: Configure payment sync

By default, synced payments appear in QuickBooks in the Undeposited Funds account. To deposit online and manually created payments to separate accounts:

- In the Payment sync section, under Deposit accounts, toggle on Define “Deposit to” account for payments.
- Select an account from the Online payments dropdown—this applies to payments made through a connected payment provider, such as Stripe or TaxDome Payments.

- Select an account from the Manually created payments dropdown—this applies to cash, check and other manually entered payments.
- Click Save.

The Online payments dropdown only accepts Bank accounts, including subaccounts. The Manually created payments dropdown accepts Bank, Undeposited Funds and Other Current Asset accounts, including their subaccounts. Choosing the same account for both selectors triggers a warning that recommends using separate accounts for easier reconciliation—you can still save with matching accounts.

Note

 If you have payment technology fee enabled, the same toggle also reveals Technology fee (income), letting you sync the fee to QuickBooks as income. See Reconcile TaxDome Payments in QuickBooks Online for full setup steps.

## Step 5: Test the sync

Once your TaxDome and QuickBooks accounts are synced, the data for payments and invoices is automatically transferred to QuickBooks. You may choose not to sync some or all payments.

To verify that the integration is working:

- Go to Invoices from the left menu bar and find the invoice or payment you want to see.
- For invoices with the Synced status, click the status link. For invoices with the Not synced status, click the three dots and select Sync invoice to QuickBooks. Once the status changes to Synced, click the status link.
- This opens the invoice in QuickBooks. Compare the invoice amount, number, client, and listed services in TaxDome and QuickBooks to confirm the sync is successful.

If anything doesn’t match or the invoice fails to sync, see manually handling sync issues.

## Disconnect from QuickBooks

To disable syncing with QuickBooks entirely, go to Settings > Integrations from the left menu bar, select the QuickBooks tab, then click the three dots on the QuickBooks connection card and select Disconnect.

Note

 Disconnecting your firm from QuickBooks will be reflected on the Activity feed page.

## Reconnect to another account

Once you disconnect from your initial QuickBooks Online account, you may reconnect to the same exact account.

Reconnecting to another account may cause issues.

Warning

 Connecting to a different account cannot be reversed. All clients, invoices and payments will be resynced with the new account. If you decide to reconnect your initial QuickBooks account after you’ve connected a different account, you will likely have duplicate entries for clients, invoices and payments.

## Reference: Sync behavior

| Behavior | Details |
| Service sync is one-way | Changes to a service in TaxDome sync to QuickBooks. Changes made directly in QuickBooks do not update the service in TaxDome. |
| Payment sync is one-way | Payments recorded in TaxDome sync to QuickBooks. Payments recorded only in QuickBooks, such as a check, don’t appear in TaxDome, so the invoice stays unpaid there. Record them as offline payments in TaxDome instead. |
| Unsyncing an account unsyncs all its invoices | There is no per-invoice opt-out. |
| Transaction fees are recorded separately | Payment provider processing fees are calculated when the client pays and can be recorded in QuickBooks as an expense. The payment technology fee, if used, is unrelated to that setting and can be synced separately as income. Each service on an invoice is itemized identically in QuickBooks. |
| Refunds return to the original payment account | If a payment was deposited to a specific bank or asset account in QuickBooks, a refund issued through TaxDome goes back to that same account. |
| Account names must match for automatic linking | TaxDome auto-links a client account to a QuickBooks customer when their display names are identical. If they differ, edit the name or link the accounts manually. |

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

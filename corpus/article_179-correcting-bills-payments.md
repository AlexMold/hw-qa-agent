---
url: https://help.taxdome.com/article/179-correcting-bills-payments
category: Work with clients
title: Correct unpaid invoices
---

# Correct unpaid invoices

Invoicing mistakes happen. This article shows how to fix them in unpaid invoices. To modify a paid or partially paid invoice, follow a different process.

## Modify invoice before it’s paid

If you find that an invoice is incorrect before it has the Paid, Partially paid or In progress status (for example, an invoice issued for $100 should, in fact, have been $150), it isn’t too late to fix it. You can either edit the invoice or delete it and issue a new invoice.

To modify the amount of an invoice:

- Go to the Invoices tab in the client’s profile.
- Invoices that haven’t yet been paid have the Unpaid status. Click on the three-dots icon to the right of the unpaid invoice, then choose Edit from the drop-down menu.
- Correct the amount, then click Submit.

## Delete invoice before it’s paid

Another way to correct an invoice that hasn’t yet been paid is to delete it altogether and issue a new one:

- Go to the Invoices tab in the client’s profile.
- Invoices that haven’t yet been paid have the Unpaid status. Click on the three-dots icon to the right of the unpaid invoice, then choose Delete from the pull-down menu.
- Click Delete in the Delete Confirmation pop-up, then issue a new invoice.

## Manually mark an invoice as paid

If you’ve issued an invoice from TaxDome but received payment via other means (cash or a mailed check, for example), you can mark it as paid in the following ways.

For invoices with a balance greater than $0:

- Add an offline payment for your client in the amount of the invoice: Click New at the top, select Offline payment, then enter the amount of the payment.
- Make sure the payments used for revenue calculations option is selected, then indicate the source (cash, check, or credit card).
- Add a description outlining what the payment is for.
- You will see the unpaid invoices for the selected client on the right. Select the invoice the payment covers.
- Click Submit. The invoice will be marked as paid.

For invoices with a $0 amount:

You cannot create an offline payment for $0 invoices (the system requires offline payments to be greater than $0). Instead, to mark a $0 invoice as paid:

- Go to the client account’s Invoices tab.
- Locate the invoice and click the three-dot menu to the far right.
- Select Pay invoice.
- Click Pay.

Note

 If you prefer to remove an unpaid $0 invoice rather than mark it as paid, you can delete it.

## Correct unpaid recurring invoices

When your clients ask you to change the next payment date or ask you to add one more service, you can edit a specific scheduled invoice without affecting the other ones.

To do so, click on the three dots to the right of the invoice you want to change in the Payment schedule section, then select Edit.

See editing recurring invoices for the full range of options.

## Unlink stuck payments from invoices

Note

 Currently, this works only for fully paid invoices. The opportunity to unlink partial payments is coming soon.

If your client has paid the invoice successfully, but the payment hasn’t moved to the Paid status, this may happen due to one of the following reasons:

- The client canceled the payment made with a credit card through their bank
- The ACH payment failed several weeks after being initiated (this is possible within the ACH system)
- The payment required additional actions from the client to reach the Paid status (e.g. 3DS authentication), but these actions were not completed.

Note

 A card payment that was declined after authorization can also leave an invoice stuck in In progress status. The unlink process below applies in this case as well.

Since such payments are stuck in the Incomplete or Verifying payment status, they block invoices in the In progress status, and neither you nor your clients can pay them again.

An ACH payment normally stays in Verifying payment for 3–7 business days while the bank processes it, so unlink a payment only if it has been in Verifying payment or Incomplete for more than 7 days. If clients paying by ACH are waiting for a document locked to the invoice, you can unlock it as soon as they submit the payment instead.

To avoid this issue, you can unlink such payments from invoices:

- Go to Billing > Payments and open the payment in Incomplete or Verifying payment status.
- Expand the Invoices that payment covers section and select an invoice to unlink. Click the Unlink invoice icon to the far right.
- Click Unlink.

After that, the invoice will be moved to the Unpaid status. If email notifications are enabled for the invoice, the client will receive an email prompting them to pay it.

Note

 If the processor (e.g., Stripe) shows the payment as succeeded but the invoice stays in In progress for more than 7 days with no Unlink invoice option available, contact TaxDome support for help resolving it.

If the unlinked payment succeeds later (which can happen, for example, in the case of the ACH payments), funds will be credited to the client’s account. This means your clients don’t lose anything they’ve paid—they’ll be able to use this credit to pay invoices, or you can use them to charge their invoice directly.

Note

 If the invoice has been partially paid with the client’s credit, credit will return to the client’s balance.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

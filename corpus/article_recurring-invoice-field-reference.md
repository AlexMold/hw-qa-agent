---
url: https://help.taxdome.com/article/recurring-invoice-field-reference
category: Reference & support
title: Recurring invoice field reference
---

# Recurring invoice field reference

This article describes the fields available when creating or editing a recurring invoice.

## General

| Field | Description |
| a. Account name | Select the account where the invoice will be sent. |
| b. Invoice template | Select one of the recurring invoice templates you’ve created. Templates are useful for invoices you send on a regular basis. |
| c. Name | Name of the recurring invoice (e.g., Bookkeeping 2023 or Financial Planning 2024). The client sees it only for recurring invoices with payment authorization. |
| d. Team member | Team member responsible for receiving payments. By default, the person creating the invoice. |
| e. Description | Outline of what is included in the invoice. Supports account shortcodes based on custom fields and date shortcodes. |
| f. Payment method | How clients pay invoices—bank debit, debit card, credit card, or any combination. |

## Recurrence setting

| Field | Description |
| a. Start | When the recurrence starts—on acceptance (for payment-authorization invoices only) or on a specific date. |
| b. First invoice date | Date the first invoice is sent. Available when Start is set to a specific date. |
| c. Number of payments | How many invoices to send. Must be a fixed number between 1 and 200. Open-ended or indefinite recurring invoices aren’t supported. |
| d. Frequency | Time interval between invoices—select from the list (e.g., monthly or yearly) or set a custom interval. For monthly recurrences starting on the 29th, 30th, or 31st, the invoice is sent on the last day of months without that date. |

You can review and edit the recurrence settings anytime by opening the invoice from the Recurring invoices list.

Examples of different schedule settings:

| Frequency | Number of payments | Occurrences |
| Daily | 5 | First time: Jan-1-2024 Second time: Jan-2-2024 And daily until Jan-5-2024 |
| Weekly (every Friday) | 8 | First time: Jan-1-2024 Second time: Jan-8-2024 And once every week until Feb-19-2024 |
| Monthly (once a month) | 12 | First time: Jan-1-2024 Second time: Feb-1-2024 And once a month until Dec-1-2024 |
| Every 3 month | 4 | First time: Jan-1-2024 Second time: Apr-1-2024 And once every three months until Dec-1-2024 |
| Every 6 month | 2 | First time: Jan-1-2024 Second time: Jul-1-2024 |
| Yearly (once a year) | 5 | First time: Jan-1-2024 Second time: Jan-1-2025 And once every year until Jan-1-2028 |
| Custom (every second Monday) | 4 | First time: Jan-1-2024 Second time: Jan-15-2024 And once every second Monday until Feb-12-2024 |

### Custom schedules

Custom schedules let you tweak recurring invoice schedules further—for example, the 25th every 4 months, bi-monthly, every second Tuesday. To set up a custom recurrence, select Custom in the Frequency dropdown.

Start, First invoice date, and Number of payments behave as described above. Selecting Custom adds two more fields:

| Field | Description |
| a. Issue invoice every | Number of time periods between each invoice. For monthly recurrences starting on the 29th, 30th, or 31st, the invoice is sent on the last day of months without that date. |
| b. Frequency | Time period used for the recurrence—days, weeks, months. |

You’ll also see the expiration date—the date when the last invoice should be paid according to the schedule.

## QuickBooks settings

Note

 The QuickBooks settings section is displayed only if location and class tracking are enabled in QuickBooks. To enable, go to Account and Settings > Advanced > Categories in QuickBooks and turn on tracking locations and/or classes.

| Field | Description |
| QuickBooks class | Class sent to QuickBooks. Not visible to clients. |
| QuickBooks location | Location sent to QuickBooks. Not visible to clients. |

## Automatic invoice payment and additional settings

| Toggle | Description |
| a. Automatic invoice payment | Toggle on so that after the client accepts the recurring invoice terms, invoices are issued according to the schedule and the client’s card or bank account is charged automatically. With it off, invoices are issued and sent to the client according to the schedule, but the client pays each one manually. |
| b. Email invoice to client | Displayed only when Automatic invoice payment is on. Custom message that replaces the default email system notification text sent with the invoice. The message isn’t accessible after sending—to reuse, add it to the invoice template. Supports account shortcodes based on custom fields and date shortcodes. |
| c. Reminders | Displayed only when Automatic invoice payment is on. Sends email follow-ups to the client if they haven’t paid the invoice within a specified number of days. Toggle on to reveal Days until next reminder and Number of reminders; both are hidden when this is off. See automatic reminders for details. |

Note

 With manual payment: all issued invoices work as one-time invoices and appear on the Billing > Invoices page. The schedule is available for review and editing on the Recurring invoices tab. If QuickBooks is connected, invoices sync within a day of being issued.

## Line items and summary

Both Line items and the summary show the invoice amount. If you don’t want to include a detailed breakdown of your services and rates, go straight to the summary and enter the amount. Otherwise, create a client-facing itemized list in Line items—the data is added to the summary automatically.

| Action | Description |
| a. Add line item | Adds a service line to the invoice. Each line includes a service, rate, quantity, optional description, and optional tax. |
| b. Discount | Discount line item with a configurable rate. |
| c. Manage line items | Per-line item actions: delete via the trash icon, or use the three-dot menu to edit, duplicate, delete, or create a new service from the line. |
| d. Settings | Controls which columns are displayed in the invoice. |

If the Description and Service date fields are empty and not hidden, they’re hidden from the invoice automatically. The Rates & Qty and Tax columns behave differently—hide them in Settings so they’re not displayed, even when the value is 0.

### Summary

| Field | Description |
| Subtotal | Sum of service amounts before tax. Editable when there are no line items; calculated automatically once line items are added and can’t be changed. |
| Tax/VAT/GST rate | Editable without line items. With line items, to edit the tax rate, enable the Tax column for line items (see sales tax ). |
| Tax/VAT/GST amount | Calculated automatically as Subtotal × Tax rate. Both the tax percentage and the tax amount are displayed. |
| Total | Calculated automatically as Subtotal + Tax amount. |

After the Payment schedule section, you can review the main settings of the recurring invoice: the number of payments expected, the amount of each, and the total amount.

## Note to client

| Field | Description |
| Note to client | Client-facing message displayed in the client portal and the PDF invoice. Can be payment details or a general message. Supports shortcodes for personalization. |

## Payment schedule

The Payment schedule section shows the dates when each invoice will be sent. Review it before creating the recurring invoice.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

---
url: https://help.taxdome.com/article/ai-tax-return-delivery
category: Work with clients
title: Use AI in tax return delivery
---

# Use AI in tax return delivery

Note

 This article applies to firms in the US. AI in tax return delivery is part of the AI add-on.

When you create a tax return delivery, TaxDome AI can do the first pass for you: sort the pages into groups, fill out the tax summary and place signature fields. You review what AI prepared, fix anything it got wrong and send the delivery as usual.

Each feature is turned on separately for the whole firm in Settings > Firm settings, on the TaxDome AI tab.

## Supported tax returns

TaxDome AI works with individual tax returns: Form 1040, 1040-SR and 1040-X, including federal and state forms. To see every form AI recognizes, go to Settings > Firm settings, open the TaxDome AI tab and check Active forms.

| Tax return | Support | Details |
| Individual tax returns | Supported | Form 1040, 1040-SR and 1040-X, including federal and state forms. |
| Local and city taxes | Partially supported | AI doesn’t catch every local and city tax amount yet. Check them in the Tax summary step and add any that are missing. We’re improving this, starting with amounts listed in the filing instructions. |
| LLC-related forms | Partially supported | AI doesn’t yet fully support LLC forms prepared with individual tax returns, such as California Form 568, the New York LLC filing fee and the Tennessee franchise and excise tax, but full support is coming soon. Review these forms before you send the delivery. |

Coming soon!

Support for business tax returns is being developed.

## AI-assisted page grouping

TaxDome AI sorts the pages of the tax return into Highlights, Signature pages, and Payment vouchers in the Split full document into groups step, instead of you entering page numbers manually.

To set up page grouping:

- Go to Settings > Firm settings and open the TaxDome AI tab.
- In the Tax return delivery section, turn on Sort tax return into sections.

- Under Active forms, click the field in Highlights, Signatures, or Payment vouchers and select the forms AI should add to it. Changes apply to the tax returns AI sorts next. You can select individual forms or whole categories, and a form can belong to more than one section. Common forms, such as Schedule C in Highlights and Form 8821 in Signatures, are selected by default. Engagement letters, return summaries, tax return comparisons and ERO declarations aren’t, so select them if you need them.
- If AI doesn’t recognize a form you need, click Suggest a form to send TaxDome a request to add it.

AI also handles these cases when it sorts the pages:

- If a payment voucher page also includes filing instructions, AI adds it only to Payment vouchers, so clients don’t see it twice.
- If the tax return includes several copies of the same form, such as client, preparer, and IRS copies, AI adds only one copy—unless the copies contain different data, such as different amounts.

When you create a delivery, AI reads the tax return in the background, usually for about two minutes—meanwhile, you can set up the Intro and Invoice steps. If it takes longer, click Stop AI in the banner and complete the delivery manually.

When AI is done, each group it filled in is marked AI. If something is in the wrong group, click Customize forms above the groups to change which forms AI adds to each group in future deliveries.

## AI-assisted tax summary

TaxDome AI extracts key details from the tax return and fills out the tax summary —amount owed or refund, payment method, due dates, estimated payments, and estimated payment dates, for both federal and state—instead of you entering each field manually.

To turn it on, go to Settings > Firm settings, open the TaxDome AI tab, and turn on Prefill tax summary in the Tax return delivery section. The What AI will extract list below the toggle shows the federal and state fields AI fills out.

If AI finds no payments in the tax return, the Tax summary step says so, and you can add taxes owed, estimated payments, or refunds manually.

To check where an amount comes from, click it—underlined amounts open the page of the tax return they come from.

If the due date for taxes owed has already passed, AI sets it to October 15 of the current year.

If AI finds conflicting amounts for the same payment across different source forms, or can’t determine a payment method, the summary flags it for review:

- Amount conflict: the card shows the amount from the higher-priority source, with an orange badge next to it.
- Default payment method: if AI can’t determine a payment method, it defaults to Authority portal, flagged with the same badge.

When flagged items exist, a Some items need your review block appears with Confirm all and Change payment methods buttons. Saving any card, or using either button, clears the flags on all cards. If you click Review & send while flagged items remain, you can choose to review them first or send anyway.

## AI-assisted signature placement

TaxDome AI places signature fields on every form in the Signature pages group using your signature templates, or TaxDome library templates if none match. AI matches a template to a form by the template’s name—for example, 8879 with ERO or CA 8879 for those forms, 1040 - client signature for Form 1040, Engagement letter or EL for an engagement letter, and ERO declaration for an ERO declaration. Signers are assigned in signer order.

To turn it on, go to Settings > Firm settings, open the TaxDome AI tab, and select Place signature fields automatically under Signatures. It appears when Sort tax return into sections is on.

When AI is done, the Signature requests step shows a Signature fields placed by AI banner, and the signers are already selected. The Signature templates list shows each form AI found, with its pages and the template applied.

To apply a different template to a form:

- In the Signature templates list, click Change next to the form.

- Open the template list and pick a template. You can search by form or authority. Each template shows its number of pages and signers, and whether it includes a firm member field.
- Click Replace fields to confirm.

To clear the fields on a form, click X in its template field, then click Remove fields. If a form uses a TaxDome library template, click Copy & edit to save it to your firm’s templates and adjust it.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

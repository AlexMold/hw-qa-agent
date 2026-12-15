---
url: https://help.taxdome.com/article/bulk-import-checklists
category: Work with clients
title: Bulk import checklists via CSV/Excel
---

# Bulk import checklists via CSV/Excel

Importing checklists requires the Manage documents access right. Each row is matched only against the accounts you have access to.

Bulk import turns each row of a spreadsheet into a checklist item and creates a draft document checklist for every matched account, instead of opening each account individually. Rows without a matching account are skipped—you can review them at the File check step or after the import.

## Step 1: Upload your file

To start a bulk import:

- Go to Intake > Checklists and click New checklist, then click Upload spreadsheet at the top of the panel. You can also start from any client account under Organizers and checklists > Checklists.

Tip

 To create 1040 checklists from your clients’ prior-year returns instead, import a US tax software backup.

- Choose the Category, Period type (yearly, quarterly, monthly or one-time), and the year, quarter or month that applies to every checklist in the import. Every category works, including business returns, bookkeeping, payroll, US Sales Tax and the Canada categories, such as Canada — Personal (T1) and Canada — GST/HST & Sales Tax. Each import covers one category, so to import checklists for partnerships and S corps, upload a file for each.

- Add a CSV, XLS or XLSX file (up to 10 MB) with at least one data row. A sample table shows the expected columns—Account name and Doc type are required. Click Download CSV sample to get a template.

## Step 2: Map columns

Match your file’s columns to TaxDome’s Name, Account name, Doc type, Description and Roll over fields—TaxDome pre-fills the ones it recognizes and shows a few sample rows so you can check the mapping. Account name and Doc type must be mapped. Set Name to auto-generate from the category and period instead of mapping it to a column.

Map a column to Roll over to choose which documents are included when the checklist is rolled over to a new period—No excludes a document; anything else, including Yes or a blank cell, includes it. If your file has no such column, leave it set to Ignore to include all documents.

Note

 Document types are matched against TaxDome’s supported list. Anything not on the list imports as Other.

## Step 3: Review the file check

TaxDome matches each row to an account by its exact name—letter case and extra spaces are ignored. Rows whose name matches no account, or more than one, are skipped. If a row has no description and its document type isn’t on the list, the type you typed becomes the item’s description.

TaxDome scans every row and sorts it into Clean rows (matched, with a description), No description (a recognized document type with no description), Import as Other (an unrecognized type), or Won’t import (skipped, not found, or too long). If you change the mapping, category or period after the check, TaxDome runs it again. If everything can be imported, click Continue.

If some rows won’t import, fix your file and re-upload, or click Continue anyway to skip them.

## Step 4: Preview and import

Review how many checklists will be New (created as drafts), Filled (existing empty checklists filled from your file), or Not changed (already have items, left as is), then click Import [N] checklists. A checklist holds up to 100 items, so TaxDome imports the first 100 rows for each account and skips the rest.

If the import stops partway, TaxDome creates none of the checklists from your file, so you can run it again without creating duplicates.

## What happens next

You get a summary of checklists created and filled, and how many accounts were updated, plus an Inbox+ notification with the same results. Click Download results for a file with the outcome of each row, including how each Roll over cell was read, or Import another file to run another batch.

Imported checklists stay as drafts until you send them with an organizer —the result screen walks you through setting up delivery. To send them to many clients at once, send an organizer in bulk with Attach checklists toggled on and Existing checklist selected.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

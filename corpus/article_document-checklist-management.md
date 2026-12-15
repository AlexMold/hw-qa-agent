---
url: https://help.taxdome.com/article/document-checklist-management
category: Work with clients
title: Actions with document checklists
---

# Actions with document checklists

This article covers actions you can perform on an individual document checklist—from the client’s account, the checklist list or the organizer it’s sent with. To view and sort all your checklists, see the document checklist list. To set up a new one, see how to create and send checklists.

## Edit a document checklist

Edit a checklist before or after it’s sent—from the client’s account, the checklist list or, for sent checklists, the Organizers section. In the Edit sidebar, you can:

- Rename the checklist—clear the name to restore the one generated from the category and period
- Add, change or remove items, up to 100—a removed item’s document stays on the checklist as an unmatched file
- Toggle Roll over for each item to choose what’s carried into the next period
- Change the category and period until an organizer carries the checklist
- Click Clear all to start over—items with a document become unmatched files

### From the client’s account

- Open the client account and go to Organizers and checklists > Checklists.
- Click the three dots next to the checklist and select Edit.

- Make your changes, then click Save.

To see the uploaded documents, click Go to checklist at the bottom of the sidebar.

### From Organizers

On the Intake > Organizers page, only sent organizers with checklists are listed. To edit them:

- Go to Intake > Organizers, or to Organizers and checklists > Organizers in the client account.
- Select the organizer with the checklist you want to edit and click on the checklist progress.

- Click Edit checklist.

- Make the changes you need, then click Save.

## Roll over checklist items

Instead of rebuilding a checklist from scratch for a new period, roll it over from the client’s checklist for an earlier period—for example, last year’s 1040 checklist into this year’s. The new checklist gets the earlier checklist’s items with Roll over turned on. Only the document type and description are copied—files, statuses and missing reasons stay with the earlier checklist, which doesn’t change.

### Choose which items roll over

Each item has a Roll over toggle, on by default. The label next to it follows the checklist’s period type: Each year, Each quarter or Each month when it’s on, and One-off when it’s off. Turn it off for documents the client provides only once, so they aren’t carried into the next period. Use the toggle in the column header to switch all items at once. You can set it when you create or edit a checklist, in a checklist template, or with the Roll over column of a spreadsheet import.

Items the client adds as additional documents start with the Roll over toggle off. Toggle it on to carry them over. A missing reason such as Not applicable doesn’t affect rollover—only the toggle does.

### Roll over one client’s checklist

Rollover is available for yearly, quarterly and monthly checklists. To roll over a client’s checklist:

- Open the client account and go to Organizers and checklists > Checklists.
- Click the three dots next to the checklist and select Roll over to new checklist. You can also click Roll over to next period at the top of a checklist’s Edit sidebar, which saves your changes to that checklist first.

- Check the period, pick the source checklist under Roll over from if there’s more than one, and review the Items rolling over. You can add, change or remove items before creating the checklist.

- Click Create as draft.

You can also select Roll over under Creating options when you create a checklist. TaxDome uses the account’s most recent checklist of the same category and period type from before the selected period—even if a period was skipped, for example 2024 into 2026. If the account already has an empty checklist for that period, it’s filled with the rolled-over items instead of creating a second one.

### Roll over checklists for multiple accounts

To roll over checklists for many clients at once:

- Go to Clients > Accounts, select from 2 to 2,000 accounts and click Create checklists.

- Choose the Category, Period type and Year (or quarter or month) of the new checklists.
- Under Creating options, select Roll over.

- Click Create as draft.

Each account rolls over from its own most recent earlier checklist of that category. An account is skipped when it already has this checklist, has nothing earlier to roll over from, or can’t be processed. When the run finishes, the result screen and an Inbox+ notification show how many checklists were created and how many accounts were skipped. Click Download results.csv to see the reason for each skipped account.

You can also roll over checklists:

- When attaching checklists to organizers sent to multiple accounts
- Automatically, when a pipeline automation sends an organizer with a default checklist template and the client has no checklist for that period

New checklists stay as drafts until you send them with an organizer —the result screen walks you through setting it up.

## Track checklist status

Monitor checklist visibility and completion progress to ensure clients stay on track.

#### Monitor checklist visibility

When editing a checklist, view its current status at the top of the sidebar. The label shows either Visible for client or Not visible for client, indicating whether the client can access the checklist in their portal.

#### Track completion progress

Get a quick overview of who’s on track and who might need a reminder:

- From the Intake > Organizers page: The Checklist column shows how many documents each client has uploaded. Hover over the document count to see which items are still missing. To view only organizers with checklists, apply the checklist filter.

- From the Intake > Checklists page: The Progress column shows each checklist’s progress across all accounts.
- From the client’s account: Track individual progress under Organizers and checklists.

## Request missing documents (Beta)

Work in progress

The functionality is being developed and currently available for Beta users. Docs on using the feature are being prepared.

When you discover that the client hasn’t uploaded all the required documents or needs additional items, you can request them:

- From the organizer’s checklist
- From the New client request

Note

You can only request documents for one account per client request.

### From the organizer’s checklist

- Open the organizer that carries the checklist—in the client account, go to Organizers and checklists > Organizers, or click the organizer in the Organizer column of the checklist list —then go to its Document checklist tab.
- Click Request missing docs at the top. The button appears while the checklist has outstanding items.

- TaxDome creates a client request titled Upload missing docs, with the account filled in and a required upload field for each outstanding item.
- Check everything and click Send.

### From the client request

- Create the client request via the New button or from the client’s account.
- Click Add from checklist button. Missing items will automatically be added to the request.
- Check everything and click Send.

Note

If the button is disabled, it means this account has no missing items in the checklist, or you specified more than one account in the recipients, or used a template.

### Client view

Clients will see the request in their To-do list and in the Requests section. They can upload the document or select a missing reason.

### Track requests

When clients upload documents through the request, files are automatically mapped to the corresponding checklist items. You’ll receive an Inbox+ notification when the request is completed.

All the client’s requests are stored in the Requests section of the client account. Inside the missing document request, there is a label Checklist item. Hover over it and click the Go to checklist link to jump directly to the connected checklist.

Note

If clients upload multiple files for a single checklist item, only one file will be automatically mapped. The remaining files appear in the unmatched files category for you to review and assign.

## Fill out the document checklist for the client

If you would like to upload documents and fill out the checklist for the client—for example, when you receive documents via email, during an in-person meeting, or when handling items on their behalf—you can do it this way:

- Go to Intake > Organizers, or to Organizers and checklists > Organizers in the client account.
- Select the organizer with the checklist you want to edit and click on the checklist progress.
- Click the three dots and choose Change answers.

- Go to the Document checklist page.
- Click Browse files to upload documents or Choose from uploads if the documents are already uploaded.
- Then match the files in the table using a dropdown. For convenience, documents are organized by category.

If a client uploaded documents via Organizer, but didn’t match them in the document checklist, those files will automatically appear in the checklist too, and you can match them manually.

## Send documents from the checklist to Juno

Once clients upload their tax documents through the checklist, you can send them directly to Juno for automated data extraction and processing. This eliminates manual data entry into your tax software.

To send documents to Juno:

- Open the organizer with the checklist: in the client account, go to Organizers and checklists > Organizers, or click Go to checklist in the checklist’s Edit sidebar.
- Go to the Document checklist tab and click Send to Juno at the top right.

- Choose the taxpayer contact.
- Select the documents you want to send and click Send documents.

Documents must meet Juno’s requirements (supported file types and under 50 MB). If a document fails validation, you’ll see a note explaining the issue.

Track the status in the Juno column—you’ll see when documents are sending, processing, or delivered.

## Filter clients and organizers by checklist status

You can filter accounts and organizers by checklist status to track the clients’ progress and identify and fix missing or empty checklists. This is especially useful when sending organizers through pipelines—filter accounts before sending to ensure proper setup, and filter organizers after sending to spot any problems.

To filter by checklist status:

- Go to Clients > Accounts or Intake > Organizers.
- Click Filter.

- Select Checklist, then: For Accounts choose the filter option: Not created: Checklist is missing or empty (no items added). Created: Checklist exists and contains at least one item. For Organizers apply the logical operator is or is not and choose the filter option: With items: Checklist exists and contains at least one item. Empty: Checklist exists but has no items. Not attached: No checklist attached to the organizer.

You can combine the checklist filter with other filters and save them as filter presets.

## Delete a checklist

Delete a checklist when it shouldn’t remain on the account—for example, one created for the wrong category or period, or a duplicate. Deleting a checklist:

- Removes it with its items, reasons and document matches—this can’t be undone
- Keeps the documents the client uploaded in the client’s documents
- Unlinks the checklist from its organizers—each organizer keeps its questionnaire
- Frees its category and period, so you can create a new checklist for them

To delete one checklist, open the client account and go to Organizers and checklists > Checklists, or go to Intake > Checklists. Click the three dots next to the checklist, select Delete, then confirm.

To delete several checklists at once, select them in the checklist list.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

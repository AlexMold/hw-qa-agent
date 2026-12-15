---
url: https://help.taxdome.com/article/document-checklist-automation
category: Work with clients
title: Send checklists automatically
---

# Send checklists automatically

Automate the delivery of checklists to save time and eliminate manual work. This ensures clients receive requests at the right stage of the workflow and provides you with real-time visibility into missing documents.

## Step-by-step automation setup guide

Document checklists are personalized for each account. You can automate sending them through your pipeline by using an organizer template with the checklist enabled and the Create organizer automation. If a client doesn’t have a checklist for the period yet, TaxDome can roll one over or create it from a checklist template when the organizer is sent.

### Step 1. Create checklists in advance

To make your work easier during the tax season, create checklists for your clients in advance, during the off-season. First, choose how to create them: from a tax software backup, a spreadsheet, last year’s checklists or a checklist template. Checklists you create in advance, for example for multiple accounts from a general template, are attached as they are. This lets you review each one before it’s sent, or give a returning client a fresh checklist instead of last year’s rolled over.

Tip

Filter your account list by Checklist > Not created to display only accounts missing checklists. Clients you don’t create a checklist for still get one when the organizer is sent— rolled over from their last checklist or built from the default checklist template.

### Step 2. Create an organizer template with a checklist

You can create a new template with a document checklist or enable the checklist for an existing one. To do this, toggle on Attach checklists in the Document checklists section of the template.

Under Default checklist template, select a checklist template and the period it covers:

- Yearly checklists: Set the Tax year to the year of your clients’ checklists—for example, 2026. Update it each season.
- Monthly and quarterly checklists: Choose the last, current or next month or quarter, counted from when the organizer is created.

The default checklist template is a fallback: clients who already have a checklist of the same category and period type get their own. To cover everyone else, such as new clients, create a general checklist template in Templates > Firm templates > Checklists with the documents most clients need and select it.

In US firms, if you don’t select a default checklist template, no checklist is attached, even if the client has several.

Tip

To send only the checklist, create an organizer template without a questionnaire and choose it in Step 3.

#### Which checklist each client gets

When the automation creates the organizer, TaxDome checks the steps below in order and attaches the first checklist that fits. Each client gets one checklist.

| If the client has | They get |
| A checklist for the period—for example, a personalized 2026 checklist | That checklist, as is. The default checklist template isn’t used. |
| No checklist for the period, but an earlier one of the same category and period type | Their most recent checklist, rolled over to the period, even if a period was skipped. Only items set to roll over carry forward. |
| No checklist of that category | A new checklist built from the default checklist template |

The organizer template shows the same steps under What happens on automation once you select a default checklist template.

### Step 3. Set up the automation

Once your organizer template is ready and checklists are created:

- Open your pipeline and add the stage where you want to send the organizer.
- Click Add automation and select Create organizer.
- Choose your organizer template (the one with the checklist enabled).
- Click Save.
- Toggle on Automove jobs for this stage, so that the job is automatically moved to the next stage once the client indicates that they have completed all checklist and questionnaire items.

### Step 4. Ensure there are no empty checklists

A client’s existing checklist is attached even if it has no items. Once you add the job to the respective pipeline stage, the organizer with a checklist is automatically sent to the client. After that, you can verify that all checklists contain items:

- Go to Intake > Organizers.
- Click Filter and select Checklist > is > Empty.
- If any empty checklists appear, click Add items and fill in the required documents.

## When the job automoves

The organizer with the checklist is automatically sent to the client when the job enters the stage with automation. The job moves to the next stage only after the client completes all checklist items and submits the organizer.

An item marked Upload later counts as answered, but while the checklist has any Upload later items, the client can’t click Done uploading. The organizer isn’t completed, and the job doesn’t move. If a team member completes the organizer without reviewing it, the job moves.

Note

If the organizer contains an empty checklist, the job moves as soon as the questionnaire is submitted.

## How to move the job manually

If you have noticed that the client didn’t finish the checklist, but you don’t want to wait with the tax preparation, you can move the job manually. To do this:

- Drag and drop the job card to the next stage.
- The job sidebar opens: it will reflect the checklist progress and information about missing items.
- Choose the Resolve option. Find out more about handling unfinished elements in jobs.
- Click Move.

## View the document checklist status in the job card

Once the checklist is sent to the client via automation, the corresponding organizer is automatically linked to a job. Thus, you can track clients’ progress directly from the job card. In the Linked > Organizers section, you will see a Checklist column. If the organizer has a checklist, the column displays progress. Hover over the progress indicator to see which documents are missing.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

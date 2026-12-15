---
url: https://help.taxdome.com/article/bulk-import-checklists-drake-backup
category: Work with clients
title: Bulk import checklists from tax software backups
---

# Bulk import checklists from tax software backups

Note

 This article applies to firms in the US.

Bulk import from a tax software backup creates a draft Individual (1040) document checklist for every matched account, built from each client’s own prior-year return. It works with Drake Tax, Intuit ProSeries, CCH Axcess Tax, Lacerte, UltraTax CS, ATX and Intuit ProConnect Tax.

## Before you start

- Add missing clients to TaxDome. The import doesn’t create accounts.
- Check your access. Importing requires the Manage documents access right.
- Include business returns in the backup. Only 1040 returns get checklists for now, but TaxDome uses your partnership, S corp and trust returns to skip the K-1s your firm prepares. This doesn’t work for ATX backups.
- Keep each backup file under 4 GB. If it’s larger, split it into 2–3 parts by client in your tax software and upload them one at a time, waiting for each import to finish.

Tip

 For clients who aren’t in your tax software yet, such as new clients, import checklists from a CSV or Excel file or create them from a checklist template.

## Step 1: Make the backup in your tax software

Follow the steps for your tax software below. You’ll also find them in TaxDome on the upload screen.

Note

 Import from CCH ProSystem fx is on the way. To get an email when it opens, select it in Step 2 and click Join the waitlist.

### Drake Tax

- Open Drake and go to Tools > File Maintenance > Backup.
- Keep the location Drake suggests, select Selective Backup, then click Backup.
- Open Customize Backup > Tax Returns, select the clients to back up, then click Backup. Include your business returns (1065, 1120-S, 1041) as well as 1040s: only 1040 returns get checklists for now, but the business returns let TaxDome skip the K-1s your firm prepares.
- Drake confirms the backup and shows the folder where it saved the.7z file.

### Intuit ProSeries

- Create a new folder on your computer for the backup.
- Open ProSeries, go to HomeBase and select the clients to back up.
- Go to File > Client File Maintenance > Copy/Backup.
- Set the target directory to the new folder, then click Backup client(s).
- Compress the folder to a ZIP file.

### Intuit ProConnect Tax

- Contact Intuit ProConnect Support and ask for a backup of your firm’s client data.
- Ask for the data specifically as a Lacerte Data File. ProConnect backups use the same format as Lacerte.
- Wait for Intuit to send a download link. This usually takes about two weeks, so ask well before you plan to send organizers.
- Upload the ZIP file in Step 2.

### CCH Axcess Tax

- Create a new folder on your computer for the export.
- Open CCH Axcess Tax for the prior year and select the clients you want in Return Manager.
- Go to Utilities > Transfer to ProSystem fx. Nothing is sent to ProSystem fx—Axcess only writes an export file. If the menu item is grayed out, ask your Axcess admin for the Return transfer functional right.
- Enter an Office group name, choose the new folder as the export file location, then click Transfer.
- Wait while Axcess prepares the export. It shows the.dat files it wrote to the new folder.
- Compress the folder to a ZIP file.

Note

 Upload this export, not a Return Manager backup (.RTNBAK file). CCH encrypts Return Manager backups, so TaxDome can’t read them. If you upload one, you see This is a CCH Axcess Return Manager backup, which we can’t read.

### Lacerte

- Create a new folder on your computer for the backup.
- Open Lacerte, select the clients to back up, then go to Client > Backup.
- Select the new folder as the Destination, then click OK.
- Compress the folder to a ZIP file.

### UltraTax CS

- Create a new folder on your computer for the backup.
- Open UltraTax CS and go to File > Backup.
- Select the clients to back up, then click Select. To back up every client, click Select All.
- Set Backup location to the new folder.
- Clear the Encrypt client backup checkbox, then click Backup.
- Click Done when UltraTax CS finishes.
- Compress the folder to a ZIP file.

### ATX

- Create a new folder on your computer for the backup.
- In ATX for the prior year, export the clients you want to the new folder. To select every client, go to View > Show All Returns, then View > Mark All Displayed Returns. ATX Help describes each dialog of the export.
- Copy the FormsetData folder into the new folder. You’ll find it in C:\ProgramData\WoltersKluwer\ATX 2025 Server\ATX 2025 Files. The ProgramData folder is hidden, so type the path into Run.
- Compress the folder to a ZIP file.

## Step 2: Upload the backup

- Go to Intake > Checklists and click New checklist. You can also start from a client account under Organizers and checklists > Checklists.
- Make sure Category is Individual (1040), then click From tax software under Creating options.

- Select your tax software. The upload step opens, with a link to the instructions on how to make the backup in that software.

- In Checklists for tax season, choose the season to create checklists for. TaxDome uses the previous year’s returns from your backup—for example, a 2025 backup for 2026 checklists.
- Add the backup file: a.7z file for Drake Tax, a ZIP file for the others.

TaxDome processes the backup in the background.

You can close the panel and come back from the Inbox+ notification—click Open backup. Once it’s processed, you’ll see how many clients the backup contains and how many have a 1040 return. Click Continue.

To upload a different backup, click × next to the file, then confirm.

Your firm runs one backup import at a time. If a teammate’s import is in progress, it finishes before you can start a new one.

Note

 If you see We couldn’t read this backup, check that you uploaded a backup made in your tax software—a PDF tax return or a ZIP file of empty folders isn’t a backup. Make a new backup as described in Step 1 and upload it again. If you only have PDF returns, import checklists from a CSV or Excel file or create them from a checklist template.

## Step 3: Match accounts

TaxDome matches clients in the backup to TaxDome accounts automatically. Clients it couldn’t match show as Needs decision.

- For each Needs decision client, select their TaxDome account from the Account dropdown. Each client’s name is followed by their ID from your tax software, such as a Lacerte client number or an UltraTax CS client code, so you can tell apart clients with the same name. For Drake Tax, you see the last four digits of the taxpayer’s SSN.
- Click Continue. TaxDome saves your matches.

If some clients are still unmatched, a confirmation appears. Click Skip [N] clients and continue to import the rest, or Go back and match. You can match skipped clients in a later import.

To leave a client out of this import, clear the checkbox next to them. Their status changes to Left out.

### How automatic matching works

TaxDome matches clients by name only. It doesn’t use email addresses, and the IDs from your tax software are shown only to help you tell clients apart.

- For a joint return, TaxDome looks for an account with both spouses’ names first, then the taxpayer’s name
- If no account has that name, it tries again without middle initials
- Company accounts are checked only if no other account matches
- A client is matched only if exactly one account fits. If several fit, the client shows as Needs decision
- Only active accounts you have access to are matched. Archived accounts aren’t

## Step 4: Preview and import

Review the checklists that will be imported and how many items each has, then click Create [N] checklists. If an account already has an empty 1040 checklist for the same period, it’s filled from the backup; a checklist that already has items isn’t changed.

You can leave the page while the import runs. You’ll get an Inbox+ notification when the import is complete.

## What happens next

You get a summary of how many checklists were imported and how many clients were left out—hover over the info icon to see why. Click Download CSV to export the full list, or New import to import another backup. The Inbox+ notification has the same results and CSV.

Imported checklists are saved as drafts—clients don’t see them until you send them. The result screen walks you through setting up delivery with an organizer template and a pipeline. To send them to many clients at once, send an organizer in bulk with Attach checklists toggled on and Existing checklist selected.

TaxDome deletes the backup once it’s processed. To create checklists for more clients later, upload a new backup—clients who already have a checklist with items for that season are left as they are.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

---
url: https://help.taxdome.com/article/730-windows-app-upload-documents
category: Work with clients
title: Bulk upload in Windows app
---

# Bulk upload in Windows app

Important

 Bulk upload is available only in the Windows app (v3), which will be retired soon. For new migrations, use the web migration tool.

Use bulk upload to transfer many documents to TaxDome at once.

## Upload in bulk

Bulk upload helps when you have many old client documents in folders on your computer or in cloud storage. It moves those documents to TaxDome in one go.

When you bulk upload:

- Files that aren’t in folders are uploaded to a Private top-level folder, so you can sort them whenever you’re ready. If you don’t have a top-level folder called Private, TaxDome creates one.
- Folders on your computer are matched to account names in TaxDome, so you don’t have to select each one manually
- If a folder doesn’t have a matching client account, you can create one
- Files upload in the background, so you can use the app while uploading is in progress
- ZIP files are uploaded as individual files. If a ZIP archive is password-protected or damaged, it’s listed under the Errors tab without interrupting the rest of the upload.

Note

 Bulk upload creates folders only when they contain files. To include empty folders, open TaxDome Drive and copy and paste your folder structure directly into it.

To upload in bulk:

- Place each document you need to upload in the proper client folder. Create as many subfolders as you need inside a client folder. The maximum upload file size is 200 MB.
- Click +New, then select Bulk Upload. You can also right-click the TaxDome Windows app tray icon and select Bulk Upload.

- Locate the parent folder you’ve created. If a folder name is the account name or ID, the app matches the client automatically. You can also add new accounts or select existing ones. Get your folders ready with the folder structure tips and by creating account folders in bulk.
- Select a folder in the Destination drop-down, or click Create folder to upload files to a new folder.

- Click Upload files to add your documents to TaxDome.

You can watch the upload progress or minimize the window, and the upload continues in the background. Once files finish uploading, you can download a report. Uploaded files appear in the Docs section of each client account, with the folder structure in place.

Files that aren’t matched to an account are listed under the Unmatched tab. Errors that occur during the upload are listed under the Errors tab.

## Prepare the folder structure for bulk upload

For your folders to pair with the right client accounts, each folder name needs to match the client’s TaxDome account name or account ID.

To find a client ID and account name, go to Clients > Accounts. They’re listed in the ID and Name columns. An account name is either the organization name or the client’s first and last name.

A client ID is a unique combination of two letters and one number, such as JB1 or AR2.

## Create account folders in bulk

To use bulk upload, or to copy files between TaxDome Drive and your local folders, you need account folders on your computer. A short script creates them for all your clients at once.

To build the folder-creating script:

- Prepare the CSV file you used to import contacts to TaxDome, or export your contact list from the Clients page.
- Create a folder on your desktop and place the CSV file in it.
- Open the CSV file. Keep the column with account names and delete all the other columns.

- Paste the formula =CONCATENATE(“MD “,CHAR(34),A2,CHAR(34)) in the cell to the right of the first account name, then apply it to the whole column using the autofill feature in Google Sheets or Excel. If the CONCATENATE formula isn’t available in your software, use CONCAT instead.
- Select all the cells with the formula applied (column B) and copy them.

- Create a Notepad file in the same folder and paste the values into it. Save the file as Script.bat with the All files file type, then close it.
- Open Script.bat to run the script. It creates the folders in bulk.

Now you can use bulk upload to move all the folders to TaxDome.

## View the upload history

To check that you’ve uploaded all the necessary documents, click the Upload history link to see the date, file name, client info and upload status of each file.

Click Clear history to clear this list. Your files stay in TaxDome.

Note

 In the Windows app (v4), the Desktop uploads list shows the uploaded documents themselves, not an upload log. Deleting an item from that list deletes the document from TaxDome.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

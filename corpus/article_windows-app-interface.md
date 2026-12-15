---
url: https://help.taxdome.com/article/windows-app-interface
category: Reference & support
title: Windows app interface reference
---

# Windows app interface reference

This article describes the interface elements of the TaxDome Windows app (v4) and the actions available on uploaded files.

## App interface

The Desktop uploads list shows the documents you’ve uploaded through the app. Each item is the document in TaxDome, not an upload log entry, so you can start actions on it from the list. Deleting an item deletes the document from TaxDome.

| Element | Description |
| a. Document name and date | The uploaded file’s name and the date and time of upload. |
| b. Client account and folder | The client account and folder for each file uploaded through the app. |
| c. File actions menu | Access actions for the uploaded file—see File actions below. |
| d. Sync status | Shows the current TaxDome Drive sync status (connected/disconnected). |
| e. Sync button | Syncs file statuses with the web app. |
| f. Upload button | Opens the upload window to select files to upload to TaxDome. |
| g. Report problem | Opens a dialog to tell us what went wrong and how to reproduce it. |
| h. Settings | Opens application settings, including the Print documents as images toggle. |

## File actions

Once a file is uploaded via the app, you can access document actions from the Status and actions bar.

### Actions that open in the browser

When selected, these actions automatically open the relevant page in the TaxDome web app. No additional sign-in is required.

| Action | Description |
| a. Delivery | Create or update tax return delivery for this document. |
| b. Config & Send | Set up signature, invoice and job actions together, then notify the client with one confirmation. |
| c. Show on TaxDome | Open the document in your web portal. |
| d. Request e-signatures | Send the document to the client to e-sign. |
| e. Manage access | Set individual permissions for team members and clients to view or edit the document. |
| f. Request approval | Request e-feedback (approve/disapprove) from the client. |
| g. Link to invoice | Lock the document to an invoice. |
| h. Link jobs | Link the document to a job in a pipeline. |

Note

Request e-signatures, Request approval and Link to invoice are available only for documents uploaded to folders with the Client can view![image](https://assets.taxdome.com/help/225-how-do-i-prevent-clients-from-making-changes-to-docs-seal/225-how-do-i-prevent-clients-from-making-changes-to-docs-seal_1.png?v=1796914166898) access level.

After completing the action in the browser, click Sync status in the app to refresh the document status.

### Config & Send

Click Config & Send to open the document’s page in the browser with a Notify your client sidebar, where you can set up any combination of the following before your client gets everything in one notification:

- Request client signature: Choose signers and place signature, initials, date and text fields on the document.
- Lock to unpaid invoice: Available only when the client has an unpaid invoice to lock the document to.
- Link to job: Attach the document to a job so it can move forward once the document is signed or paid.

Click Notify client to apply everything you’ve set up, or Skip for now to leave the document unconfigured.

Note

 To request approval, use the Request approval action.

### In-app actions

These actions run directly in the app without opening a browser window.

| Action | Description |
| i. Send notification | Notify the client via email about the uploaded document. If you send notifications for several documents to the same client within 30 seconds, the client gets one email listing all of them. |
| j. Edit | Change the file name and description. |
| k. Delete | Remove the document from TaxDome. |

Note

 Deleted documents move to Trash in the web portal, where you can restore them.

### Actions on several files

Select the checkboxes next to files in Desktop uploads, or use the checkbox in the header to select all. The header shows how many files are selected and the actions you can take on them:

- Delivery: Opens one tax return delivery in your browser with all selected PDFs. It’s available when every selected file is a PDF that hasn’t been delivered yet, in a folder shared with the client. Otherwise, the button is grayed out.
- Trash icon: Deletes the selected files after you confirm. You can restore them from Trash in the web portal.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

---
url: https://help.taxdome.com/article/136-import-troubleshooting
category: Reference & support
title: Import troubleshooting
---

# Import troubleshooting

This guides the issues you may encounter when importing your client data to TaxDome. It aims to remedy the basic problems you may have when automatically creating accounts and contacts.

## How to convert CSV file to UTF-8

If your program doesn’t allow you to select the encoding type, you can convert your CSV file to UTF-8 using Notepad.

- Click the Start button, enter notepad in the search field, and then press Enter to launch Notepad.
- Go to File, select Open, and then select All Files option from the drop-down menu.

- Select the CSV file that you need to convert to UTF-8, and then click Open. The file will be opened in Notepad.
- Go to File, select Save As, and then add.csv to the file name (otherwise, file will be saved as a.txt).
- Go to the Encoding drop-down menu, select UTF-8, then click Save. You can now upload the CSV file to TaxDome.

## How to add additional contacts through import

If you would like to link more contacts to an account - you can do so manually or by more imports.

If you import contacts to an existing account, so long as the column that is mapped to Account Name is the same, it will link the new contact to the existing account. No duplicate accounts will be created.

## How to delete all contacts added during import

If something went wrong during contacts import, you can easily delete all contacts created.

- Click on the Filter button on the far right of the menu bar on the Contacts page.
- Select the date and time of your import under the Imported at filter. The most recent one is always displayed at the top.
- Click Apply, then select the checkbox above the list.
- Click on Delete at the top, click, then click Confirm.

## How to delete all accounts added during import

If something went wrong during client data import, you can easily delete all accounts created. But first, archive them:

- Click on the Filter button on the far right of the menu bar on the Accounts page.
- Select the date and time of your import under the Imported at filter. The most recent one is always displayed at the top.
- Click Apply, then select the checkbox above the list.

4. Click on the three-dots icon at the top, click Archive Accounts, then click Confirm.

- Go to the Archived subtab, then repeat steps 1-3.

6. Click on the three-dots icon at the top, click Delete, then click Confirm.

## ”Cannot read properties of null (reading ‘trim’)” error message during import

If you have any empty cells in the top row of your CSV, the Import Wizard won’t be able to read the entries in the table. It will signal with the “Cannot read properties of null (reading ‘trim’)” error message:

To fix it:

- Open the CSV file.
- Check if there are empty column header names. Add the missing headers.

- Fill in the empty column names or delete such columns.

- Save the CSV file.

Now, that file is ready to be imported.

## Some clients weren’t imported

If the names of team members are incorrectly specified in the Account role (e.g., Manager, Bookkeeper, etc.) or Team members columns in the prepared CSV file for importing accounts (e.g., not separated by commas or with typos), the enti

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

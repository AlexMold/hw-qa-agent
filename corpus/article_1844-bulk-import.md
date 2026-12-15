---
url: https://help.taxdome.com/article/1844-bulk-import
category: Work with clients
title: Update account info in bulk via import
---

# Update account info in bulk via import

TaxDome’s import tool isn’t only useful when you’re migrating your CRM data for the first time and creating accounts and linked contacts. It can also update CRM data in bulk for the accounts and contacts you already have in TaxDome.

## Before you start

When using our import tool for updating client info in bulk it’s important to remember that if an account with the same name already exists in TaxDome, it will not be changed and all of its data will remain the same. This way, you can safely add any data you might need.

Like for the general import, you need to have your CSV file prepared. However, when you are going to update some data for your existing accounts, the best way to prepare it is the following:

- First, export all your accounts. To do this, go to Clients > Accounts from the left menu bar, then click the export icon. You will receive an email with the download link.
- Open the exported CSV file and delete all columns from the spreadsheet except for the Account name column.

Note

 Ensure you don’t have any columns related to contacts. This way, bulk import steps won’t modify contact toggles or other contact-related settings.

- Now, add the columns for the data you want to add. See the examples below for detailed instructions.

## Bulk import custom fields for accounts

If you want to add any additional CRM data to your existing accounts, make sure you have a spreadsheet with exported accounts which contain only Account name column. Then do the following:

- Add columns for each custom field you want to add, fill in the data and then save the file.
- Upload the spreadsheet to TaxDome by clicking the Import button on the Clients > Accounts page.
- For the Account type, select Ignore, so that this field is not updated.
- On the Map accounts stage of your import, in the Action column, select Sync field. Create a new custom field by selecting New field from the dropdown menu.
- Under Field name, enter what you would like to call it, for example, Tax return.
- Select the field type and click Save.
- Skip the other steps of the import. Make sure to select Ignore for all contact fields.
- Click Start import on the last step. No new accounts or contacts will be created. Instead, new custom fields will be created in your existing client accounts and the data will be added to them.

Once the import has been completed, the new custom field will be available for all your accounts. You can check the client profile for new data.

## Bulk assign team members via import

You can assign team members to accounts in bulk. You have two options depending on your needs:

- Assign different team members to different accounts
- Assign specific team members to all accounts

### Assign different team members to different accounts

First, make sure you have a spreadsheet with exported accounts which contain only Account name column. Then do the following:

- Add Team member column, fill in the data, and then save the file. Note the following: If you want several team members assigned to one account, separate their names by commas. Check the team members’ names twice. If there is a non-existent employee in the spreadsheet, it will not be assigned to the account.
- Upload the spreadsheet to TaxDome by clicking the Import button on the Clients > Accounts page.
- For the Account type, select Ignore, so that this field is not updated.
- On the Map accounts stage of your import, the Team members column of your CSV will be automatically mapped with TaxDome property.

If not, check the naming of your column in the spreadsheet and start the import again.

- Skip the other steps of the import. Make sure to select Ignore for all contact fields.
- Click Start import on the last step. No new accounts or contacts will be created. Instead, existing accounts will be updated.

Once the import has been completed, you can check client profile for new data.

### Assign specific team members to all accounts

First, make sure you have a spreadsheet with exported accounts which contain only Account name column. Then do the following:

- Upload the spreadsheet to TaxDome by clicking the Import button on the Clients > Accounts page.

- For the Account type, select Ignore, so that this field is not updated.

- On the Settings stage of your import, select the team members you want to assign to the accounts.
- Skip the other steps of the import. Make sure to select Ignore for all contact fields.
- Click Start import on the last step. No new accounts or contacts will be created. Instead, existing accounts will be updated.

Once the import has been completed, you can check if the team members were assigned in the Accounts list.

## Bulk apply tags via import

You can assign tags to accounts in bulk. You have two options depending on your needs:

- Apply new tags to different accounts
- Apply existing tags to all accounts

### Apply new tags to different accounts

First, make sure you have a spreadsheet with exported accounts which contain only Account name column. Then do the following:

- Add Tags column, fill in the data, and then save the file. Note the following:

- If you want several tags applied to one account, separate their names by commas.
- If a tag doesn’t exist in TaxDome yet, it will be created.

- Upload the spreadsheet to TaxDome by clicking the Import button on the Clients > Accounts page.

- For the Account type, select Ignore, so that this field is not updated.

- On the Map accounts stage of your import, the Tags column of your CSV will be automatically mapped with TaxDome property.

If not, check the naming of your column in the spreadsheet and start the import again.

- Skip the other steps of the import. Make sure to select Ignore for all contact fields.
- Click Start import on the last step. No new accounts or contacts will be created. Instead, existing accounts will be updated.

Once the import has been completed, you can check if the tags were applied in the Accounts list.

### Apply existing tags to all accounts

First, make sure you have a spreadsheet with exported accounts which contain only Account name column. Then do the following:

- Upload the spreadsheet to TaxDome by clicking the Import button on the Clients > Accounts page.

- For the Account type, select Ignore, so that this field is not updated.
- On the Settings stage of your import, select the existing tags you want to apply to the accounts. This will be applied to all accounts you are updating.
- Skip the other steps of the import. Make sure to select Ignore for all contact fields.
- Click Start Import on the last step. No new accounts or contacts will be created. Instead, existing accounts will be updated.

Once the import has been completed, you can check if the tags were applied in the Accounts list.

## Bulk assign account roles via import

First, make sure you have a spreadsheet with exported accounts which contain only Account name column. Then do the following:

- Add columns for each account role you want to add, fill in the data, and then save the file. Note the following: Check if the account roles columns correspond to account roles in the system (this way, the columns will be mapped automatically). Check the team members’ names twice. If there is a non-existent employee in the spreadsheet, it will not be allocated to the role.
- Upload the spreadsheet to TaxDome by clicking the Import button on the Clients > Accounts page.
- For the Account type, select Ignore, so that this field is not updated.
- Select the Role account field for each account role column. If the column titles in your spreadsheet match the account roles in the system, it will be mapped automatically.

If not, check the naming of your columns in the spreadsheet and start the import again.

- Skip the other steps of the import. Make sure to select Ignore for all contact fields.
- Click Start import on the last step. No new accounts or contacts will be created. Instead, the team members will be allocated to account roles in your existing client accounts.
- Check the allocated team members in clients’ accounts.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

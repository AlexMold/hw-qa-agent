---
url: https://help.taxdome.com/article/1199-custom-fields-advanced-edit-search-ways-to-use
category: Work with clients
title: Use custom fields
---

# Use custom fields

Learn everything you need to know about managing custom fields: how to update them for client accounts, search by their content and use custom fields in different portal sections as shortcodes.

## Update custom fields

Once you have created custom fields, they are already added to every client account. You can manually fill them out from the client’s profile or in bulk by using the Import tool. You can also use organizer answers to transfer the obtained data to accounts/contacts.

### From a client’s profile

To update an account custom field from a client’s profile:

- Open the client profile and switch to the Info tab. In the Account info section, click Edit.
- Update custom field values, click Continue, then click Save.

To update a contact custom field:

- Either from a client’s profile or from the Contacts page, open the contact sidebar.
- Update custom field values and click Save.

### In bulk

To update or fill out multiple custom field values at once:

- Export accounts or contacts for which you need to update custom fields.
- In the spreadsheet with the exported data, remove all columns except for those with account or contact names.
- Add columns for the custom fields you need, fill in the data and save the CSV file.

Tip

 To avoid losing your data, make sure that the format of values in cells corresponds to the allowed formats for each type of custom field.

- Use the CSV file to import accounts or contacts to TaxDome. Map added columns to custom fields in TaxDome or create new custom fields to map these columns to.

- Skip all the other import steps. Once the import is finished:

- For accounts: Duplicate accounts are not created. Existing account custom fields are updated.
- For contacts: Duplicate contacts are created. To include custom fields values for existing contacts, go to Clients > Contacts from the sidebar menu, click three dots at the top right, and click Merge duplicates.

## Search by custom field content

You can search for specific contact or account custom-field content by using a keyword:

- Type in the search field within the Clients > Contacts or Clients > Accounts pages. Press enter on your keyboard to view your search results. Click the X in the search field to clear it.
- Click the search button on the top of any page, type in the search field, then review the results in the Accounts and Contacts tabs.

Note

 You can’t search for custom fields of the date type. Read more about custom field types.

## Use custom fields

Custom CRM fields not only allow you to store and display unique data tailored to your business needs. They can be used as shortcodes throughout the system, included in PDF invoices, or referenced when requesting IRS transcripts.

### As shortcodes

Custom fields are used as shortcodes, or dynamic data, to add recipient-specific text, such as a person’s birthday or phone number when communicating with clients or working on jobs for them. It’s extremely useful when using templates and/or sending emails, messages, invoices etc. in bulk.

In the chart below, find out where to use account and contact custom fields as shortcodes:

| Custom field type | Used in |
| Account custom fields | Bulk emails (subject line, body text) Email templates (subject line, body text) Invoice templates (description, message to a client) Bulk invoices (description, message to a client) PDF Invoices Chat templates (subject line, body text) Proposal templates (message to a client) Bulk proposals (message to a client) Signature requests (message to a client) Signature templates (message to a client) Job templates (job name, description, client-faced job name and description) |
| Contact custom fields | Bulk emails (subject line, body text) Email templates (subject line, body text) Bulk SMS (body text) SMS templates (body text) Signature requests (message to a client) Signature templates (message to a client) |

Tip

 For your individual clients, we recommend adding each client’s first name, last name and address as account custom fields during import. This will allow using this info as shortcodes in message and proposal templates where contact fields are not supported.

For example, if you use the custom field Estimated tax payment in an email template, the recipient will receive an email with their estimated tax payment (if that custom field has been filled out in their contact details).

### While requesting IRS transcripts

You can use contact custom fields to simplify requesting IRS transcripts. Once you have custom fields added to contacts and filled in, this info can automatically be transferred to the corresponding fields when you request transcripts.

| Custom field | Corresponding field in Requesting transcripts |
| SSN | Taxpayer ID Number |
| First name | Legal first name |
| Last name | Legal last name |
| Company name | Business name |

### For Juno EIN auto-fill

If your firm sends business tax returns to Juno, you can link an account custom field that stores the EIN so it fills in automatically instead of typing it in for every business client. Set up the link from the Juno integration settings or in the Send-to-Juno sidebar.

Note

Only custom fields that store text or numbers can be linked for EIN auto-fill.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

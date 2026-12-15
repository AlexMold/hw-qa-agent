---
url: https://help.taxdome.com/article/1693-zapier-integration-basic-triggers
category: Run your firm
title: TaxDome triggers in Zapier
---

# TaxDome triggers in Zapier

Discover how to automate workflows with TaxDome triggers in Zapier. Link TaxDome to other apps to streamline tasks, such as effortlessly syncing contacts to Google Sheets.

## TaxDome triggers, explained

In Zapier terminology, a trigger is an event that starts the workflow (or a Zap ) that connects two applications.

To make the magic work, you should select TaxDome as the application for executing some triggers. Then, an event will occur in the second application you selected. This is like condition logic: if this (trigger) happened in TaxDome, then that (action) will happen in app B.

The following types of triggers are available for TaxDome in Zapier:

- Deleted account/contact: This triggers an action when an account/contact is deleted from TaxDome.
- New account/contact: This triggers an action when a new account/contact is created on TaxDome.
- Updated account/contact: This triggers an action when an account/contact is updated on TaxDome.

Note

 Invoice, payment, and pipeline/job events are not currently available as Zapier triggers. Only account and contact events can trigger Zaps from TaxDome.

Accounts added through automation can be created independently or with contacts. However, to fully utilize an account, it is recommended to be linked to a contact to simplify management and access to client information. This article will explore how to make a Zap with the TaxDome trigger. If you are interested in TaxDome actions, visit the separate article.

The Zapier documentation explains triggers and their setup in detail.

Note

 Ensure your TaxDome account is connected with Zapier before creating a Zap.

## Make Zap with TaxDome trigger

We’ll show how to create a Zap using a TaxDome trigger. For example, adding a contact in TaxDome will automatically add their details to a Google Sheet. You can choose a different app instead of Google Sheets if needed; it’s just an example.

### Step 1. Create Zap

First, you need to create a zap and give it a name:

- Click plus at the top left on the Zapier home page, then Create and select Zaps from the opened drop-down menu.

2. On the opened page, click Untitled Zap and Rename. Name your Zap short but clearly, e.g., Add new contact to Google Spreadsheet.

### Step 2. Configure trigger

The second step is to configure the TaxDome trigger: 1. Click Select the event that starts your Zap. Type TaxDome in the search bar and click on it to select. You can select any other application from the list.

2. In the right sidebar, select an event that will be used as a trigger. For example, you have a Google spreadsheet with all your contacts. You want it to update automatically whenever you add a new contact to TaxDome. In this case, you should select the New contact trigger.

3. Connect your TaxDome account. Learn more about the account’s connection in Zapier documentation.

- Click Continue.

- Test the trigger with the sample records. The system will check if the contacts from your TaxDome account are available. Learn more about Zapier testing.

### Step 3. Configure action

The third step is to configure the action in the other application:

- Click Select the event for your Zap to run.

2. Select the app that you want to create a connection with. Select the app in the list (e.g., Google Sheets) or type its name in the search bar and click on it to select.

3. In the right sidebar, select an event (e.g., Create spreadsheet row).

- Connect your Google account (or account of the app you selected). Learn more about the account’s connection in Zapier documentation.
- Click Continue.

6. Select the drive, spreadsheet and worksheet you would like to be automatically updated. 7. For the spreadsheet, prepare the columns’ titles (they should match the fields from adding a contact in TaxDome ), then map them with the fields used in TaxDome by clicking plus at the far right and selecting the appropriate fields (e.g., the Company Name column of the spreadsheet the Company Name field from TaxDome should correspond).

- Click Continue.

9. Test your integration. Learn more about Zapier testing. Values from step #7 will appear in the spreadsheet.

### Step 4. Publish Zap

To make your newly created Zap work, you need to publish it. Click Publish and wait for the popup that tells you that the integration was successful.

The integration status (on or off) will be displayed on the My Zaps page.

Now, all the contacts you add to TaxDome will also be added to your Google spreadsheet.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

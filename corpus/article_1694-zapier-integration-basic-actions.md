---
url: https://help.taxdome.com/article/1694-zapier-integration-basic-actions
category: Run your firm
title: TaxDome actions in Zapier
---

# TaxDome actions in Zapier

Learn how to automate operations with contacts in TaxDome using Zapier actions. Use triggers from other apps to create, update, or find contacts in TaxDome. Here, we will demonstrate how to create an integration between Google Forms and TaxDome via Zapier.

## TaxDome actions, explained

In Zapier terminology, an action is an event that is performed when a trigger has occurred.

To make the magic work, you should select an application to execute some triggers. Then, an event will occur in TaxDome. This is like condition logic: if this (trigger) happened in app A, then that (action) will happen in TaxDome.

The following types of actions are available for TaxDome in Zapier:

- Create account/contact: This will create an account/contact when the trigger is executed.
- Update account/contact: This will update an account/contact when the trigger is executed.
- Find account/contact: This will find accounts/contacts that match the search terms. If the contact isn’t found, it can be created.

Note

 Creating or updating invoices, jobs, or tasks via Zapier is not currently supported. Only account and contact records can be created, updated, or found through Zapier.

Accounts added through automation can be created independently or with contacts. However, to fully utilize an account, it is recommended to be linked to a contact to simplify management and access to client information.

When setting up TaxDome actions, you can use the following fields in contacts: Contact Name, First Name, Middle Name, Last Name, Email, Phone Number, Street Address, City, Province, ZIP, Country, Company Name, and Tags.

Note

 The Tags field is available only for the Create contact and Update contact actions. You can specify only tags existing in your account TaxDome. If a contact already has a tag assigned and another one is specified through the Update contact trigger in Zapier, the existing one will be removed.

This article will explore which actions are available for TaxDome and how to make a Zap with the TaxDome actions. If you are interested in TaxDome triggers, visit the separate article.

The Zapier documentation explains actions and their setup in detail.

Note

 Ensure your TaxDome account is connected with Zapier before creating a Zap.

## Make Zap with TaxDome actions

We’ll show how to create a Zap using a TaxDome action. For example, filling out a form in Google Forms will automatically add a contact in TaxDome. You can choose a different app instead of Google Forms if needed; it’s just an example.

### Step 1. Create Zap

First, you need to create a zap and give it a name:

- Click plus at the top left on the Zapier home page, then Create and select Zaps from the opened drop-down menu.

- On the opened page, click Untitled Zap and Rename. Name your Zap short but clearly, e.g., Add new contact to TaxDome.

### Step 2. Configure trigger

The second step is to configure the trigger:

- Click Select the event that starts your Zap. Type Google Forms in the search bar and click on it to select. You can select any other application from the list.
- In the right sidebar, select a trigger event, e.g., New form response.
- Connect your Google account. Learn more about the account’s connection in Zapier documentation.
- Click Continue.

- Select a pre-created form in your Google account, such as New client registration, with fields from which to add information when creating a contact in TaxDome ( step 3 ).

- Click Continue.

7. Test the trigger with the sample records. The system will check if the forms from your Google account are available. Learn more about Zapier testing.

### Step 3. Configure action

The third step is to configure the TaxDome action:

- Click Select the event for your Zap to run.
- Select TaxDome as an app that you want to create a connection with.
- In the right sidebar, select an action event. For example, you have a Google form your potential clients fill out. You want a new contact with the specified information to be added to TaxDome when filling out this form. In this case, select the Create contact action.
- Connect your TaxDome account. Learn more about the account’s connection in Zapier’s official documentation.
- Click Continue.
- In the Configure step of the sidebar, map the form’s fields to the available TaxDome fields for the new account creation.
- Click Continue.
- Test your integration. Learn more about Zapier testing.

### Step 4. Publish Zap

To make your newly created Zap work, you need to publish it. Click Publish and wait for the popup that tells you that the integration was successful.

The integration status (on or off) will be displayed on the My Zaps page.

Now, when people fill out the form, their data will be automatically added to TaxDome.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

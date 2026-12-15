---
url: https://help.taxdome.com/article/102-how-to-sync-your-email-with-taxdome
category: Reference & support
title: Set up email sync
---

# Set up email sync

Sync your email account with TaxDome to send emails from the web portal and get a shared inbox for each client.

## Step 1. Sync your email provider

To begin email sync:

- Click your profile at the top right.
- Go to Account settings.
- In the Email sync section, ensure that the email address you want to sync is displayed. Type another email address in the field if you want to change it.
- Click Connect mailbox.

In some cases, you’ll be redirected to the email account sign-in page by default. If you’re presented with the IMAP setup screen but are using Gmail or Microsoft, click Back and manually select your provider. For other providers like Yahoo, iCloud, or Microsoft Exchange, choose View all providers to find your email service.

Note

 Proton Mail is unavailable for sync with TaxDome due to their encryption algorithm.

### Find your provider

Skip ahead to your email provider to see step-by-step sync instructions:

- Gmail
- Outlook
- Microsoft 365
- Microsoft Exchange
- Yahoo!
- iCloud
- Zoho
- Other providers (IMAP)
- Get email server details from Outlook

Note

 By default, emails from the past year are synced for all providers. Please check with your provider for a complete list of sync restrictions.

#### Gmail

▶Show instructions

- On the opened page, click Sign in with Google.

- Select your Google account. If you are logged out, enter your email account password (not your TaxDome password). If you enabled two-step verification on your Gmail account, you will be asked for the code sent to your phone.

- Click Continue.

- Click Select all to give TaxDome access to your mailbox, and click Continue.

Your email is now synced, and you will be automatically redirected to TaxDome.

#### Outlook

▶Show instructions

Enter your email account password (not your TaxDome password) and click Sign in. To ensure accuracy, try logging in to your email provider’s webmail first.

If you’re syncing multiple team members’ Microsoft accounts on the same computer, use a separate browser profile (or a private/incognito window) for each account to avoid session conflicts.

Once your email is synced, you’ll be automatically redirected to TaxDome.

Note

When syncing an Outlook email account, you may be prompted to grant admin approval. This is a normal security requirement from Microsoft.

To do this:

- Find the approval request for TaxDome NylasV3 connection in the Microsoft 365 admin center.
- Grant the requested permissions to Read, compose, and send emails—this access is safe and necessary for email syncing to work.

Once approved, you can complete the email sync in TaxDome.

#### Microsoft 365

▶Show instructions

If you’re using a business Microsoft 365 account, you will be automatically redirected to the Microsoft website, and your address will be automatically populated into the email field. Select one of the sign-in options for your Microsoft account.

If you’re syncing multiple team members’ Microsoft accounts on the same computer, use a separate browser profile (or a private/incognito window) for each account to avoid session conflicts.

Once your email is synced, you’ll be automatically redirected to TaxDome. If you encounter the error message Request to mailbox service was not authorized while trying to sync your email address with Microsoft 365, it may be due to two-step verification. If you have two-step verification enabled for your email address, you must generate an app password.

To create a new app password for an app or device:

- Go to the Security page.
- Under Advanced security options, select Create a new app password. A new app password is generated and appears on your screen.
- Enter this app password during email sync.

You can repeat these steps to create an app password for as many apps or devices as you need. Once done, you can sync your email successfully with Microsoft 365.

Note

When syncing a Microsoft 365 email account, you may be prompted to grant admin approval. This is a normal security requirement from Microsoft.

To do this:

- Find the approval request for TaxDome NylasV3 connection in the Microsoft 365 admin center.
- Grant the requested permissions to Read, compose, and send emails—this access is safe and necessary for email sync to work.

Once approved, you can complete the email sync in TaxDome.

#### Microsoft Exchange

▶Show instructions

- Click View all providers in the list.
- Select Microsoft Exchange.
- Enter your email address and your email account password (not your TaxDome password). If your Exchange username is different from your email address, select Use different Exchange username and enter it.
- Click Next to start the sync.

#### Yahoo!

▶Show instructions

If you use Yahoo!, go to your account security settings before you can sync your email:

- Go to yahoo.com and click your name at the top right.
- Select Manage your account.
- Go to the Security tab.

- Click Generate app password.

- Type TaxDome and click Generate password. Then, copy the password and close the pop-up.

- Enter the app password you’ve just created, then click Log in.

#### iCloud

▶Show instructions

Before you sync iCloud, create an app-specific password:

- Go to the Apple ID page.
- In the Sign-In and Security section, select App-Specific Passwords.
- Click Generate App-Specific Password, enter the password label and click Create. Copy the password and click Done.

- Enter the password for your email, then click Log in.

Your email is now synced, and you will be automatically redirected to TaxDome.

#### Zoho

▶Show instructions

- Click View all providers in the list.

- Select IMAP to enter the settings manually.
- Provide the following information:

- Your email address
- Password: Your email account password. To check it, log in to your webmail
- IMAP Host: imap.zoho.com; Port 993
- SMTP Host: smtp.zoho.com; Port 587

- Click Log in to start the sync.

Note

 For IMAP-connected accounts, the sender name recipients see is being updated gradually. Once the update reaches your firm, recipients see the first and last name from the TaxDome account of the team member who connected the mailbox. Until then, the sender name comes from your email provider’s settings.

#### Other providers (IMAP)

▶Show instructions

If your firm’s email provider isn’t listed in TaxDome’s email provider options, you can still sync it manually. To sync it:

- Click View all providers in the list.

- Select IMAP to enter the settings manually.
- Provide the following information:

- Your email address
- Password: Your email account password. To check it, log in to your webmail
- IMAP Host and Port: Obtain these from your email provider or click Autodetect settings
- SMTP Host and Port: Obtain these from your email provider or click Autodetect settings

If automatic detection fails, please contact your email provider for the correct server settings.

Important

You must provide the IMAP and SMTP settings. Without them, you will not be able to send emails, even if the email account is connected.

- Click Log in to start the sync. You can find example settings for various email providers online.

Your email address is now synced.

Note

 For IMAP-connected accounts, the sender name recipients see is being updated gradually. Once the update reaches your firm, recipients see the first and last name from the TaxDome account of the team member who connected the mailbox. Until then, the sender name comes from your email provider’s settings.

#### Get email server details from Outlook

▶Show instructions

If you’re using Outlook, you can get your email server details by following these steps:

- Open your Outlook email, go to File, select Info, then click Account settings…
- After selecting Account settings from the list, select the correct email address, then click Change.
- Copy the server information from the POP and IMAP account settings pop-up. Your Incoming mail server is your IMAP server, and Outgoing mail server is your SMTP server.
- To find out the mail server port numbers, click More settings, then go to the Advanced tab. Copy the IMAP and SMTP values in Mail server port numbers.

### Sync more than one email

You can sync one email per TaxDome user. However, if you use several emails in your business, you can add your other email account to your primary email. Check the instructions for the popular providers below:

- Gmail
- Outlook.com (Microsoft has removed the ability to connect new accounts to Outlook.com from May 10, 2021)
- Yahoo!

## Step 2. Configure sync settings

When the sync is completed, you can manage the connected features under the Email integration section of your account settings:

- Automatically save attachments
- Allow team members to reply to clients on your behalf
- Manage your email signature (WYSIWYG or HTML format)

## Step 3. Ensure client emails appear in TaxDome

For a client’s emails to surface under the Email tab on their account, the Email sync toggle on each linked contact must be turned on.

Note

Turning on the Email sync toggle only affects what shows up in TaxDome. Clients still receive and read emails in their own inbox—not in the client portal.

## Step 4. Check sync status across the team

Firm owners and admins can monitor the email sync status for each team member. To do so:

- Go to Settings > Team & Plans > Team members from the left menu bar.
- Review the email sync status for each team member.
- Hover over the Sync stopped status to see why syncing stopped: external issue or manual action.

Note

You can also check team members’ email sync statuses from a client account: open a client account, go to the Communication tab, and click the link in the Emails section.

## Resync your email manually (force sync)

If your email synchronization is not working properly, you can manually trigger a full resynchronization. This feature initiates a complete background sync of your mailbox.

To manually force a sync:

- Click your profile at the top right.
- Go to Account settings.
- In the Email integration section, click Force sync.

TaxDome starts a full sync in the background. This may take some time depending on the size of your mailbox.

## Stop email sync

You might need to disable email sync if your firm changes communication methods (e.g., an email address is changed). You can stop email sync at any time. To do this:

- Click your profile at the top right.
- Go to Account settings.
- In the Email integration section, click Disconnect mailbox and confirm this action in the pop-up.

You can sync another email or reset email integration if you need to.

Important

 Unsyncing your email address means that any pipeline automations involving email sending will no longer work.

## Handle sync notifications

You may encounter the following email sync notifications:

- If email sync isn’t enabled: “You have not synced your email account with TaxDome so you won’t see notifications about mail sent your email account.”
- If email sync is stopped: “Your email has stopped syncing with TaxDome. To avoid missing important messages, reset email integration in your profile settings.”

---

## Reference: Email sync statuses

| Status | Description |
| Not synced | Email sync has never been set up for this account. |
| Sync stopped | Email sync was previously set up but is no longer working. Hover over the status to see details. |
| - | The email is connected and the sync is working. |

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

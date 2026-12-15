---
url: https://help.taxdome.com/article/127-multiple-logins-profile-access
category: Work with clients
title: Contact settings (login, notify, email sync, signatory)
---

# Contact settings (login, notify, email sync, signatory)

TaxDome provides flexibility in your CRM, in the same manner as your clients are set up in the real world. Each account can be linked to multiple contacts and each contact may have multiple emails. When creating an account or importing clients, you can set up the permissions and notifications. Additionally, you can update the permissions in bulk at any time in the future. This article will outline how to set up access and notifications for each contact’s email within each account.

## Contact settings, explained

Contact settings control the basic permissions and notifications for your client interactions:

- Login defines if the client has portal access.
- Notify defines if the client will receive system notifications and which ones.
- Email sync defines if you will receive emails from clients inside TaxDome.
- Signatory defines whether the contact can sign proposals and engagement letters or recurring invoices.

Each client account can be linked to multiple contacts, but you can configure contact settings for each linked contact separately. This allows you to provide portal access and other settings to specific contact linked to the client account without giving it to the other contacts. Contact settings are always linked to contact email, so if your contact has two or more emails, you can select different settings for each.

You can access contact settings:

- In the Info tab of a client account
- When creating a new client account
- During client list import
- In your account list

Tip

 You can also update contact settings in bulk.

Open the account, tap the three dots, then select Edit. On the Contacts step, you’ll find these toggles for each linked contact and can enable or disable them as needed.

## Login, explained: manage portal access

When Login in the Info tab of the client profile is selected, the contact can access the TaxDome client portal. Usually, when you select the Login checkbox, you may want to send the invitation to the client. However, you can select Login but choose to invite the clients later. The account is then marked as Invite pending until the client accepts the invitation.

You can configure your portal to allow certain actions —such as viewing, signing, uploading documents, paying invoices and completing client requests—without requiring portal access.

### Enable portal access

You can select Login in the Info tab of the client account page to give portal access to the person to whom this email address belongs.

What this does:

- The user gets an invitation to the TaxDome client portal by email.
- Once they accept the invitation, they can sign in to the client portal.

Once you’ve added portal access to a contact’s email address, you are prompted to send an email invitation to that user. When you click Send, TaxDome sends the person an activation request by email. To activate the account, the person accepts the request and creates a password. The new user is then automatically linked to the account. Each user has their own login credentials for an account.

Tip

 To select Login but send the invite later, update contact settings from the account list.

### Remove portal access

If someone no longer wants access to an account, go to the Info tab of the account profile and clear the Login checkbox next to the user’s email address. The account stays intact; however, the user will no longer be able to access it. You can invite them back anytime by selecting Login again.

## Notify, explained

The Notify setting in the Info tab of the client profile helps manage the system notifications sent to the specific client. It also affects bulk emails—contacts with Notify off are not selected by default when sending emails in bulk.

### Select which notifications clients will receive

Decide which notifications the user should get by clicking the three dots to the far right of the email address, then selecting Notification preferences.

Note

 Notification preferences are only accessible when Login and Notify are enabled for the contact.

What the toggles mean:

- Documents: File upload: Notifications about new firm-uploaded documents
- Documents: Signature requests: Requests for documents pending signature Reminders about documents pending signature
- Documents: Approvals: Requests for documents pending approval Reminders about documents pending approval
- Messages and client tasks: Notifications about new messages, including client tasks Notifications about new replies in chat threads
- Proposals: Request for new proposals Reminders about pending proposals
- Organizers: Requests for new organizers Reminders about pending organizers
- Invoices and payments: Requests for new invoices Reminder about pending invoices Confirmations for invoice payments Notifications about refunds issued
- Client requests: Requests for new client requests Reminders about pending requests
- Transactions: The user will receive a weekly reminder email every Monday at 9:00 AM (in their time zone) with unanswered transaction questions.

## Email sync, explained

When this is enabled, you and your team can see and reply to the client’s emails right from TaxDome.

What this does:

- If Email sync is enabled, the Email tab appears under the Communication tab in the client account.
- All team members see all emails received from that address in the Inbox+ section and in the Communication tab of the account profile and can reply from TaxDome.
- All history between your synced emails and the contact’s emails will automatically populate on TaxDome.
- If Automatically save attachments is enabled, all future emails with attachments will automatically save the documents to the Docs section of the account.

Tip

 Select Email sync for future clients who don’t yet have portal access (their Login checkbox is still cleared), so you can receive emails from them, too.

## Signatory, explained

Signatory defines whether the contact has authority to sign proposals and engagement letters or recurring invoices. When enabled, contacts can sign proposals, enter payment details for invoices included in proposals, and sign recurring invoices with payment details.

This setting is useful when you have multiple contacts linked to an account but only want specific contacts (such as primary account holders) to have signing authority.

Find out more about how signers work in proposals.

## Update contact settings in bulk

Updating contact settings in bulk streamlines client management and saves time. This way, you can modify settings for all contacts linked to your selected accounts. To update contact settings in bulk, go to Clients > Accounts from the left menu bar and follow these steps:

- Choose the clients by selecting checkboxes to the left of them.

2. Click More actions and then select Edit login, notify, email sync.

- Select an action from the drop-down to the right of each setting:

- Do nothing: The setting will not be updated.
- Enable for all contacts: The setting will be enabled for all contacts linked to the accounts.
- Login: Enabling Login allows you to select the Send invitations checkbox and add a message for the invitation email (optional).
- Notify: Enabling Notify allows you to toggle on Customize notification preferences and select the system notification types your clients will receive (optional).
- Disable for all contacts: The setting will be disabled for all contacts linked to the accounts.

Once done, you will receive an Inbox+ notification with a brief report on the bulk update result and a list of errors (if any).

## Check which clients have portal access

You can check whether your clients have portal access and view their Login, Notify, and Email sync settings by going to Clients > Accounts from the left menu bar.

The ID column in your client list indicates whether at least one contact linked to the account has portal access. Statuses are color-coded so you can identify them at a glance in your accounts list:

- Green means Has login: at least one user on the account can log in.
- Yellow means Invite pending: Login is checked, but the client hasn’t accepted the invitation yet.
- Gray means No login: no one on the account can log in to the portal.

The Notify and Email sync columns indicate whether the setting is enabled for at least one contact linked to the client account.

Note

 If you don’t see these columns, customize your client account list to display them.

## Add multiple email addresses

Because a contact is a person, it’s natural that one contact might have several email addresses (personal, work, etc.). By default, each contact has one email address field, but you can manually create extra CRM fields or add ones while you’re creating new contacts manually or importing them.

In the account profile, open the Info tab, then review the Contacts section. Here, you can view all email addresses and phone numbers for the contacts linked to the account. If you want to add email addresses that aren’t listed, either add another linked contact or add another email address to the contact that is already linked.

Follow these steps:

- Create custom CRM email fields to store the additional email addresses.
- Update the existing contact to include an additional email address.
- Select Login, Notify or Email sync for the email address if needed.

## Notifications and emails for clients with a pending invite

If you’ve turned on contact settings for a contact linked to an account, but they haven’t yet activated their account, they’ll still receive TaxDome email and system notifications:

- All regular email you send from TaxDome will go out to the recipient regardless of whether their account is activated or not. You also can receive Inbox+ notifications about new emails from that contact linked to the account (set this up in your Notification settings ).
- All system notifications will go to the contact’s email address and will include the Account activation banner at the top of the email until they have activated the account.

You can always resend an invitation.

## Change an email address for a client

When a client’s email address changes, add their new email address as if they were an additional user. Don’t remove the old email address right away. Instead, follow these steps:

- Update the client contact to include the new email address instead of the old one.
- Select the Login checkbox and wait for the user to accept the invitation sent to the new email address, so that they don’t lose access to their account.
- Once the client has accepted the invite, delete their previous email address from the Unlinked emails section by clearing Login.

Tip

 If you change the email address before the invited person clicks the invitation link, it’ll be deactivated for security reasons. A new invitation email will be sent to the updated email address.

## Switch between accounts in the client portal

Clients linked to several accounts can switch between them anytime by clicking on the to-dos in the other accounts at the bottom of the Home page or by selecting the other account from the top right of the page.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

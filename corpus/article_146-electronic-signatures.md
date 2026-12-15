---
url: https://help.taxdome.com/article/146-electronic-signatures
category: Work with clients
title: Request e-signatures for documents
---

# Request e-signatures for documents

E-signing documents is just as legally binding as signing them by hand. Once a document has been signed, it is considered final and cannot be altered. With TaxDome, you can indicate where you want e-signatures, insert fields for the taxpayer and their spouse, add knowledge-based authentication (KBA) or QES/AdES, turn on reminders—and more! Your clients can sign documents regardless of whether they use the client portal.

Tip

 When requesting e-signatures on completed tax returns, you can use tax return delivery to combine document review, signatures, and payment in one guided client flow.

## Before you start

To proceed with the signature request:

- Make sure your document is a PDF file.
- Make sure the doc has Client can view permission level. If it hasn’t, move the document to the folder with Client can view permission level or grant the client individual permissions.
- Decide whether you want to allow your clients to sign documents without logging in. If yes, disable the Require login for e-signature toggle. Those who don’t use the client portal can sign docs per your request, regardless of this setting.

## Request e-signatures from clients

To request an e-signature from a client, follow these steps:

You can request e-signatures either directly from the document viewer or from the document list. To request it from the document viewer, click the Request signature icon in the top-right corner, or select Request signature from the three-dot menu.

To request it from the document list:

- Click the three dots to the far right of the document name, then select Request signature.

- Choose the signer in the Signers list or apply a signature template. You can select any contacts linked to the account or add a third-party signer.
- Drag and drop the e-signature field. If needed, hover over one of the field corners and resize the signature field.
- Сlick Send. For details on the signature request menu, go to the subsection below.

After sending the signature request, you can open the document to view where the signature fields have been placed.

After uploading a document via the Windows app, click Request signature in the file actions menu. This opens the signature request page in your browser, where you can choose signers, add signature fields, and send the request.

Note

 This action is visible for documents in folders with the Client can view![image](https://assets.taxdome.com/help/225-how-do-i-prevent-clients-from-making-changes-to-docs-seal/225-how-do-i-prevent-clients-from-making-changes-to-docs-seal_1.png?v=1796914175153) access level.

## Signature request menu

You have various options when requesting an e-signature, which we’ll describe in more detail below:

a. Require KBA /QES/AdES: add the KBA authentication method (for your US clients only) or QES/AdES signature (for your EU clients only). If QES/AdES is selected, the following flow differs as described in the detailed article.

b. Template: if you’ve created signature templates to save time with frequently used forms, here is where you can select one.

c. Signers: select a signer for whom you want to add signature fields. There are two sections:

- Online—contacts who can sign online. They can also sign in person via TaxDome Kiosk. Exception: contacts shown with a pencil icon in this section are guest signers (added by email, no TaxDome login)—they can sign online but not in kiosk.
- TaxDome Kiosk—contacts without an email address. Since they can’t receive a signing link, they can only sign in person via TaxDome Kiosk.

Note

 Any contact linked to the account can sign a document they’ve been added as a signer for, regardless of their signatory authority setting—that setting only applies to proposals and recurring invoices.

Click a signer name, then drag and drop the signature fields below. Click X to the right to delete a signer.

d. Add signer: select the account’s contacts to sign the document or add a new signer using their email address.

e. Signature fields:

- Signature: use this for an e-signature by a client or firm representative. Each signature field contains the signature, date and time of signing.
- Initials: use this whenever you need the client or firm representative to add their initials.
- Date signed: this field is populated when the client signs the document, and the firm representative will see it in the TaxDome server timezone. In the firm representative fields, dates appear when documents are sent to clients. Dates cannot be edited.
- Text: request or add extra information: To request additional data, place the field where you want it to be, then click on it to edit. To add info, place the prefilled field where you want it to be, then click on it to edit.

Note

 The appearance of content inside fields (such as signatures, initials, dates, and text) can’t be customized. Only the size can be adjusted by dragging the field corners.

f. Date format: select the date format for e-signatures. If not set manually, the default date format is used.

g. Reminders: toggle this on if you want an email notification to be automatically sent to the client if they don’t sign on time (details below ). Reminders will include text from the next field—Message for client.

h. Message for client: This message will replace the default text in the email system notification sent along with the signature request. This email won’t be accessible to you after you send the request. To reuse it, consider adding it to the signature template.

i. Add shortcode: these are codes that are automatically replaced with key information in the Message for client field, such as the recipient’s name, address, account name or date (read more about shortcodes ).

j. Send: click here when the document is ready to be signed.

k. Save: save your changes without sending the document: all added fields are saved, and the document is visible under the Docs tab in the Signatures section. You’ll still be able to review the document and add or delete fields. The document isn’t visible to the client until you hit Send.

## Request e-signatures from third parties

If your client doesn’t use the client portal, or if you need someone else (e.g., someone with a power of attorney) to sign the document, requesting their signature is also possible. When you need to add signers, follow these steps:

- Click Add signer under the Signers list. Select New signer.
- Enter their First name, Last name (optional) and Email address.
- (optional). If they need portal access later, enable the Create new contact toggle. If you want to add any contact details, expand the Contact info section and fill in the field you need.
- Click Confirm. This will add them to the Signers list. Request their signature as if they were just another contact linked to the account.

When you request a signature from a non-client, the signer receives a unique link via email. The link will be valid for 7 days. They will be able to sign by clicking it, no authorization is needed.

## Add firm representative’s e-signature

Most documents need to be signed by one or more tax preparers. If you need several company reps to sign, add fields for them and edit them indicating each team member’s name.

 When requesting an e-signature from a team member, select Me in the Choose signer drop-down. The available fields are:

- Signature: Your name appears by default, but you can change it. If you need more signature fields for firm reps, add more, then edit the names.
- Initials: By default, the selected initials appear, but you can edit the field as needed.
- Date: This field is automatically populated when the document is sent to the client.
- Text: Add your firm’s name, address or any other necessary details.

Tips:

- If you need to change your name or initials, click and edit the field.
- If a signature field is added for a firm rep, and the document hasn’t been sent to the client, the field can be edited or deleted by any team member. with access to the client’s account documents
- Once you send the document to the client, the document is considered signed by your firm, and the client can see this (excluding QES/AdES signatures).
- If signature fields for firm reps are added, and the document hasn’t been signed by the client yet, you still have time to cancel the e-signature request if needed.
- The document’s audit trail shows who created each firm rep’s signature field in the document.

## Remind clients to e-sign documents

Whenever you send something with an action item to a client, they are notified. All users linked to the account—with Notify toggled on—receive an email notification. Check if notifications are on by checking the Notify column in the accounts list.

Tip

 Remember that the link with the signature request sent via email will expire in 7 days. To ensure a seamless process, remind your clients to act promptly. Alternatively, let them know they can always access and sign the request directly through the Client Portal, where there’s no expiration date.

If recipients take too long to respond, or if they forget to do so, you can:

- Manually resend a notification about the pending document
- Set up automatic reminders

### Manual reminders (resending)

To resend a signature request from the document viewer, click the Resend signature request icon in the top-right corner, or select it from the three-dot menu.

To resend it from Signatures subtab, click the three dots to the far right of the document and select Resend.

What happens:

- An additional email message is sent to the client
- A notification about the document pending e-signature is moved to the top of the client’s to-do list

### Automatic reminders

Clients receive an email notification when you send them a document to e-sign.

If you toggle on Reminders while requesting an e-signature, additional emails are sent to the client if they don’t e-sign the document within a specified time frame.

Once you toggle on Reminders, make your selections:

- Days until next reminder: set the reminder to go out after a specified number of days if the document has not been e-signed by all signers. By default, a reminder is sent three days after the e-signature has been requested.
- Number of reminders: set the number of reminders that go out to the client. By default, the client receives only one reminder email.

Reminders stop when:

- The set number of reminders have been sent
- The document has been signed by all signers

The Reminders option can be toggled on and off at any time by opening the document pending signature (even if one of the signers has e-signed it). To do it, open the client profile and switch to Docs > Signatures. In the Signatures subtab, find a document and click its name. Then, click Show signers and update the reminder settings. Remember to click Save when you make changes.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

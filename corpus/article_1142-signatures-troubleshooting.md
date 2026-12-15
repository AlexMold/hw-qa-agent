---
url: https://help.taxdome.com/article/1142-signatures-troubleshooting
category: Reference & support
title: E-signatures troubleshooting
---

# E-signatures troubleshooting

Here, we’ll provide solutions to potential problems you may encounter when using our signatures feature, ensuring a seamless experience for you and your clients.

## I can’t request a signature

If you ever find yourself unable to request a signature from a client, it’s likely because you uploaded a document to the folder with an incorrect access level. The Request signature option is available only in folders with Client can view![image](https://assets.taxdome.com/help/1142-signatures-troubleshooting/1142-signatures-troubleshooting_1.png?v=1796914174619) access level and won’t appear in folders with Client can view and edit![image](https://assets.taxdome.com/help/225-how-do-i-prevent-clients-from-making-changes-to-docs-seal/225-how-do-i-prevent-clients-from-making-changes-to-docs-seal_3.png?v=1796914174619) access level.

To resolve this issue, follow these steps:

- Go to the Docs tab for your selected client.
- Locate the document for which you want to request a signature.
- Click on the three dots located to the far right and choose Move.
- Select a folder with the Client can view access and click Move.
- Once you’ve moved the document to the appropriate folder, find it there, click on the three dots again, and select Request signature.

Now, you can easily resolve the issue of being unable to request the signature from a client.

## I can’t find a contact in the list of signers

If you don’t see the specific contact in the Signers list when requesting a signature, it can only mean that the contact is not linked to the account.

To resolve this issue:

- If this contact is added to TaxDome, go to Clients > Contacts and link it to the account. Then, the contact will appear in the Signers list.
- If this contact is not added to TaxDome, you can immediately add it when requesting a signature.

## The signature field is not appearing for one of the contacts (for a married couple account)

When spouses share a computer to access TaxDome and save their login credentials, it is essential to handle document signatures correctly to avoid confusion. Typically, you add a signature field for each contact and send documents accordingly. However, a common issue arises when one spouse logs in with the other’s saved credentials, signs the document and saves it. When the other spouse tries to log in, they don’t see the signature field, resulting in confusion. To check the signature status, follow these steps:

- Go to the client’s TaxDome account and click the Docs tab.
- Select the Signatures subtab.
- Hover your mouse over the status of the document to see which email address has been used for signing and which is still pending.
- If one spouse has already signed the document using their email address, the other spouse’s email address will appear as Pending.

In this case, the client won’t be able to add their signature because the signature field has already been completed. You can tell them to log into the correct account and sign their fields or start the signing process from the beginning.

## The wrong name is showing in a completed signature field

When spouses share a computer, the name in a completed signature field can be autofilled from the other spouse’s saved browser session, resulting in the wrong name appearing. This can be fixed without voiding or restarting the signature request: the signer can click directly on the name field and type over it to enter the correct name.

For step-by-step instructions the client can follow, see Editing your e-signature.

## Can’t request a signature for one of the contacts while filing a joint return

If your clients file a joint return as a married couple, you may encounter a situation where you want to request their signatures but see only one of them in the Signers list.

This happens because one of the signers is not added as a contact to the portal, or their contact is not linked to the account. To resolve this issue:

- If this contact is added to TaxDome, go to Clients > Contacts and link it to the account. Then, the contact will appear in the Signers list.
- If this contact is not added to TaxDome, you can immediately add it when requesting a signature. You may also send a signature request to them by email, without adding them as a contact.

## One of the spouses doesn’t have email address to e-sign joint returns

If only one spouse has an email but both need to sign a joint return, plus addressing provides a simple solution. Learn more about using plus addressing for e-signatures in this article.

## Both contacts share an email address but only one signature field appears

When two contacts linked to the same account share the same email address and both have signatory authority enabled, only one signature field will appear. TaxDome identifies signers by email address, so two contacts with the same email are treated as one signer.

To collect signatures from both, each contact needs a unique email address. If they share one inbox, the plus addressing method provides a simple workaround. Learn more about using plus addressing for e-signatures.

## I need one of the contacts to sign the document once again

Let’s say you’re filing a joint return for a married couple. They both signed the document you sent them. However, you’re dissatisfied with the quality of one of the signatures. In this case, you can’t just request the signatures for this document once again because the document is already signed by both sides, it’s in the final state.

To resolve this issue, you should replace the initially signed document with its copy without signatures. Both contacts will need to sign this document again. So, please remind them to be careful.

If the issue is connected not with the signature quality but with the failed KBA, read the corresponding article section.

## Can’t cancel a request once a signer has already signed, or it stays “Pending signature” after the client signed offline

Once a signer has completed their signature, Cancel is no longer available for that request—use Void instead.

If the client signed on paper or in your office, the e-signature request on TaxDome’s side is still open, so the document keeps showing Pending signature until you resolve the request.

Either way, void the e-signature request to close it and preserve the audit trail. If the client signed offline, you can then upload the offline-signed copy to the client’s account.

## Cancel signature request does nothing for a tax return delivery document

A signature request sent as part of a tax return delivery can’t be cancelled from the documents list. On the Tax return delivery page, click the three dots next to the delivery, select Manage signature request, then Cancel. You can also edit, void or cancel the delivery’s signature request there.

## ”Unfortunately, there are no questions available to verify your identity for the social security number provided”

If your clients encounter the error message: ” Unfortunately, there are no questions available to verify your identity for the social security number provided,” it means that our KBA provider couldn’t gather enough data from credit bureaus or public records to create the required set of five questions based on the SSN you provided. This typically occurs when your clients’ financial activity hasn’t been substantial enough in the public eye to generate the verification questionnaire.

As of now, there isn’t a direct workaround for this issue. To provide a compliant e-signature remotely, clients may need to follow these steps:

- Print the required forms.
- Sign the printed forms by hand.
- Scan the signed forms back into the system.

This process allows them to provide their signature while adhering to the necessary compliance standards, despite the SSN verification error.

## How does someone sign a document as a POA for a client?

In case of the client’s death or disability, you can make a POA (power of attorney) to sign a document on behalf of your client. To do so, request a signature and add the POA as a signer using their email address. If you need them to act for your client more in the future, please add them as a contact.

- Add the POA as a contact within the client account.
- Make sure signatory authority is enabled for the contact.

## Getting a “PDF is corrupted” error

Some PDF files are corrupted and TaxDome can’t handle them. They may open normally on your desktop viewer but cannot be viewed or prepared for e-signature on TaxDome. Here’s an easy fix:

- Open the corrupted file in Adobe Acrobat Reader DC. You can get the application for free here in case you don’t already have it installed.
- Select File, then Save As… to save your file as a new one.
- Upload your newly created file to TaxDome again.

## I don’t see an option to set up a signature while uploading a document to the Windows app or printing from another app

In the Windows app (v3), toggling on Request client signature was part of the upload dialog, so you set it up before the document finished uploading. In v4, upload happens first—use Request e-signatures or Config & Send afterward, from the file’s actions in the app.

## Grant support team access

Before contacting the support team, grant them access to the web portal in advance so that they can perform some action as if they were owners of your firm. It allows the support team to quickly resolve issues by performing actions on your behalf, saving you time and ensuring efficient troubleshooting.

- Go to Settings > Firm Settings from the sidebar menu.
- In the Editor access section, toggle on Allow support team to log in with owner-like permissions.
- (Optional) Set the time this permission is valid. By default, access is given for one month, but you can increase or decrease it.
- Click Save.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

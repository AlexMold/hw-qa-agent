---
url: https://help.taxdome.com/article/windows-app-v3-features
category: -
title: Windows app (v3) features
---

# Windows app (v3) features

The Windows app (v3) is the previous version of the TaxDome desktop app. This article covers all features available in v3.

Important

 The Windows app (v3) will be retired soon. To continue working without interruption, switch to the new Windows app as soon as possible. Switching takes about 5 minutes and does not affect your data. See Upgrade to the new Windows app FAQ for steps and answers to common questions.

Compatibility: Windows 10 64-bit, Windows 11 64-bit, Windows Server 2022 (including virtual servers and remote networks).

## Upload documents

- Click + NEW on the top left of the page, select File Upload, then choose the files.
- Select the client account to which you wish to upload the files.
- Click UPLOAD FILES.

## Document actions in the app

### Link to job

You can link documents to jobs from the Windows app. There are two options:

- When uploading a document, turn on the Link to job toggle, then select the job from the list.

- Right-click a file on your TaxDome Drive, select Link to job, then choose a job from the Select job dropdown, and click Link.

### Request signature

- Upload the doc to the TaxDome Windows app (for help, see the demo above).
- Select the client account the doc is for.
- Select a folder with Client can view access to which you want to upload the doc, then toggle on Request client signature. The new window for signature will open.
- Either choose the signer manually (this could be the client or a firm representative) in the Choose signer drop-down, or apply a signature template.
- Add as many e-signature fields as are needed for each form.
- Click SAVE. Once the document uploads, an email is sent to the client with a link to the doc pending e-signature, and the document becomes visible in the Signatures subtab of their Docs tab.

Note

 The Require KBA toggle will not be visible if Show KBA verification is disabled in firm settings and there is no available firm balance.

### Request client approval

Request approvals from the TaxDome Windows desktop app as you upload prepared documents and forms.

To request approval on prepared documents and forms:

- Upload the doc to the TaxDome Windows app by clicking New > File upload.
- Select the client account the doc is for.
- Select a folder with Client can view access (learn more about access ) to which you want to upload the doc, then toggle on Request client approval.
- Click Upload files.

### Lock to invoice

If you’re using the TaxDome Windows app to upload a file, you can also lock it to an invoice:

- Select the top-level folder with Client can view access.
- Toggle on Lock document to an unpaid invoice, then select the invoice you want to lock the document to, or click CREATE INVOICE to create a new one, then click CHOOSE.
- Click UPLOAD FILES to upload the document you are locking to the invoice.

## Print to TaxDome

After the desktop application is installed, you will have a TaxDome printer driver. You can print to TaxDome from any Windows application using the Print to PDF feature: select File, go to Print, select TaxDome as the printer, and click Print. The TaxDome application will launch and the document will be added.

Note

 For UltraTax SaaS environments, contact your Thomson Reuters account manager to install the TaxDome application in your environment before using the virtual printer.

This way you can send documents from tax software such as ProSeries, Lacerte, Drake, Prosystems FX, ProConnect, and others directly to TaxDome. For example, to send documents to TaxDome from ProSeries:

- Go to the File menu and select Print Options.
- In the Print Center window, select Printer, PDF, and DMS Setup inside the Global Print Options section, click Change, then select the TaxDome printer.
- Click OK.

Now you can print your prepared documents to TaxDome:

- Open the document you have prepared for the client, go to the File menu, then select Print.
- In the Print This Client section, make sure the Printer checkbox is selected.
- Click Print.

Tip

 If your document from ProSeries splits into two parts when you print it, save it locally as a PDF and then upload it to the TaxDome app from your local computer.

## Manage docs via TaxDome Drive

### Upload, copy, and move files

Folders and files are marked with a sync status icon:

| Icon | Status | Description |
| | Synced | The file or folder is downloaded to your desktop and synced with the TaxDome portal. You can edit these files even while offline. |
| | Not synced | The file or folder is stored in the TaxDome portal only. Open the file to sync it. |
| | Uploading | The file or folder is being synced with the TaxDome portal. Make sure you are connected to the internet. |

You can create top-level folders and subfolders inside them. Documents are uploaded into any of the subfolders or the top-level folders.

- When you create top-level folders, they are created with the Private access level. Learn more about access levels.
- You can rename and delete documents and folders except for the default folder with the Client can view and edit access level.
- You can move files between folders (e.g., from Private/Docs to Firm docs shared with client/2020).
- You cannot upload documents directly to account folders or create folders inside those.
- When uploading folders with documents, your original folder structure carries over.

Note

 If you get an error message in File Explorer when editing your folders, reload the File Explorer window to fix the problem.

Important

- You cannot upload folders with names that contain commas or periods.
- You cannot move documents or folders from one client account to another. You can copy them from one account and paste them into another.
- You cannot upload zip archives to TaxDome Drive. Use the web app if you need to upload zip archives.

### Upload files in bulk via Drive

With TaxDome Drive you can upload many documents into several client accounts at once:

- Create a folder on your computer that contains a subfolder named to match the account name in TaxDome. Replicate the folder structure you use in your TaxDome accounts.
- You can create new folders in TaxDome Drive—any subfolders inside them automatically inherit the Private access level of their parent folder.
- Place the documents in your local folders. Documents cannot be stored directly in account folders—they must be placed inside subfolders.
- Copy your local account folders onto TaxDome Drive.

### Perform drive quick actions

Right-clicking a file in TaxDome Drive gives you the following actions without opening a browser:

- Link to job: Select a job from the drop-down and click Link
- Mark as read for client: Removes the New badge and the notification in Waiting for action
- Open in web: Opens the document in the web portal
- Seal document: Prevents the client from deleting, editing, or moving the file
- Request signature: Opens the signature request window to place fields and send

### Handle sync errors

Sometimes while copying files to TaxDome Drive you may encounter errors. Files with errors are marked with an icon:

| Icon | Status | Description |
| | Attention mark | File extension is not supported, or it’s a zip archive. |
| | Red block mark | An unexpected error occurred, though the file extension is valid (e.g., the file is corrupted). |

To resolve an issue:

- Click the notification at the bottom right of your screen, or click the Sync issues link inside the app (displayed only when there are uploading issues).

- Review the list of files with error descriptions and action buttons.

Depending on the error type:

- Click Unpack to upload a zip archive as a folder, or Remove to delete it.
- Click Remove for files with an unsupported extension.
- Click Retry to repeat uploading if an unexpected error occurred. If the problem persists, remove the file.

Note

 Removing a file while handling errors moves it to the Windows Recycle Bin, where you can recover it.

### Show archived accounts in Drive

By default, archived accounts are hidden in TaxDome Drive. To show them: click the three dots at the top right of the TaxDome application, then select Show archived accounts.

### Connect TaxDome Drive

Once you launch the application and sign in, you are prompted to create the drive. Click Yes to set up a connection.

Note

 The installation may take several minutes.

If you click No, you can connect later: click the three dots at the top right and select Connect TaxDome Drive.

Open File Explorer. TaxDome has now been added as a drive under This PC. You can view all of your TaxDome client documents, copy them to folders, and drag-and-drop them where you need to.

Note

 You can use TaxDome Drive only when you’re logged on to the application.

### Disconnect TaxDome Drive

There are two ways to disconnect TaxDome Drive:

From the app:

- Open the TaxDome application.
- Click the three dots at the top right and select Disconnect TaxDome Drive.

From the system tray:

- Right-click the TaxDome application tray icon.
- Select Disconnect TaxDome Drive.

## Create client accounts

Accounts can be created by a firm owner, admin or any employee with access rights to manage accounts.

- Start the uploading process in one of the ways described in this article. Then, select the Create new account link at the bottom of the selection field.

- Select the account type (individual or company) and fill the name fields.

- In the Link contacts field, either link an existing contact or create a new contact by clicking Add contact at the bottom of the window: enter the first, last and contact name of the person associated with the account, then add their email and click Add.

- Click Create.

Important

 For first and last names, avoid using special characters that can’t be used in Windows directory names. For example, avoid using punctuation marks or special characters, such as the colon (:), double quote (”), forward slash (/), backslash (), vertical bar or pipe (|), question mark or asterisk (*). If your folder names contain special characters, you won’t be able to access your files via the TaxDome drive.

## Bulk upload

The bulk upload tool lets you upload many files to multiple client accounts at once, with per-file client and folder selection. See this article for full instructions.

## File actions

### Scan to TaxDome Drive

Scan paper documents directly into a client folder in TaxDome Drive using the right-click scan feature.

- With the app installed and TaxDome Drive connected, navigate to the client account in File Explorer, then right-click the folder where you want to save the scanned files.

- Click Scan. The document is scanned, converted to a PDF, and saved to the chosen folder.

If you want to scan more pages, click Scan next. When you’re done, click Cancel.

Note

 For proper scanning, your scanner must be compatible with WIA or TWAIN drivers.

### Right-click “Send to TaxDome”

Right-click any file or folder in File Explorer and select Send to TaxDome to open the upload dialog.

- In File Explorer, right-click the file and select Send to TaxDome.

- Select the client account and folder, then click Upload files.

### Drag-drop to app window

Drag files or entire folders from File Explorer directly onto the TaxDome app window to open the upload dialog.

## Change language settings

The default language in the TaxDome Windows app is the same as the language you have set in your operating system. If you prefer to use a different language, you can change it anytime.

- Click the three dots at the top right of the app screen.
- Select Language.
- Select the desired language from the list and click Apply.

## Report an issue

Help improve the TaxDome Windows app by giving us feedback about any problems you encounter.

- Click the three dots in the top right corner or right-click anywhere on the title bar and select Report an issue.

- Describe the problem and click Send. The logs will be collected and sent automatically.

Our support team reviews everything and sends you a reply.

## Sign in to the app

Launch the app from the Start menu:

- Click the Start icon.
- Type TaxDome in the search bar.
- Select it from the results.

To begin using the TaxDome Windows application, sign in with one of the following options:

- Sign in with Google
- Sign in with email and password

Note

 Team members must have the Manage documents access right and be assigned to at least one client account or have the View all accounts access right to log in to the Windows app.

#### Sign in with Google

- Decide how long you’d like to stay signed in. The default setting is eight hours, but you can change the duration.
- Click Sign in with Google. This will open the Sign in with Google page in your browser.

- Click the account you want to use for TaxDome (if you are logged in to your Google account) or enter your Google email and password (if you are logged out).

#### Sign in with email and password

- Select your country of registration, and enter your email address and TaxDome password.

Note

 You won’t be able to use the TaxDome Windows application until registered on TaxDome.

- Decide how long you’d like to stay signed in. The default setting is eight hours, but you can change the duration.
- Click Login or press Enter on your keyboard.

#### Verify your identity

After signing in with email and password, verify your identity using one of the following methods.

##### Email verification (OTP)

- Open the email with subject line Your TaxDome login code and copy the 6-digit code.
- Return to the TaxDome desktop app and paste or enter the code.
- Click Continue to access your account.

Tip

 Didn’t receive the code? Check your spam folder or click Resend code to get a new one. Codes expire after 10 minutes.

##### Two-factor authentication

If two-factor authentication is enabled, verify your identity with your authenticator app:

- Open Google Authenticator or the verification application you use.
- Enter the code received on your smartphone.
- Click Continue.

Note

 The code in Google Authenticator changes every 30 seconds, so if TaxDome rejects it, enter a new one.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

---
url: https://help.taxdome.com/article/208-taxdome-windows-application-drive-troubleshooting
category: Reference & support
title: Desktop app troubleshooting
---

# Desktop app troubleshooting

Resolve common problems with the TaxDome desktop application and TaxDome Drive, including syncing, printing, installation, and file issues.

## Quick reference

| What you’re seeing | Go to |
| Files don’t sync (v4) | App not syncing files |
| Print to TaxDome doesn’t work (v4) | Issues with Print to TaxDome |
| Printer Misconfigured on the home page (v4) | Printer misconfigured warning |
| TaxDome Drive is missing from File Explorer (v4) | TaxDome Drive doesn’t appear in File Explorer |
| TaxDome Drive is empty (v4) | TaxDome Drive shows as synced but appears empty |
| Windows SmartScreen blocks the installer (v3) | SmartScreen error |
| The app won’t launch (v3) | TaxDome app won’t launch |
| The app is slow or freezes (v3) | TaxDome app is running slow or freezing |

## New Windows app (v4)

Tip

 For an overview of the new app and how to get started, see the Windows app overview and download and install instructions.

### App not syncing files

If your files are not syncing properly:

- Verify your internet connection
- Ensure the app is running and you are signed in
- Check for updates to ensure you are using the latest version

### Issues with Print to TaxDome

If the Print to TaxDome feature is not working:

- Go to Printers and select TaxDome.
- Print a test page.
- If nothing happens, open the app and click Report problem to report the issue. The support team will receive your logs and problem description.
- Close the app, uninstall it, and reinstall. The printer will be reinstalled automatically.

Note

 If a printed document uploads but looks off (misaligned, cut off, or formatted incorrectly), click Report problem to report the issue. For 5 days after printing, the app keeps the original print file at %AppData%\TaxDomeApp\print\Output—support may ask you to share it to reproduce the problem.

### Printer misconfigured warning

If the app detects a problem with the printer setup—the printer device, port, driver, or the TaxDome port monitor registration—the home page shows Printer Misconfigured next to your Drive status, with a Requires additional setup link.

Click the link to see the details. This is most common in hosted or RDP environments, where server-level printer registration can break and a session user may not have permission to fix it.

To resolve it:

- Reinstall the TaxDome printer drivers: close the app, uninstall it, and reinstall it using the download and install instructions —the printer reinstalls automatically
- Contact your IT administrator if you’re on a hosted or RDP environment, since printer registration is managed at the server level

Note

 If reinstalling doesn’t help, add the TaxDome app to your antivirus and firewall exclusions—some security software removes the printer driver or blocks Drive after each install.

The warning reappears on each launch until the issue is resolved.

### Clear the app state

Important

 This operation clears the app’s local data and resets the app state. Only use this if instructed by support.

- Close the app completely by opening Task Manager (Ctrl+Shift+Esc), finding TaxDome in the list of processes, right-clicking it, and selecting End task.

- Go to %AppData%\TaxDomeApp and delete the folder contents.
- Restart the app and sign in again.

### Printed PDFs look different or have formatting issues

If text in the printed PDF is not selectable, this is caused by how Adobe Reader handles certain fonts—not the TaxDome printer. Try printing with a different PDF reader (for example, Foxit PDF Reader ).

If documents print to TaxDome but look misaligned, cut off, or formatted incorrectly:

- Enable the Print documents as images option in Settings. This converts the print output to an image-based PDF, which preserves on-screen appearance.
- If formatting is still off, use the Report problem button in the app to report the issue. Include the original document, a description of what it looks like after printing, and the application you printed from (for example, UltraTax or Lacerte). For 5 days after printing, the app keeps the original print file at %AppData%\TaxDomeApp\print\Output—support may ask you to share it.

### TaxDome Drive doesn’t appear in File Explorer

If TaxDome Drive is not showing up:

- Verify v4 is signed in—check that the app shows your account.
- Look for TaxDome Drive in File Explorer. The default letter is T: in the new app—it was Z: in the Windows app (v3). Seeing a different letter than before isn’t an error.
- Restart the app.

If Drive is still missing, close the app, run the installer again in repair mode, and restart your computer.

Note

 If Drive still doesn’t appear after a repair install, check whether your antivirus or firewall is blocking the connection. If so, add the TaxDome app to your antivirus and firewall exclusions, then try again.

### TaxDome Drive shows as synced but appears empty

If TaxDome Drive shows in File Explorer and the app reports everything as synced, but no files or folders appear:

- Check the system tray icon to confirm the app is signed in and shows an active connection.
- Open Task Manager (Ctrl+Shift+Esc) and check whether TaxDome appears in the Processes tab. If it doesn’t, the app may not have relaunched after a previous reinstall—open it again from the Start menu.
- Fully uninstall the app, restart your computer, then reinstall it using the download and install instructions.

If the drive is still empty after reinstalling, use Report problem in the app to report the issue.

### I see duplicate files in TaxDome Drive

Duplicate files can appear when a file is edited while offline (creating a conflict copy) or when sync is interrupted mid-upload. Look for files with “(conflict)” or “(1)” in the name. The most recent version is usually correct—you can safely delete duplicates after verifying the content.

TaxDome Drive doesn’t lock a file while someone is editing it. If two people edit the same file at the same time, one person’s changes can overwrite the other’s, so coordinate edits on shared files.

### I see a duplicate folder after renaming an account

Don’t delete either folder. TaxDome Drive is a live view of your accounts, so deleting a folder in Drive can delete documents from the account itself. Use Report problem in the app to report the issue.

### Report issues

If issues persist, use the Report problem button in the app to report the problem. Describe the steps to reproduce the issue—logs will be sent automatically to the support team.

## Windows app (v3)

Important

 The Windows app (v3) will be retired soon. See this article for migration steps and answers to common questions.

## Installation-related issues with the TaxDome Windows app

### I’m getting the “Windows Defender SmartScreen prevented an unrecognized app from starting” error message

Sometimes Windows doesn’t recognize an app, even if it’s signed by the developer. When the SmartScreen blocks an app, you can still bypass it by clicking on More info, then Run anyway. If there is no Run anyway option to click, this can still be fixed.

- Go to Privacy & security > Windows Security and click on App & browser control, then select the Reputation-based protection settings option.

- Turn off toggles under Check apps and files, SmartScreen for Microsoft Edge, and Phishing protection headers.

You can also right-click on the TaxDome_Setup.exe installer file, and select the Unblock checkbox at the bottom of the General tab, then click Apply. The protection will then be disabled, and you’ll be able to install the application.

Go to App & browser control (either from your Start menu or System settings), then under Check apps and files, select the Warn option. You will now have the Run anyway option and will be able to start the TaxDome Windows application. Plus, there is an additional way to fix this error.

You can also right-click the TaxDome_Setup.exe installer file, select the Properties option, select the Unblock checkbox at the bottom, and then click Apply. The protection will then be disabled, and you’ll be able to install the application.

### TaxDome app won’t launch

If TaxDome isn’t launching on your computer, this may be caused by a corrupted or outdated app version. Follow these steps to resolve the issue:

- Close the app completely by exiting from the system tray or using Task Manager. Alternatively, you can reboot your PC and don’t open the app yet.
- Copy the following path: %LOCALAPPDATA%\TaxDome\TaxDome.exe_Url_4rmhg05znv3f5gfly3btm5a0ef1vop51\
- Press the Windows key, then paste the path into the search bar.
- Press Enter.
- Inside this folder, locate any subfolders with version numbers (format: 3.8X.XXX) and delete them completely.
- Open the TaxDome app again. It should launch correctly with a fresh setup.

### TaxDome app is running slow or freezing

If the application is running slowly or freezing, corrupted cache files may be the cause. Try the following steps:

- Fully close the app by right-clicking on it in the system tray and choosing Exit, or using Task Manager. Alternatively, restart your computer but don’t open the app yet.
- Copy the following path: %APPDATA%\TaxDome\TaxDome Windows App
- Press the Windows key and paste the path into the search bar.
- Press Enter.
- Delete everything inside the folder.
- Start the app again, let it fully load, and check if the issue persists.

### TaxDome Drive is running slow or doesn’t work

If you’re experiencing performance issues with TaxDome Drive or you’re unable to use it, follow the appropriate solution below. We’ve recently updated TaxDome Drive to speed up uploading and navigating between folders (the old WebDAV version is no longer supported).

#### Update to the latest version

The performance issues are most likely due to an outdated version of the TaxDome Windows app. To fix this:

- Remove Dokan Library from your computer’s system. This ensures that the speed improvements from the latest update are applied. Open Apps (via the Start menu or System settings), select Installed apps, locate Dokan, click Uninstall in the three-dot menu, follow the instructions, and then reboot your PC.

- Update the TaxDome Windows app to the latest version: open the app and click Yes, restart & update in the notification window.

- Remove Dokan Library from your computer’s system. This ensures that the speed improvements from the latest update are applied. Go to Add or remove programs (via the Start menu or System settings), search for Dokan, click Uninstall, follow the instructions on your screen, and then reboot your PC.

- Update the TaxDome Windows app to the latest version: open the app and click Yes, restart & update in the notification window.

#### Install Dokan Library separately

In some cases, the Dokan Library component does not get installed automatically with the TaxDome Windows app. If you’re experiencing issues with TaxDome Drive, you may need to install Dokan Library separately:

- Download the Dokan Library installer.
- Run the installer and follow the on-screen instructions.
- Restart your computer after the installation completes.
- Open the TaxDome Windows app to check if the issue is fixed.

#### Install new Windows app

If you’re using an ARM-based device (including Apple Silicon with Parallels), you need to install the new Windows app to work with TaxDome Drive.

## Printing issues with the TaxDome Windows app

### I can’t send the file to the TaxDome app via the TaxDome Printer

If you’re experiencing issues when trying to send a file to the TaxDome App using the TaxDome Printer, you’re most likely using an outdated version of the TaxDome Windows app.

- Delete TaxDome Printer from your computer system. Open Bluetooth & devices (via the Start menu or System Settings), select Printers & scanners, select TaxDome Printer, and click Remove.

- Remove Dokan Library from your computer’s system. Open Apps (via the Start menu or System settings), select Installed apps, locate Dokan, click Uninstall in the three-dot menu, follow the instructions, and then reboot your PC.

- Update the TaxDome Windows app to the latest version: open the app and click Yes, restart & update in the notification window.

- Delete TaxDome Printer from your computer system. Open Printers & Scanners (via the Start menu or System Settings), click on TaxDome, and then click Remove device.

- Go to Add or remove programs (via the Start menu or System settings), search for Dokan, click Uninstall, follow the instructions on your screen, and then reboot your PC.

- Update the TaxDome Windows app to the latest version: open the app and click Yes, restart & update in the notification window.

### I’m having printing issues with the TaxDome Windows app on virtual desktop (Verito, Windows Server)

Update the TaxDome Windows app to the latest version: open the app and click Yes, restart & update in the notification window.

### I’m getting the MFP initializing error

If you are using Windows 10 and getting an error while initializing MFP (multi-functional printer), this may be due to the Windows 10 issue with printers. Microsoft is aware of the issue and will release an update for Windows 10 that will fix the problem. In the meantime, you can fix the issue by installing the optional update.

### Print to TaxDome shows a spinning icon or does nothing

If TaxDome Printer shows a spinning icon or does nothing when printing from Drake, UltraTax, or another tax application:

- Delete TaxDome Printer from your computer system. Open Bluetooth & devices (via the Start menu or System Settings), select Printers & scanners, select TaxDome Printer, and click Remove.
- Remove Dokan Library from your computer’s system. Open Apps (via the Start menu or System settings), select Installed apps, locate Dokan, click Uninstall in the three-dot menu, follow the instructions, and then reboot your PC.
- Reinstall the Windows app from your TaxDome portal. The TaxDome Printer reinstalls automatically.

- Delete TaxDome Printer from your computer system. Open Printers & Scanners (via the Start menu or System Settings), click on TaxDome, and then click Remove device.
- Remove Dokan Library from your computer’s system. Go to Add or remove programs (via the Start menu or System settings), search for Dokan, click Uninstall, follow the instructions on your screen, and then reboot your PC.
- Reinstall the Windows app from your TaxDome portal. The TaxDome Printer reinstalls automatically.

## File issues with the TaxDome Windows app

If you’re experiencing issues when trying to save your files to the TaxDome Drive, you’re most likely using an outdated version of the TaxDome Windows app.

- Remove Dokan Library from your computer’s system. Open Apps (via the Start menu or System settings), select Installed apps, locate Dokan, click Uninstall in the three-dot menu, follow the instructions, and then reboot your PC.

- Update the TaxDome Windows app to the latest version: open the app and click Yes, restart & update in the notification window.

- Remove Dokan Library from your computer’s system. Go to Add or remove programs (via the Start menu or System settings), search for Dokan, click Uninstall, follow the instructions on your screen, and then reboot your PC.

- Update the TaxDome Windows app to the latest version: open the app and click Yes, restart & update in the notification window.

### I’m getting the “Insufficient system resources exist to complete the requested service” error message

If you see this message while trying to open a.qbw file, follow these steps:

- Temporarily disable the antivirus program on your computer, then open the file to check if this solved the problem. If the error no longer appears, move on to the next step.
- Add the application to the list of your antivirus program exceptions, then reenable it.

Tip

 If you’re using a McAfee antivirus program, disable the real-time scanning feature.

### I’m getting the QuickBooks code “-6189, -816” error message

If you get this one while opening a.qbw file, do this:

- Close the QuickBooks application.
- Download and install the latest version of the QuickBooks Tool Hub.
- In the QuickBooks Tool Hub, select Program Problems, then select Quick Fix My Program.
- Open the.QBW file.

### I’m getting the “File size exceeds the limit allowed and cannot be saved” error message

If you’re getting this error message while trying to download a file via TaxDome Drive, you’ll need to change your registry settings:

Important

 Before modifying the registry, make sure you have created a system restore point or made a backup of your files.

- Press Win+R, type regedit, then press Enter to open the Registry Editor, then navigate to the following location:

HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\WebClient\Parameters

- Double-click the FileSizeLimitinBytes key to modify it:

- If Hexadecimal is selected, make sure the value is set to 2faf080.
- If Decimal is selected, make sure the value is set to 50000000. If that value doesn’t solve the issue, try using 4294967295.

- Restart your PC. You should now be able to copy the file.

## PDF and Adobe Acrobat issues

### I am prompted to enter TaxDome credentials every time I open a PDF in Acrobat

Adobe Acrobat can’t save login and password between sessions, so you’re prompted to enter your TaxDome credentials every time you open a PDF from TaxDome Drive. The recommended solution is to install another PDF reader (go to The 6 Best PDF Readers for Windows in 2019 to find out more), then make it your computer’s default PDF reader. If you’re not able to install it, you can fix the problem by leaving the Acrobat window open (you can do that by closing a separate file in a tab, not the program itself).

### I cannot open PDF files from the TaxDome Drive using Acrobat Reader and get an “Access denied” error message

If you’re getting the “Access denied” error message when trying to open PDF files from the TaxDome Drive, here’s how to fix it:

- Go to the Edit menu, then click Preferences.
- Select Security (Enhanced) on the left pane, clear the Enable Protected Mode at startup checkbox, then confirm by clicking Yes.
- Click OK to save your changes.

### Change the default PDF reader

If you’re having issues with your current PDF reader, you can change it to another one.

- Open Apps (via the Start menu or System settings), select Default apps.
- Type pdf in the search bar.

- Click the current app name, choose a new app from the drop-down list, and click OK to set it as your default.

Now, the PDF files in your TaxDome Drive will open with the PDF reader of your choice.

- Open Apps (via the Start menu or System settings).
- Select Default apps, then click the Choose default apps by file type link.

- In the Choose default apps by file type window, scroll through the list until you find.pdf PDF File, click the Microsoft Edge button to the right, then select an app from the drop-down list to set it as your new default.

Now, the PDF files in your TaxDome Drive will open with the PDF reader of your choice.

### I can’t open a PDF from the TaxDome Drive and get an “Hmmm…Can’t reach this page” error message in Edge

If you’re getting the “ Hmmm…can’t reach this page” error message when trying to open a PDF in your TaxDome Drive, you’re most likely using an outdated Edge browser (the default PDF reader on Windows 10). The recommended solution is to install another PDF reader (go to The 6 Best PDF Readers for Windows in 2019 to find out more), then make it your computer’s default PDF reader. However, if you’re not able to install it, you can fix the problem by changing your system settings.

- Open Internet Options by typing internet in the Start menu or search bar.
- Go to the Security tab, select Local intranet, then click the Sites button.

- In the pop-up window, click Advanced, enter the address of the mapped drive (you can copy it from the Edge error page), then click Add.

- Click Close, then click OK to save the changes.

Now, the PDF files in your TaxDome Drive will open in Edge.

### Report an issue in the Windows app (v3)

You can help improve the TaxDome Windows application by giving us feedback about any problems you’re having:

- Right-click anywhere on the title bar or click the three vertical dots in the upper right corner, then select Report an Issue.

- Describe your problem, then click Send. The logs will be collected and sent automatically.

We will review them and send you a reply.

## Contact support

If the steps above don’t resolve your issue, contact TaxDome support via chat or email.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

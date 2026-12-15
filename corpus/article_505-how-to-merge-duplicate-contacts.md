---
url: https://help.taxdome.com/article/505-how-to-merge-duplicate-contacts
category: Work with clients
title: Merge duplicate contacts
---

# Merge duplicate contacts

Contacts are considered duplicates when you have more than one contact with the same email address, phone number, and name, and there are no conflicting fields among them. If you end up with duplicate listings, merge them either automatically or manually. If you merge two or more contacts that are linked to different accounts, the resulting contact will still be linked to those accounts.

Note

Merging accounts is not available—you can only merge contacts.

## Which contacts are flagged as duplicates

Contacts are considered duplicates when the completed fields all contain the same data. Even if one contact has fewer fields filled in, it will still be considered a duplicate as long as the existing data matches. In the example below, the two contacts are not flagged as duplicates because their data does not fully align:

| Contact 1: | Contact 2: |
| First Name: Bob | First Name: Bob |
| Last Name: Smith | Last Name: Smith |
| Contact Name: Bob Smith | Contact Name: Bob Smith |
| Phone: (555) 555-5555 | Phone: (444) 444-4444 |

In the example below, the two contacts would be flagged as duplicates because all their available data matches, even though the first has less.

| Contact 1: | Contact 2: |
| First Name: Bob | First Name: Bob |
| Last Name: Smith | Last Name: Smith |
| Contact Name: Bob Smith | Contact Name: Bob Smith |
| Phone: (555) 555-5555 | Phone: (555) 555-555 |
| | DOB: 8/1/1955 |
| | Address: 123 Main St. |
| | Phone 2: (995) 222-444 |

Note

 Duplicate detection is case-sensitive and requires an exact match in every field. Contacts with the same name or address but different capitalization—for example, “John Smith” and “john smith”—will not be recognized as duplicates automatically and must be merged manually.

## Update contact info with a new import

When you import contacts from a CSV file, TaxDome creates a new contact for each row in the file, even if a contact with the same information already exists in your portal. As a result, importing the same contacts again—or importing data that overlaps with existing contacts—will create duplicates.

Example: If you import a CSV with 10 rows and 5 of those contacts already exist in your system, you will end up with 5 duplicate contacts after the import is complete.

Because of this behavior, importing a file with new fields does not update existing contacts directly. To update contact information while avoiding duplicates:

- Export your existing contacts from Clients > Contacts.
- Add any additional columns to your spreadsheet for info you’d like to include (e.g., DOB, Address, Phone 2, or Best Time to Call). Do not modify the existing columns.
- Import your contacts. Map fields exactly as you did before, plus add the new ones.
- When you get to the linking-accounts step, do not select any fields if you don’t wish to link contacts to accounts.
- Once the import is completed, go to Clients > Contacts. Click the three-dot menu in the top-right corner, and select Merge duplicates.

If the new contacts are exactly the same as the old contacts—but with additional fields added—they will successfully merge.

## Merge duplicate contacts automatically

To merge all duplicates at once, go to Clients > Contacts from the left menu bar, click the three-dot menu in the top-right corner, and select Merge duplicates. The button appears only when TaxDome detects duplicates (contacts are scanned for duplicates every hour).

To merge them one by one:

- Go to Clients > Contacts from the left menu bar, then click a contact’s name. If TaxDome finds a duplicate listing for a contact, a Duplicates section is displayed at the bottom of the sidebar.
- Click Merge contacts to the right of the duplicate’s name to merge it. All fields from a duplicate listing are copied to the main contact, and the extra one is deleted.

Note

 Automatic merge keeps all information from both contacts when the data does not conflict. For example, if one contact has an email address and the other has a phone number, the merged contact will include both. However, if the same field contains different values (such as two different phone numbers), automatic merge may overwrite one of them. In these cases, use manual merge to choose which information to keep.

## Merge duplicate contacts manually

If your contacts have conflicting fields, but you still consider them duplicates, merge them manually. To do this:

- Go to Clients > Contacts from the left menu bar, then select the checkboxes to the left of the contacts you want to merge.
- Click Merge selected in the top menu.
- You’ll see the fields for the person’s contact information. Carefully review each field by clicking on it and selecting the information you want to keep.
- Click Save.

Keep in mind:

- If the duplicates’ matching fields contain different data, select the data you want to keep for the resulting contact. For example: There are three contacts for the same person. In the First Name field, the first says “Mike”; the second, “Michael”; and the third, “M.” Select the first name you prefer for the resulting merged contact. Once you save it, the others are deleted.
- If any of the contacts are linked to one or more client accounts, the resulting contact is still linked. When merging contacts with different values in multiselect dropdown custom fields, you will be able to select which data should be kept: value for one of the accounts, or a union of all values.
- Once contacts have been merged, they cannot be unmerged. However, you can always create a new contact.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

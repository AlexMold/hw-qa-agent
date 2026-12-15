---
url: https://help.taxdome.com/article/add-and-manage-stage-automations
category: Run your firm
title: Add & manage stage automations
---

# Add & manage stage automations

Each pipeline stage can have one or more automations that trigger automatically when a job enters it. This article explains how to add and configure automations, control the order they run in, and delete them.

## Add automations

To add an automation to a pipeline:

- Select the stage you want to link the automation to, click Add automations or click Edit automations on any automation if you already have one:
- Select the automation type. For descriptions of each, see Automation types below.
- Select a template for your automation or click New template to create a new one. Once the template is created and saved, you will be able to select it from the list. While selecting a template, click the icon next to any option to open it in a new tab and check its contents without changing your selection. Hovering over the icon shows when the template was last updated. Once a template is selected, you can also click Go to template below the field to open it. Note You need the Manage templates access right to open templates this way.
- If you want additional emails to be sent to your clients when they don’t respond within a certain time frame, enable the Reminders feature. These automations work for the organizers, client requests, proposals, invoices and messages.
- If you want your automation to be triggered only for certain clients, click Add conditions or Edit conditions (if the logis is already set up), then add a condition. Here’s more on conditional stages and automations.
- Add as many automations for each stage as needed.
- Decide if you want your jobs to be moved automatically to the next stage once all associated actions are done, e.g., the organizer is completed, the invoice is paid, etc. Read more on automoving jobs.
- Click the Save button to save your changes.

Important

 Newly added automations won’t trigger for jobs that were moved to a stage before the automation was created.

## The order of automations

Usually, you shouldn’t be aware of the order of automations inside one stage or custom job status. They are triggered one-by-one once a job enters the stage or is assign with status. So, if a message is sent to the client along with organizer, these two events happen almost simultaneously.

However, in some cases, automation order matters because some automations may depend on others. For example, if you have the Update account tags automation that clears all tags from client accounts, and the conditional automation that sends organizers only to the accounts with a specific tag applied, you should check the order carefully. In the latter example, you may want to place the Update account tags automation in the second place, or the conditional automation will not work.

You can change the order of automations. To access the Automations sidebar, click on any automation inside the stage, hover the mouse over the Move icon, then drag-n-drop it.

## View automations in pipelines

You can always find out what automations are being used in a pipeline. You can also add or delete automations quickly.

- There’s an automation icon with the counter above each stage. Click the icon to explore the details: what automations the stage has and what templates are used. If there are conditional automations, they will be marked accordingly. Point the cursor to see the tag that triggers the automation.
- If there is a conditional stage, you’ll see the Stage conditions link above it. Click to explore which tags are used as triggers.

## Edit automations

To edit an existing automation in a pipeline:

- Go to Workflow > Pipelines, click the three dots to the far right of the pipeline name, and select Edit.
- Click the Edit automations link or any automation inside the stage to open the Automations sidebar.
- Make your changes.
- Click Save, then save the pipeline.

## Delete automations

You can delete automations while editing a pipeline.

- When editing the pipeline in the Stages tab, select the stage or a custom job status with the automation. You can see the number of automations in a stage on the middle.
- Click on any automation inside the stage or the Edit automations link to access the Automations sidebar.
- Click on the trash can icon to the right of the automation, then click Save.

## Reference: Automation types

Each automation triggers as soon as a job for a client enters the stage.

| Automation type | Description |
| Apply folder template | The folder structure of the client’s docs is changed to that of a selected template. |
| Update account tags | A selected tag is automatically applied to the client’s account or deleted from it. You can also decide to clear all account tags. |
| Send invoice | An invoice based on a selected template is sent to the client. It is also automatically linked to the job. |
| Create organizer | An organizer based on a selected template is sent to the client. It is also automatically linked to the job. |
| Create task | A task based on a selected template is created. It is also automatically linked to the job. |
| Send client request | A client request based on a selected template is sent to the client. It is also automatically linked to the job. |
| Send proposal/EL | A proposal based on a selected template is sent to the client. It is also automatically linked to the job. |
| Send email | An email based on a selected template is sent to the client. |
| Send message | A message based on a selected template is sent to the client. It is also automatically linked to the job. |
| Update account access | Account access permissions for team members who have access to the account are updated. |
| Update job dates | The intake date and/or internal deadline are automatically updated according to your configuration (e.g., date the job entered the stage or another reference date). |
| Update job assignees | Team members are automatically assigned to the job and/or become unassigned. |
| Add wiki page | A published wiki page with instructions is automatically linked to the job, making it easily accessible for team members. |
| Update client-facing job status | Client-facing statuses are updated accordingly. |
| Update job status | The job status is automatically set to Completed as soon as the job enters the stage. |

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

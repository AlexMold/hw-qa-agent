---
url: https://help.taxdome.com/article/721-automation-examples-basic-sending-organizers
category: Work with clients
title: Send organizers automatically & link to jobs
---

# Send organizers automatically & link to jobs

You can have your organizers created and sent automatically. Once a client submits the organizer, the job moves automatically to the next stage of the pipeline. To make automation magic happen, set up the Create organizer automation and turn on the Automove feature.

## Set up a stage for creating the organizer, then enable automove

A perfectly automated process always begins with selecting the right place for it in your workflow. You can do this in three simple steps: create an organizer template, add an automation for sending the organizer, then toggle on the Automove option.

See the video example below, then read how you can automate sending your organizers:

- You need an organizer template to request necessary documents and information from a client. If you don’t have an organizer template, you can create it by clicking New template when you add the automation.
- Make sure you have a stage in your pipeline for sending an organizer, then add the Create organizer automation. This way, once the job enters this stage, a new organizer is automatically sent to the client. At the same time, the organizer will be linked to the job.
- Ensure that you have the Automove jobs toggle for the stage turned on. Now, once the organizer is submitted by a client, the job is automatically moved to the next stage.

If your organizer template has a document checklist attached, the job will move to the next stage only after the client completes all checklist items and submits the organizer. Learn more about how to automate sending organizers with checklists.

Note

 If the organizer is archived, the automove will not be triggered.

## Link organizer to a job manually

Organizers can be linked to jobs by a firm owner, admin or any employee who has been given access rights to manage organizers. Once the organizer is manually linked, the automove jobs feature works the same as for organizers that are sent and linked automatically: when the client or firm member submits the organizer, the job is moved to the next stage.

There are three ways to link an organizer manually:

- From a job card: Open the job card, click Link in the Linked section, select Organizers, then choose the organizers. Or, click New in the Linked section, select Organizers and create a new organizer linked to the job.
- From the Create organizer screen: Click Link to jobs, then select the jobs. Once linked, the Jobs section is displayed, and you’ll see the job titles and pipelines they belong to.
- From a client’s Organizers list: Click the three dots to the far right of the organizer, click Link to jobs, select the jobs from the list, then click Submit.

By default, when linking organizers from a job card and selecting from existing organizers, only pending organizers are displayed. You can filter the list by status:

- Pending shows all active organizers not yet submitted.
- Finished shows all submitted organizers.
- Active shows all pending and finished organizers currently in use.
- Archived shows all pending and finished organizers no longer in use.
- All shows organizers in all the above statuses.

No matter the option used, you can link as many organizers to a job as needed.

After linking, organizers will be displayed in the Linked > Organizers section on the right of the job card. If the organizer has a checklist, its progress can be tracked directly from the job card.

Note

 If the organizer is not submitted and you manually move the job to another stage, you’ll be prompted to decide what to do about the pending organizer (for more details, read about handling unfinished elements when moving jobs ).

## Organize uploaded docs automatically

If you offer a recurring service like Monthly Bookkeeping, you can automate the way client documents are organized. Their uploads will be automatically sorted into monthly folders—no manual work required.

To do this:

- Set up a Monthly Bookkeeping pipeline with job recurrence enabled.
- In the first stage, add the Create organizer automation to send the Monthly Bookkeeping Organizer.

- In the organizer template, enable Customize destination folder for document uploads and add the [CURRENT_MONTH_NAME] shortcode to the folder name.

Then, each time the recurring job starts:

- A new organizer is sent automatically.
- The client uploads documents.
- A new folder is created, dynamically named for the current month—keeping all documents neatly sorted.

This se

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

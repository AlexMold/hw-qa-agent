---
url: https://help.taxdome.com/article/106-pipelines-create-setup
category: Run your firm
title: Add and set up pipelines
---

# Add and set up pipelines

Pipelines show your firm’s workflow as stages that jobs move through. Start from a ready-made template or build a pipeline from scratch.

## Start from a ready-made template

You can download ready-made pipeline templates built on best practices and adjust them to fit your needs. To add a pipeline from the Marketplace:

- Go to Templates > Marketplace from the left menu bar and select the Pipelines tab.

- Click Get for free on the template you want, or click its price and pay if it’s a paid template.
- Go to Templates > Pipelines and click the template’s name to review and edit its stages and automations.

Tip

 When you install a pipeline template, you also get all the templates inside it, such as task, chat and email templates.

You can also sell your pipeline templates on the Marketplace.

## Create pipelines from scratch

A firm owner, admin or any team member with the Manage pipelines access right can create a pipeline. Go to Templates > Pipelines or Workflow > Pipelines, then click New pipeline.

Creating a pipeline takes three tabs:

- Pipeline stages
- Pipeline job statuses
- Pipeline settings

### Pipeline stages

To set up pipeline stages, go to the Stages tab. See the instructions for each numbered field below:

- Enter a name for the pipeline. That’s what you’ll see in the Workflow section.
- Enter the name for the first stage.
- Link as many automations to stages as needed. Once a job moves to a new stage containing automations, those actions are triggered one by one, in a specific order. For example, a task is created, an organizer is generated, and an email is sent. Here is more on how automations work.
- Toggle on Move jobs automatically under Automove if you want a job to move on automatically once linked actions are completed. Here is more on how automove works.
- Set a stage time limit: the maximum time a job can spend in the stage before it’s overdue.
- Add as many stages as needed and link automations to them.
- Save the pipeline.

### Pipeline job statuses

 Job statuses help you track progress and handle any blockers in your pipeline. By default, jobs can be Active (work can continue), Completed (work is done), or Archived (finished or canceled).

You can also create custom job statuses to manage exceptions without adding extra stages—for example, putting a job on hold due to missing information, additional requests, or extended deadlines. Custom statuses keep your pipeline organized and provide visibility to your team, while automations can be triggered when a status changes.

### Pipeline settings

Then, go to the Settings tab and configure the pipeline settings. See the instructions for each numbered field below:

- Select the team members who need access to the pipeline. Use the search bar to find a team member in long lists—the list is sorted alphabetically by name, and members you’ve already selected stay selected while you search. The pipeline creator is added to this field by default. The firm owner and admins see the pipeline in the Workflow section regardless of this field value.
- Decide how you want jobs to be sorted in the stages using the Sort jobs by dropdown. By default, jobs are sorted by account name, but you can search or choose from many other options, grouped into: Dates: start date, due date, intake date, internal deadline, date created, or date updated—each earliest or latest Time: time in stage, stage time limit overdue, stage time limit (most time left), time budget, tracked time, time variance, or budget time spent (some options require the Manage time budget access right ) Statuses: job status or client-facing status You can also sort by priority (high to low or low to high).
- Decide whether a template should be applied to jobs entering the pipeline and how (automatically or manually).
- Decide what you want to see displayed on job cards. Here’s more on customizing job cards.
- Schedule jobs that repeat to be automatically created inside the pipeline. Here’s more about setting up a schedule for recurring jobs.
- Save the pipeline. Then click Go to pipeline and start adding jobs to it for your client accounts.

Tip

 If you create a test client account, you can create a job for it, test how your pipeline works and check if everything looks fine from the client’s perspective.

## Edit pipelines

A firm owner, admin or team member with the Manage pipelines access right can edit a pipeline.

Tip

 When editing a pipeline, only the latest version is saved. To keep the original, duplicate the pipeline before making changes. This way, edits apply to the copy, leaving the original intact.

Here’s how:

- From the kanban view of the pipeline: click Edit at the top right of the page
- From the pipeline templates list: go to Templates > Pipelines, then click the name of the pipeline
- From the pipeline list: go to Workflow > Pipelines from the left menu bar, click the three dots to the far right of the name of the pipeline, then select Edit

In the edit window, change the pipeline settings on the Settings tab or the stages on the Stages tab.

### Make changes to stages and automations

- To add a stage, click Add stage or the + button, then enter the name of the stage
- To move a stage, point to the six-dot icon to the left of the stage name, then drag it
- To duplicate a stage, click the copy icon to the right of the stage name. The copy appears right after the original stage and is named [Stage name] (copy). It keeps the stage’s automations, stage conditions, automove setting and stage time limit. Rename or move it as needed, then click Save. If you delete a copy you haven’t changed, no confirmation appears.
- To delete a stage, click the trash icon to the right of the stage name and confirm deletion

Note

 A stage can only be deleted once it holds no jobs, in any status—including archived. Archived jobs aren’t shown on the pipeline board, so a stage can look empty and still hold jobs that block its deletion.

- To add an automation to a stage, click Add automation, or Edit automations if the stage already has some
- If you want additional emails to be sent to clients when they don’t respond within a certain time frame, find Reminders below the automation template, then select Enable in the dropdown. Here’s more on reminders.

When you’re done, click Save. After that, you can click Go to pipeline to see your changes.

### What happens if a stage can’t be deleted

If a stage still holds jobs when you try to delete it, deletion is refused. The dialog gives you two links—All jobs and Archived jobs—that open the blocking jobs, already filtered to this pipeline and stage, in a new tab. Your pipeline edits stay open in the original tab. Move or delete the jobs, then come back and click Try again.

- If a job is added to a stage you marked for deletion before you click Save—for example, by a recurring job schedule, an automation, or a teammate working in another tab—saving is blocked, and the dialog lists every affected stage. Move or delete the jobs, then click Save again. Or click Restore stages to bring back those stages, keeping the rest of your changes.
- Some of the blocking jobs might belong to client accounts you don’t have access to. If so, ask your firm admin to move or delete them for you—this can happen if you don’t have the View all accounts access right.

## Duplicate pipelines

To create new pipelines based on existing ones, use one of the following ways:

- Go to Templates > Pipelines from the left menu bar, click the three dots to the far right of the pipeline name, then click Duplicate
- Go to Workflow > Pipelines from the left menu bar, click the three dots to the far right of the pipeline name, then click Duplicate

A copy of the pipeline is saved with a suffix (e.g., 1040 Return (2)). Stages, automations and other template settings are copied as well. However, you’ll need to add jobs to the new pipeline manually.

Tip

 To copy a single stage within a pipeline, duplicate the stage instead.

## Delete pipelines

A firm owner, admin or team member with the Manage pipelines access right can delete a pipeline. To delete a pipeline, go to Templates > Pipelines from the left menu bar, click the three dots to the far right of the pipeline, select Delete and confirm deletion.

Warning

 This deletes all jobs linked to the pipeline.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

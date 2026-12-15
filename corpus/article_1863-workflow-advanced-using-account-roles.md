---
url: https://help.taxdome.com/article/1863-workflow-advanced-using-account-roles
category: Run your firm
title: Use account roles in your workflow
---

# Use account roles in your workflow

Account roles let you assign tasks, jobs, and communications to roles rather than specific team members. Once you have roles set up, use this guide to apply them in task and job creation, pipeline automations, job recurrences, and communication automations.

Note

Firm owners and admins can perform all actions in this article without additional access rights. Team members require specific access rights.

## Before you start

With account roles, you can assign jobs and tasks not to the specific team member but to the account role, such as tax preparer, consultant, bookkeeper, account manager, reviewer and so on. This way, when the task or job is created automatically, the assignee will be set based on the account role selection for the specific client account.

- To start using account roles in your workflow, you need to have them created and allocate team members to roles.
- To use account roles in your workflow, note the following info about access and permissions:

Firm owners and admins can create tasks and jobs, create templates, and set up automations and job recurrences without additional access rights.

To set up tasks and jobs for account roles, team members need the following access rights:

- Using account roles with tasks: Be assigned to the client account or have the View all accounts access right to create tasks. Manage templates access right to create or edit task templates. Manage pipelines access right to add automations to the pipelines they have access to.
- Using account roles with jobs: Be assigned to the client account or have the View all accounts access right, and either have the Manage pipelines access right or be added to the pipeline’s Available to list, to create jobs. Manage templates access right to create or edit job templates. Manage job recurrence access right to set up job recurrences.

Note

Account roles only grant access to the client account—they don’t grant access to any pipeline. To see a task, account access alone is enough. To see a job, a team member also needs access to that job’s pipeline, set separately in the pipeline’s Settings tab.

## Use account roles in tasks and jobs

If you create tasks or jobs manually or in bulk, you can easily assign them automatically based on your clients’ account roles.

This process is similar for both tasks and jobs:

- Start your task or job creation.
- In the Assignees section of the sidebar, select Roles.
- Choose one or more roles in the Assigned roles dropdown.
- Finalize your task or job creation.

The task or job will be assigned to a person indicated as an assignee for the client for whom it was created.

## Automatically assign tasks based on roles

You can have automatically created tasks assigned to different team members based on roles by following these steps:

- Step 1. Add account role to task template
- Step 2. Set up task creation automation

### Step 1. Add account role to task template

First, you need to set up a task template:

- Go to Templates > Firm templates and switch to the Tasks tab.
- Click Create template or select an existing template to adjust.
- In the Assignee section, select Roles.
- Add the desired role in the Assigned roles field, then save the template.

### Step 2. Set up task creation automation

Now, you can use the task template you created in pipeline automations:

- Open the pipeline you want to edit and select a stage where you want to add automation.
- Add the Create task automation and select the template you set up in the previous step.

When jobs enter this stage, task assignees are automatically assigned based on the account roles in the client account.

## Automatically assign jobs based on role

You can have jobs created automatically via job recurrences assigned to different team members based on roles. Follow these steps:

- Step 1. Add account role to job template
- Step 2. Set up job recurrences

### Step 1. Add account role to job template

First, you need to set up a job template:

- Go to Templates > Firm templates and switch to the Jobs tab.
- Click Create template or select an existing template to adjust.
- In the Assignee section, select Roles.
- In the Assigned roles field, add the desired role, then save the template.

### Step 2. Set up job recurrences

Now, you can use the job template you created in job recurrences:

- Open the job recurrence you want to edit or create a new one.
- In the Job template field, select the template you set up in the previous step, then save.

When new jobs are created from this recurrence, job assignees are automatically assigned based on the account roles.

## Automatically update job assignees by role

You can also assign jobs by role directly from a pipeline’s Update job assignees automation, without setting up a task or job template first:

- Open the pipeline you want to edit and select the stage (or custom job status ) where you want to add the automation.
- Add the Update job assignees automation, then select Role in Update by.
- Choose one or more roles in Assign to role.

When the automation fires, the job is assigned to whoever currently holds the selected role(s) for the client. For more information, see Update job assignees automatically.

## Use roles as senders in communications

You can configure email and chat automations to send messages from team members based on their assigned roles for client accounts. This ensures communications come from the appropriate team member handling that aspect of the client’s work.

For example:

- Tax preparation updates can be sent from whoever holds the “Tax Preparer” role
- Bookkeeping messages can be sent from the “Bookkeeper”
- General account communications can be sent from the “Account Manager”

When setting up Send email or Send message automations in your email and chat templates:

- Toggle on Customize, then select Role in the Sender field.
- Choose the role (e.g., Tax Preparer, Account Manager, Bookkeeper, Reviewer).
- When the automation triggers, the message will be sent from whoever is assigned to that role for the client account.

Note

 If no team member is assigned to the selected role for a client account, the message will be sent from the default sender specified in the template. For email automations, the team member assigned to the role must have their email account synced with TaxDome.

## Delete an account role

To delete a role, go to Settings > Team & plans, switch to the Roles tab, and click the trash icon next to the role.

Note

 Deleting a role removes it from every team member currently assigned to it, but those team members aren’t removed from TaxDome—they simply lose that role. Jobs and tasks already assigned through the role keep their current assignees. If a template uses the role, TaxDome shows a warning before the deletion goes through.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

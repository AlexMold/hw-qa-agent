---
url: https://help.taxdome.com/article/587-jobs-list-basic-view-search-filter-print
category: Work with clients
title: Work with job list
---

# Work with job list

This article covers how to search, filter, sort, and manage your job list. To perform actions on an individual job, refer to the corresponding article.

To view all jobs, go to Workflow > Jobs from the left menu bar.

## Work with the list

The Jobs page lets you manage your job list by searching, filtering, sorting, and customizing the table to find the jobs you need.

You’ll find all your past and present jobs inside the All jobs and Archived tabs. You can also find a specific client’s in-progress jobs in the Jobs & tasks tab on that account’s Overview page.

Note

 Work Forecaster indicators above the list flag deadline risk across your jobs. Click one to filter the list.

Use the options below to get the most out of your job list.

### Complete jobs in the final stage

Jobs that reach the final stage of their pipeline without being marked Completed keep counting as in-progress work and may show up as overdue in your reports. A banner above the job list shows how many of these jobs there are and lets you complete them all at once. It appears on the All jobs tab of the Jobs page and on the pipeline page (Workflow > Pipelines).

- View jobs (Jobs page only): opens the job list in a new tab, filtered to these jobs, so you can review them first.
- Mark all as complete: after you confirm, sets the status of all these jobs to Completed.
- ×: select Remind later to hide the banner for a day, or Never show again to hide it permanently.

Jobs are completed in the background. When it’s done, a Jobs completion finished message appears. If some jobs couldn’t be completed, the message shows how many, and you’ll find them listed in Inbox+.

The banner counts Active jobs in the final stage of multi-stage pipelines only.

### Group jobs

You can group your job list by pipeline or stage instead of viewing it as one flat list: click the Group by dropdown and select Pipeline or Stage. Switch back to Not Selected to return to the flat list. Combine grouping with Work Forecaster indicators above the list to see where the late work is stacking up.

- Pipeline: Each pipeline appears as a row with its own Overdue, At Risk, Past Stage Limit, and Total counts, based on the same Work Forecaster calculations shown above the list. Click a row to expand it into the full job table.
- Stage: Pipelines appear as section headers, with their stages listed below as rows carrying the same counts. Click a stage row to expand it into the full job table.

Click a column header to sort the rows by that count.

### Search jobs

You can search both in-progress and archived jobs by job name. Go to Workflow > Jobs, type a job name or its part in the search field at the top right, then press Enter on your keyboard. To find jobs by account, assignee, pipeline, or other criteria, use filters instead.

To search for archived jobs for a specific account, go to the client account’s Workflow tab, then open the Archived subtab. Type a keyword in the search field at the top right of the page, then press Enter on your keyboard.

### Filter jobs

Use filters to narrow down the job list and find specific jobs. For example, you can filter to view all jobs for a particular account or all jobs with a specific status.

You can filter jobs from two locations:

- Jobs page (Workflow > Jobs): View and filter all jobs across your firm.

- Pipeline page (Workflow > Pipelines): View and filter jobs within a specific pipeline only.

To filter the jobs list, click the Filter button at the top left of the page and select the filter and the parameter from the dropdown.

- Selecting is/in will display jobs that contain the value selected in the filter
- Selecting is not/not in will display all jobs that don’t contain the value selected in the filter
- On the Pipeline page, some filters, such as Account tags, also offer is empty/is not empty—for example, selecting is empty for Account tags shows jobs whose account has no tags at all

On the Jobs page and the Pipeline page, your filters are saved automatically and restored when you come back to the page or refresh it. On the Pipeline page, your filters also stay applied when you switch to another pipeline. Each page keeps its own filters. Changing the filters replaces the saved ones. Filters are saved in your browser, not your account, so they stay on the device you set them on. To switch to a saved preset, select it from Presets. It replaces the current filters.

For a full list of available filters, see Available filters below.

### Sort jobs

You can sort jobs in different ways depending on where you’re viewing them:

- From the job list (Workflow > Jobs): click the up-down arrow next to a column header. You can sort by any available field, such as name, status, or date. Your sort selection is saved automatically and persists across page navigation, refreshes, and tab reopens—separately for each tab (All jobs and Archived). The active sort is reflected in the URL, so you can bookmark the view or share a sorted list with your team. Sort is saved in your browser, not your account, so it stays on the device you set it on.

- From the pipeline kanban view (Workflow > Pipelines): click the Sort button at the top right of the kanban view, then select the field you want to sort by from the dropdown. The default sorting set in pipeline settings is displayed in the dropdown.
- From the pipeline settings (Workflow > Pipelines > Edit pipeline): go to the Settings tab on the Edit pipeline page, then select an option from the Sort jobs by dropdown.

Note

 Sorting applied from the kanban view takes priority over the default sorting set in pipeline settings. When no kanban view sorting is selected, jobs display in the order specified in pipeline settings.

### Customize columns

You can customize your job list in various ways: resize, enable, disable, and move columns to your liking.

- Resize columns: Click and hold the divider between column names and resize it by moving your mouse. The width you set is saved for the next time you open the page.
- Choose which columns to display: Click the gear icon at the top right of the table.

Here, you can select the columns you want to be displayed and change their order. You can enable, disable, or move any columns you want, except for the Name column. After clicking Apply, the table will be rebuilt with the new settings. Click Reset to restore all columns.

For a full list of available columns, see Job list columns below.

### Print job list

To print a Jobs list, click the print icon to the left of the search field. You’ll be prompted to print the list, which will include the date and time.

Note

 Printing is available when Group by is set to Not Selected.

---

## Reference: Job list columns

| Column | Description |
| Name | The name of the job |
| Account | Who the job is for, whether a company (a business account) or an individual (a personal account) |
| Job assignee | The team member this job is assigned to |
| Pipeline | The pipeline the job is in |
| Stage | The stage the job is in |
| Priority | The priority of the job |
| Job status | System or custom label that reflects the current state of a job and tracks blockers or exceptions within a pipeline without creating additional stages |
| Client-facing status | The client-facing job status displayed in the client portal |
| Start date | When you or the assigned team member have to start working the job (corresponds to the Start date on a job card, not to the job creation date) |
| Due date | The due date for the job (for in-progress jobs only) |
| Intake date | The date when you received the client’s documents and the job became ready to start |
| Internal deadline | Your internal completion target before the official due date |
| Time in stage | The amount of time the job has been in its current stage (for in-progress jobs only) |
| Time budget | The time allocated for completing this job. Available only to firm owner, admin and team members with the Manage time budget access right |
| Tracked time | The sum of all time entries linked to the job. Available only to firm owner, admin and team members with the Manage time budget access right |
| Time variance | The tracked time subtracted from the time budget. Available only to firm owner, admin and team members with the Manage time budget access right |
| Budget time spent | The tracked time versus the time budget in percent. Available only to firm owner, admin and team members with the Manage time budget access right |
| Date created | The job’s creation date |
| Date updated | The date the job was edited for the last time |
| Date moved | The date the job was moved to the other stage for the last time |
| Date archived | When the job was archived (for archived jobs only) |
| Stage time limit | You configure a day limit per stage, and TaxDome tracks how long each active job has been there. The status shows days remaining or days overdue |

## Reference: Available filters

| Filter | What it returns |
| Job assignee | Jobs assigned to specific team members, or jobs with no assignee using the Unassigned option |
| Pipeline and stage (available on Jobs page) | Jobs in one or several pipelines. Select a specific stage or several stages from different pipelines to further narrow results |
| Start date | Jobs with start dates from a selected range |
| Due date | Jobs with due dates from a selected range |
| Intake date | Jobs with intake dates from a selected range |
| Internal deadline | Jobs with internal deadlines from a selected range |
| Priority | Jobs with a specific priority level (High, Low, Medium or Urgent) |
| Days in current stage | Jobs where the number of days in the current stage is greater or less than a specific number. Useful for identifying jobs that haven’t moved for a specified period |
| Time budget | Jobs where the time budget is equal, greater or less than a specific amount |
| Tracked time | Jobs where the tracked time is equal, greater or less than a specific amount |
| Time variance | Jobs where the time variance is equal, greater or less than a specific amount |
| Budget time spent | Jobs where the budget time spent is equal, greater or less than a specific amount |
| Client-facing status | Jobs with a specific client-facing status |
| Account tags | Jobs with specific tags assigned or not assigned |
| Account name | Jobs for a specific account |
| Date created (available on Jobs page) | Jobs with a specific creation date |
| Date updated (available on Jobs page) | Jobs edited on the selected date |
| Date moved (available on Jobs page) | Jobs moved on the selected date |
| Date archived (available on Jobs page) | Jobs archived on the specific date |
| Job status | Jobs with the specific status, either default or custom |

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

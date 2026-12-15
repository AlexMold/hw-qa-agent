---
url: https://help.taxdome.com/article/237-linking-objects-to-jobs
category: Reference & support
title: Link elements to jobs
---

# Link elements to jobs

Elements (such as tasks, invoices, payments and documents) are linked to jobs automatically once automations trigger. You can also link different elements to jobs manually to make them immediately available when needed.

## Linked elements, explained

Elements can be linked to jobs either by adding automations or manually. While adding different elements to a pipeline using automations involves a change in the template, manual linking allows you to track all of the job’s related data within a pipeline without modifying the template.

## Link elements manually

Before you start linking elements to jobs, keep in mind the following:

- A job can have any number of linked elements
- One note, client request, chat, email thread, proposal and EL, document, time entry, invoice, payment, organizer, wiki page, tax return delivery or job can be linked to any number of jobs
- One task can be linked only to one job. If a task is already linked to a job, you cannot link it to another job. When you unlink a task from a job, you can link it to another job.

### Link existing elements

- In the job card’s Linked section, click Link.
- Select the element type, then choose the elements you want to link.
- Save the changes to the job card.

### Create and link new elements

Create a note, task, invoice or other element without leaving the job card. It’s linked to the job automatically.

- In the job card’s Linked section, click + New.
- Select the element type: Note, Client request, Chat, Proposal / EL, Document, Task, Time entry, Invoice, Payment, Organizer, Wiki page, Job or Tax return delivery.
- Fill in the element details, then save the changes to the job card.

Note

Email threads can’t be created from a job card. To add one, link an existing thread with Link.

Linked elements appear in the Linked section on the right of the job card. To unlink an element, click X. This doesn’t delete it from TaxDome.

To link some elements, you need specific access rights:

| Element | Access rights required for linking |
| Proposals | Manage proposals |
| Documents | Manage documents |
| Invoices | Manage invoices |
| Organizers | Manage organizers |
| Payments | Manage payments |
| Tasks | View all accounts |
| Time entries | Manage time entries |
| Chats | View all accounts |
| Email threads | View all accounts |
| Client requests | View all accounts |
| SMS | View all accounts |
| Notes | View all accounts |
| Jobs | View all accounts |
| Wiki pages | - |
| Tax return delivery | Manage pipelines and Manage documents |

## Identify unfinished elements linked to jobs

Some job elements require specific user actions (either from a team member or a client), and some don’t. You can always find out if there are any unfinished elements in the kanban view or on the job card.

### In the kanban view

Reviewing the pending action items in the kanban view is convenient for quick analysis. This way, you can see which jobs have blockers and prioritize action items that require attention.

If a job has pending elements, its card shows a counter with the number of uncompleted items. The counter’s color depends on the job’s due date. If the job has no due date, the color depends on the due dates of its linked tasks:

![image](https://assets.taxdome.com/help/237-linking-objects-to-jobs/237-linking-objects-to-jobs_5.png?v=1796914188363) Neither the job nor the linked task has a due date.

![image](https://assets.taxdome.com/help/237-linking-objects-to-jobs/237-linking-objects-to-jobs_6.png?v=1796914188363) Either the job or the linked task is overdue.

![image](https://assets.taxdome.com/help/237-linking-objects-to-jobs/237-linking-objects-to-jobs_7.png?v=1796914188363) Either the job or the linked task has a three-day or shorter deadline.

![image](https://assets.taxdome.com/help/237-linking-objects-to-jobs/237-linking-objects-to-jobs_8.png?v=1796914188363) Either the job or the linked task has a deadline that is not too close yet.

![image](https://assets.taxdome.com/help/237-linking-objects-to-jobs/237-linking-objects-to-jobs_9.png?v=1796914188363) All job elements for the stage are completed. The checkmark only appears if Automove jobs is toggled off for the current stage or if it’s the last stage of the pipeline. If Automove jobs is toggled on, the job automatically moves to the next stage.

If there are no elements that require actions, the counter doesn’t appear.

### In the job card

Wherever you open a job card, you can review all the items that the automove and custom job status depend on:

- If automove is enabled for the current stage and the job status hasn’t been changed to the custom one, the job card displays all the pending action items that need to be completed for the job to be automatically moved to the next stage.

If the job has no linked action items and the automove is enabled, you see a message that it requires at least one trigger to function.

- If the job status has been changed to a custom one, you see all the pending action items that need to be completed to change the job status to Active. To unlink a pending item from the job or delete it, click the three dots to the far right of it.

Additionally, all linked entity types are displayed in tables in the Linked section. If work on the action item is not completed (e.g., the task status is not Completed or Canceled), the Automove column shows whether this action item impacts automove or status change:

![image](https://assets.taxdome.com/help/237-linking-objects-to-jobs/237-linking-objects-to-jobs_13.png?v=1796914188363)Impacts automove to the next stage.

![image](https://assets.taxdome.com/help/237-linking-objects-to-jobs/237-linking-objects-to-jobs_14.png?v=1796914188363)Impacts the status change to Active (if the job has a custom status).

## Handle unfinished elements when moving jobs

When you manually move a job with unfinished elements or change its custom status, a menu appears where you choose what to do with each one:

- Incomplete tasks
- Pending organizers
- Pending client requests
- Unsigned proposals
- Documents pending payment (locked by invoices)
- Documents pending signature
- Documents pending approval
- Pending client tasks in chats
- Invoices not paid/paid partially
- Tax return deliveries not completed

### Incomplete tasks

- Assignees: This lets you add, delete or change task assignees.
- Mark complete: This changes the status of the task to Completed.
- Ignore: When changing the custom status back to Active, this adds the task as an automove trigger for the current stage.
- Move to next stage: This moves the task to the next stage without changing its status.
- Delete: This deletes the task from the job.
- Unlink: Unlinks the task from the job. It stays available in TaxDome.

### Pending organizers

- Move to next stage: This moves the organizer to the next stage without changing its status.
- Ignore: When changing the custom status back to Active, this adds the organizer as an automove trigger for the current stage.
- Unlink: Unlinks the organizer from the job. It stays available in TaxDome.
- Submit: Changes the organizer status to Completed. You may do this regardless of whether the organizer contains unanswered questions.

### Pending client requests

- Move to next stage: This moves the client request to the next stage without changing its status.
- Ignore: When changing the custom status back to Active, this adds the client request as an automove trigger for the current stage.
- Unlink: Unlinks the client request from the job. It stays available in TaxDome.
- Submit: Changes the client request status to Completed. You may do this regardless of whether the client request contains unanswered questions.

### Unsigned proposals

- Move to next stage: This moves the proposal to the next stage without changing its status.
- Ignore: When changing the custom status back to Active, this adds the proposal as an automove trigger for the current stage.
- Unlink: Unlinks the proposal from the job. It stays available in TaxDome.

### Documents pending payment (locked by invoices)

- Move to next stage: This moves the documents to the next stage.
- Ignore: When changing the custom status back to Active, this adds the document as an automove trigger for the current stage.
- Unlink: Unlinks the document from the job. It stays available in TaxDome.

### Documents pending signature

- Move to next stage: This moves the documents to the next stage.
- Ignore: When changing the custom status back to Active, this adds the document as an automove trigger for the current stage.
- Unlink: Unlinks the document from the job. It stays available in TaxDome.

### Documents pending approval

- Move to next stage: This moves the documents to the next stage.
- Ignore: When changing the custom status back to Active, this adds the document as an automove trigger for the current stage.
- Unlink: Unlinks the document from the job. It stays available in TaxDome.

### Pending client tasks in chats

- Move to next stage: This moves the chat thread to the next stage without changing its status.
- Ignore: When changing the custom status back to Active, this adds the thread as an automove trigger for the current stage.
- Unlink message: Unlinks the chat thread from the job. It stays active in TaxDome.
- Mark complete: Marks all client tasks as completed.

### Invoices not paid/paid partially

- Move to next stage: This moves the invoice to the next stage without changing its status.
- Ignore: When changing the custom status back to Active, this adds the invoice as an automove trigger for the current stage.
- Unlink: Unlinks the invoice from the job. It stays available in TaxDome.

### Tax return deliveries not completed

- Move to next stage: The tax return delivery link stays on the job. The delivery itself is not affected and continues toward completion.
- Unlink: The tax return delivery is removed from the job. The delivery itself remains available and is not deleted.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

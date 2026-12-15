---
url: https://help.taxdome.com/article/720-automation-examples-basic-applying-folder-templates
category: Work with clients
title: Apply folder templates automatically
---

# Apply folder templates automatically

Let your pipelines do the work for you: automate creating a folder structure for your clients instead of manually creating folders. For example, the recent tax year folder could be added to your tax-return clients once the job is created in the tax return pipeline. Or the whole folder structure could be created at the final stage of onboarding a new client.

## Step 1. How to create a folder template

If you want your folders to be generated automatically, you will need to create a template. You can create one right from the pipeline settings by clicking New template when you add the automation.

While each firm customizes their folder structure depending on their workflow, we can share our best practices for inspiration:

- Folder structure for tax preparation clients
- Folder structure for bookkeeping clients
- Folder structure for payroll clients The most popular way to build a folder structure is to create separate folders for years and services.

## Step 2. Add the “Apply folder template” automation to the pipeline

To add folder structure to your client accounts automatically, you need to ensure that you have added a folder template automation to your pipeline. To do so:

- Open pipeline settings, then add the Apply folder template automation to the stage and select the folder template you have created. You will likely want to select the first stage of your pipeline or the stage where you are expecting actions performed by your client (e.g., Collecting Documents).
- Once the job enters this stage, the folder template is applied to the account. You can use automated messages at the same stage to inform clients about what’s happening and to convey your expectations.

Note

 For the Apply folder template automation, it doesn’t matter if the Automove jobs toggle for the stage is turned on. The automation is triggered automatically and doesn’t require action either from the client or from the firm. Also, no elements are linked to the job when the automation is triggered.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

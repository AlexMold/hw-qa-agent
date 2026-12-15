---
url: https://help.taxdome.com/article/custom-billing-rates-overview
category: Run your firm
title: Billing rates explained
---

# Billing rates explained

Billing rates let you assign different rates to individual team members for specific services. Instead of every team member billing the same service rate, each person can charge their own rate—and TaxDome applies it automatically whenever they log time or create an invoice.

## Billing rates at a glance

A billing rate links one or more services to one or more team members, each at their own rate. When a team member logs time against a linked service, TaxDome looks up the correct rate for that person and applies it automatically—no manual selection needed.

You can find billing rates under Billing > Services & Pricing > Team members billing rates. To raise or lower the billing rates of several services by a percentage at once, update them from the Service items tab.

Each billing rate includes:

- A rate name (e.g., “Tax Advisor,” “Junior Associate”) that identifies the configuration
- One or more team members assigned to that rate
- A list of services, each with its own rate for this group, overriding the default rate set on the service itself

Tip

 For what it costs your firm to have someone do the work, rather than what you bill for it, see employee cost rate.

## How billing rates work

In general, the billing rates workflow is:

- A firm admin or authorized team member creates a billing rate—sets a rate name, selects services, enters a rate for each service, and assigns team members.
- A team member logs time and selects a service. If that service is linked to a billing rate for that team member, TaxDome applies the correct rate automatically. The rate can still be manually adjusted on individual entries if needed.
- Once the work is completed, an invoice is created —from a time entry, from WIP, or manually. The service and team member are carried over, and the billing rate is already applied. No manual rate lookup required.
- The client pays the invoice through the TaxDome client portal. The team member’s name and individual rate are never visible to the client—the client sees only the service name and the billed amount.

## Billing rate vs. default service rate

- Default service rate—The rate set on the service itself, under Billing > Services & Pricing. It applies to every time entry and invoice line item that uses that service, unless a billing rate overrides it.
- Billing rate—A rate configured for a specific team member and service combination. It automatically overrides the default service rate for that person, so seniority-based or individual billing is handled without manual intervention.
- Client rate—A rate set for a specific client account and service. It’s used instead of the team member billing rate or default service rate on that client’s invoices and proposals. Each service uses either client rates or billing rates.

If a team member is not assigned to any billing rate, TaxDome falls back to the default service rate.

Important

 Each team member can belong to only one billing rate. All services that require a specific rate for that person must be added to that same rate.

## Access and permissions

Billing rates are available to the firm owner and admins by default. Team members need the Manage billing rates and Manage services access rights to create, edit, and delete billing rates.

The Manage billing rates right also affects behavior in other parts of TaxDome:

- Time entries: Only team members with both Manage services and Manage billing rates can change the Team member field on a time entry. Team members without these rights log time under their own name only.
- Invoices: The Team member field in invoice line items is visible to anyone with the Manage invoices right, which also grants access to the rate and other invoice amounts on that line item.

## Client view

Billing rates have no visible effect on the client experience. When a client views an invoice in the TaxDome portal or receives it as a PDF, the Team member field is not shown—clients see only the service name and the billed amount.

If an invoice contains multiple line items with the same service billed at different rates for different team members, each appears as a separate service line with no staff names attached.

You can always preview the invoice to see exactly how it looks for the client before sending it.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

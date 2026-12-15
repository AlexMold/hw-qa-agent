---
url: https://help.taxdome.com/article/taxdome-api-mcp-explained
category: Run your firm
title: TaxDome API and firm MCP explained
---

# TaxDome API and firm MCP explained

Note

Firm MCP and the API are part of the AI add-on. Outside the US, contact TaxDome Sales to add it.

MCP for firms and TaxDome’s public API connect TaxDome to the other tools your firm uses. Both only do what the person who connected them can do in TaxDome, within the permissions you choose.

## TaxDome API and firm MCP at a glance

Firm MCP: ask your AI assistant. Connect Claude, ChatGPT, or another assistant, and ask in plain language. It finds information and takes action in TaxDome from the chat you already use. Because the same assistant can also connect to your email, calendar, and spreadsheets, it can work across all of them in one conversation. For example:

- “Which jobs are overdue, and which stage is each one sitting in?”
- “Brief me on the Smith account: open jobs, tasks, recent notes, and unpaid invoices.”
- “Show me every unpaid invoice by client, oldest first.”

The API: automate what should happen every time. Your CRM, scheduler, or notetaker sends information into TaxDome and pulls it out automatically. You set it up once and it runs on its own, like automove in your pipelines, except the trigger can be something that happens in another tool. For example:

- A deal is marked won in HubSpot, and a client account is created in TaxDome from the deal’s details.
- Your notetaker finishes a call summary, and it’s saved as a note on the client’s account.
- A Calendly meeting ends, and the job moves to its next stage.
- Every hour, job stages, assignees, tasks, invoices, and payments are copied into Google Sheets or your own dashboard.

You don’t need a developer to set these up— your AI assistant can write the automation for you.

Tip

For every tool and endpoint you can use, see the full tool catalog.

## Access and permissions

Firm MCP and the API are off until the firm owner, an admin, or a team member with the Manage API & MCP access right turns them on. Each has its own toggle in Settings > API & MCP > API & MCP, so you can turn on one without the other. Firm MCP and the API are part of the AI add-on.

#### Access rights

TaxDome lets an action through only if all three checks allow it:

| Check | What it controls | Where to set it |
| 1. Who can connect | Which team members can use the API or MCP | Settings > API & MCP > Team members |
| 2. What they can see | A connection reaches only the clients and records its creator can access | The team member’s access rights |
| 3. What the connection can do | Read only, Manage, Full access, or a custom mix of Read, Manage, and Destructive (delete) for each area | When you create an API key or approve an MCP connection request. You can change it at any time. If a request goes beyond this level, TaxDome blocks it. |

To give a team member access: in Settings > API & MCP > Team members, select API or MCP next to their name, then click Save changes. Owners, admins, and team members with the Manage API & MCP access right can do this. Team members with API access create their own API keys.

Note

- Reading needs no confirmation. Before deleting anything or contacting a client, such as sending a message, your assistant asks you first.
- Some areas need their feature turned on. This applies to documents, tasks, SMS, email templates, organizers, time entries, and firm members. If a feature is off, requests for that area fail, whatever the access rights.
- “Not found” may mean “can’t see.” The record may exist but be hidden from the team member behind the key or connection. Check whether they can open it in TaxDome before treating it as missing.

#### Rate limits

Firm MCP and the API have separate rate limits, so hitting the limit on one doesn’t affect the other. Each API key has its own per-minute limit. Over the limit, the API returns a 429 error with a Retry-After header that says how many seconds to wait before trying again.

## Connect through firm MCP

Before you start, check that:

- Enable MCP for your firm is on, in Settings > API & MCP > API & MCP
- The MCP checkbox is selected for you, in Settings > API & MCP > Team members

Each connection you make appears on the API & MCP tab in Settings > API & MCP, where you can disconnect it anytime.

### Claude on the web and in the desktop app

- Open TaxDome in the Claude directory and add it, signing in to Claude if it asks.

- Sign in to TaxDome when Claude asks you to. TaxDome opens the connection request. Choose the permissions and click Allow.

- In any chat, open the + menu and turn TaxDome on. To try it, ask “Which of my jobs are overdue?”

On a Claude Team or Enterprise plan, an owner of your Claude organization first adds TaxDome in Organization settings > Connectors. You then go to Customize > Connectors and click Connect.

Tip

Add ready-made skills to Claude for tasks like client briefs and daily briefings.

### Claude Code

Run this once in a terminal, replacing yoursubdomain with your firm’s subdomain:

```
claude mcp add --transport http taxdome https://yoursubdomain.taxdome.com/mcp
```

Then run /mcp inside Claude Code and sign in to TaxDome. Choose the permissions and click Allow.

### ChatGPT

- Open the TaxDome plugin in ChatGPT and click Install plugin, signing in to ChatGPT if it asks.

- Sign in to TaxDome when ChatGPT asks you to, choose the permissions, and click Allow.
- To try it, ask ChatGPT about a client in TaxDome.

On a ChatGPT Business or Enterprise plan, an admin of your ChatGPT workspace may have to allow the TaxDome plugin first.

### Other tools

For Cursor, VS Code, Windsurf, and other MCP clients, add this to your client’s MCP configuration file (for example, mcp.json), replacing yoursubdomain with your firm’s subdomain:

```
{
  "mcpServers": {
    "taxdome": {
      "type": "http",
      "url": "https://yoursubdomain.taxdome.com/mcp"
    }
  }
}
```

The first time it connects, the client opens TaxDome so you can sign in. Choose the permissions and click Allow.

## Connect through the API

Before you start, check that:

- Enable API for your firm is on, in Settings > API & MCP > API & MCP
- The API checkbox is selected for you, in Settings > API & MCP > Team members

Then:

- In Settings > API & MCP, open the API & MCP tab and click Create API key, name it, and choose its access rights. Then click Create key and copy the key from the Your key step. Important Treat the API key like a password. It acts with your TaxDome access, and anyone holding it can act as you.
- Send the key on every request in the Authorization header: Authorization: Bearer <your API key>.
- Send requests to yoursubdomain.taxdome.com/api/v4, replacing yoursubdomain with your subdomain. The tool catalog lists what each endpoint does, and the API docs tab in Settings > API & MCP has the full request and response details.
- Test the connection by calling GET /api/v4/me. It returns who the key acts as and your firm’s details, such as its name, subdomain, and time zone, without changing any data. The key needs read access to Your profile, which every preset includes.

Your API keys appear under Keys and connections. To change a key’s access rights, open its menu and select Edit. To stop it from working, select Revoke, then confirm. Anything using the key loses access right away, and a revoked key can’t be restored.

Note

Every write request (create, update, or delete) needs a unique ID in the Idempotency-Key header, or it’s rejected. Generate a new ID for each operation. If you retry the same request, reuse its ID so the action doesn’t happen twice. This applies only to direct API calls. Firm MCP handles it for you.

You can also add a short reason to a write request in the X-TaxDome-Intent header. It’s saved in your firm’s audit log next to the change, so anyone reviewing it later knows why your integration made it.

## Set up API automations with your AI assistant

You don’t need to write code to use the API. Give your AI assistant the link to the tool catalog, describe what should happen, and ask it to write the automation. For example: “When a deal is marked won in HubSpot, create the client in TaxDome from the deal’s details.” It can write a script, or a workflow for a tool like n8n or Google Apps Script, that you run once and leave on.

Before you turn it on for real clients, test it on a test client first.

## Test on a test client first

There’s no test mode. Whatever firm MCP or the API does in TaxDome really happens, and anything that reaches a client can’t be recalled:

- Emails, chat messages, and texts really send
- Moving a job runs that stage’s automations. They can email or text the client, send a real invoice payable with a live card, or send an engagement letter to real signers.

Before you use a new integration or prompt on real clients:

- Create a test client account in TaxDome with your own email address and phone number, so anything that sends reaches you.
- Add a test job for that client in the pipeline you want to try.
- Run the integration or prompt on that client and check every result: what changed in TaxDome, and what arrived in your inbox.
- When it works the way you expect, use it with real clients.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!

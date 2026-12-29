# n8n workflow
1. Open http://localhost:5678 and complete local n8n setup.
2. Import `ticket-approved.json`. Create a Header Auth credential on the webhook named `X-Desk-Webhook-Key` with the same random value as `N8N_WEBHOOK_KEY` in your private .env.
3. Activate the workflow. Set `N8N_WEBHOOK_URL=http://n8n:5678/webhook/zellijdesk-approved` and recreate the API container.
4. Approve an eligible ticket in the connected UI. The workflow validates metadata, returns a receipt, and n8n records the execution. The API records accepted or failed delivery in its audit log.
No ticket text, credentials, or knowledge documents are forwarded. No real notification or service change is performed by this example. Add approved organization-specific nodes only after security review. Idempotency key is sent; durable receiver-side deduplication/retry is not implemented.

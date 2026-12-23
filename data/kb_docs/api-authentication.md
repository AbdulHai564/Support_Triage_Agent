# API Authentication

## Creating a workspace API token
API access is available on Pro and Team, including the Team trial. Owners and admins can create workspace API tokens under Settings > Developer > API tokens. Pro permits up to 5 active tokens and Team permits up to 20. Each token has a label, an expiry of 90 calendar days from creation and one or more scopes: tasks:read, tasks:write, projects:read or projects:write. The secret is displayed once at creation; Taskly does not reveal it again. Store the token in a secret manager or server environment variable, never in public source code or a client-side application.

## Authenticating requests
Send requests to the fictional API base URL https://api.taskly.example/v1 using HTTPS. Include the header Authorization: Bearer YOUR_TOKEN and the header Content-Type: application/json when sending JSON. Tokens are restricted to the workspace in which they were created and cannot access another workspace. An absent, expired, revoked or malformed token produces HTTP 401 with error code INVALID_TOKEN. A valid token lacking the necessary scope returns HTTP 403 with error code INSUFFICIENT_SCOPE. Free workspaces cannot issue API tokens; access using credentials retained from a former paid plan is rejected with HTTP 403 and code PLAN_REQUIRED.

## Rotation and revocation
Create a replacement token, deploy it to the application, test a read request and then revoke the original token. Revocation takes effect immediately and cannot be undone. Taskly sends a token expiry reminder to the workspace owner seven calendar days before expiration. Removing the token creator from the workspace does not automatically revoke workspace tokens, because the credentials belong to the workspace rather than that person's account. Owners and admins should review token ownership labels when a team member leaves. A password reset revokes personal sessions but does not rotate workspace tokens.

## Troubleshooting and security
Confirm the token expiry, scope, workspace and exact Authorization header format. Do not retry an unchanged 401 or 403 request indefinitely. HTTP 429 is a quota response, not an authentication failure; Pro allows 120 requests per rolling minute and Team allows 600, shared across workspace tokens. When a workspace enters Free, its API tokens are revoked and new tokens must be issued after upgrading. If you suspect a token leak, revoke it immediately and inspect relevant activity. Send support the token label, workspace ID, request ID and timestamp, never the token secret or an unredacted Authorization header.

# Integrations Slack

## Connecting a Slack workspace
Slack notifications are available on Pro ($29 per month) and Team ($79 per month), including the Team trial. A Taskly owner or admin opens Settings > Integrations > Slack > Connect, chooses a Slack workspace and approves the requested permissions. A Slack administrator may need to authorize app installation according to the organization's Slack settings. Each Taskly workspace can connect to one Slack workspace and configure up to 10 channel mappings on Pro or 30 on Team. A channel mapping links a Taskly project to a Slack channel for outbound notifications.

## Events and delivery behavior
The integration supports task creation, assignment changes, completion and due-date reminders. Notifications are outbound only: editing a Slack message does not modify a Taskly task. Due-date reminders are sent at 09:00 UTC on the due date if that event is enabled. Other event notifications normally appear within two minutes. Taskly retries failed deliveries after 1, 5 and 15 minutes, then marks the event Failed in the integration log. The log is available for seven calendar days on both paid plans. Notifications generated before the connection was established are not replayed automatically.

## Troubleshooting missing or repeated messages
Verify that the connection shows Connected, that the project has an enabled channel mapping and that the Taskly Slack app can post to the selected channel. Private channels require the app to be invited to the channel. Check the event type and delivery log before reconnecting. When Slack reports a temporary rate limit, Taskly queues the notification and applies the retry schedule. A delivery may appear twice if Slack accepted a message but the response was lost; provide both message timestamps and the Taskly event ID to support. Removing a duplicate Slack message does not remove its Taskly source task.

## Disconnecting and plan changes
An owner or admin can disconnect Slack from Settings > Integrations. New notifications stop immediately, while messages already posted in Slack remain there. When a workspace moves to Free, the integration stops and must be reauthorized after a paid upgrade. Taskly does not delete Slack channels or messages during a disconnect or workspace deletion. For troubleshooting, provide the Taskly workspace ID, mapped channel name, event ID and approximate UTC time. Never send Slack access tokens to support. If Taskly shows a permission error, involve the Slack workspace administrator rather than changing unrelated Taskly billing or account settings.

# Two Factor Auth

## Enabling an authenticator
Two-factor authentication (2FA) is available on Free, Pro and Team. Open Personal settings > Security > Two-factor authentication and scan the displayed QR code with a compatible authenticator app. Enter the current six-digit time-based code to complete enrollment. Codes rotate every 30 seconds. Taskly accepts the current code and one adjacent 30-second interval on either side to tolerate small clock differences. At enrollment, Taskly generates 10 single-use recovery codes. Store them in a secure location separate from the phone used for authentication. Taskly does not offer SMS codes as a fallback.

## Recovering a lost authenticator
If you lose access to the authenticator, select Use a recovery code on the verification screen and enter one unused code. Each code works once. After signing in, disable the old authenticator and enroll a new one from Security settings. Generating a replacement set invalidates every previous recovery code. If neither the authenticator nor recovery codes are available, contact support to begin manual account verification. Recovery is not guaranteed, and support cannot disclose or generate a current authenticator code for you. A password reset does not remove 2FA.

## Team-wide enforcement
Team workspace owners can enable Require 2FA under Settings > Security. Members who have not enrolled are prompted to configure it before entering that workspace. Other workspaces are unaffected by the policy. On Free and Pro, members can voluntarily enable 2FA, but owners cannot enforce it workspace-wide. Downgrading from Team removes enforcement but does not disable any member's individually configured authenticator. Workspace administrators cannot bypass another member's 2FA or retrieve that member's recovery codes.

## Troubleshooting rejected codes
Enable automatic date and time on the device and ensure that the selected authenticator entry corresponds to the correct Taskly account. Wait for a fresh 30-second code if the current one is about to expire. After 5 incorrect second-factor attempts in a rolling 10-minute window, verification is blocked for 10 minutes. Do not continue guessing during the block. If a recovery code is rejected, check whether it has already been used or replaced. For support, provide the account email, error message and approximate UTC timestamp, but never share a QR secret, live code or recovery code. If a device was stolen, revoke active sessions from another trusted device as soon as possible.

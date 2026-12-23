# Password Reset

## Resetting a forgotten password
Visit the Taskly sign-in page and select Forgot password. Enter the email address associated with your personal account, then submit the request. Taskly displays the same confirmation whether or not an account exists, to prevent account enumeration. A password reset link is valid for 30 minutes and can be used once. Requesting a new link invalidates earlier unused links. Up to 5 reset emails can be requested per email address in a rolling 60-minute window. If the limit is reached, wait until the oldest request leaves that window before trying again.

## When the reset email does not arrive
Most reset emails arrive within five minutes. Check spam, quarantine and the spelling of your email address. If you use an organization-managed mailbox, ask your mail administrator to check whether messages from Taskly are blocked. Open the newest reset message instead of repeatedly clicking an older link. A link may appear invalid if an email scanning service has already opened it; request a new link after confirming the issue with your mail administrator. Never forward a password reset link to support or another workspace member.

## Choosing a password and restoring access
Taskly passwords must contain 12 to 128 characters. Spaces are supported, and a password manager can generate and store a unique password. Taskly rejects passwords found in its known-compromised password list. A successful reset revokes all existing browser and mobile sessions, and sends a notification to the account email. It does not disable two-factor authentication or invalidate workspace API tokens. If two-factor authentication is enabled, you still need a valid authenticator code or unused recovery code when signing in with the new password.

## When self-service recovery is not enough
If you no longer control the registered mailbox, contact support with the account email, workspace ID and approximate last successful sign-in date. Support cannot reveal an existing password or change account ownership based only on a colleague's request. A workspace administrator cannot reset another member's personal password. After 10 failed password attempts within 15 minutes, sign-in is temporarily blocked for 15 minutes; a successful password reset clears that password-attempt lock. For a missing authenticator or lost recovery codes, follow the separate two-factor-auth article instead of repeatedly resetting your password. If you suspect unauthorized access, explicitly mention the suspected compromise when contacting support.

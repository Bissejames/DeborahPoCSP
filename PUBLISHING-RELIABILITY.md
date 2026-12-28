# Website publishing reliability

This change is for the non-production DeborahPoCSP site. The ministry production domain is not modified.

## Helina: what to do after a save

1. Open the [publishing confirmation page](https://bissejames.github.io/DeborahPoCSP/publishing-status/) via the **Start here — Publishing checklist** entry in Pages CMS. Choose **Start editing** before your changes, or continue to checking if you already saved.
2. Save once in Pages CMS, return to the status page, and wait for **Website is up to date**.
3. Open and review the live website; check that removed content is gone.
4. Select the review checkbox and **Confirm and finish**. The page rechecks the same successful release and records confirmation only in this browser. A subsequent save invalidates completion.
5. If an update fails, correct obvious content issues and save once, or contact the administrator. Do not repeatedly toggle publishing.

The checklist is a required operating procedure, not a restriction enforced inside Pages CMS. Pages CMS can save changes and leave the editor independently; the checklist cannot observe unsaved drafts or identify the individual author of a saved commit. It checks the current repository release, not an individual editor's private working copy.

The status page is available after this branch is promoted. It reads public GitHub workflow status and the current release receipt, independently of whether later deployments succeed. If GitHub or the status API is unavailable, or the site itself is unreachable, the page cannot confirm the status.

## Administrator: email setup (pending provider and recipients)

No paid service is required by this implementation, but an authorized SMTP service is required for email delivery. Use a ministry-controlled sender or dedicated account. Do not put credentials or personal recipient addresses in this public repository.

In repository **Settings → Secrets and variables → Actions**, add the following repository secrets:

- PUBLISH_SMTP_HOST
- PUBLISH_SMTP_PORT (465 for implicit TLS, or 587 for STARTTLS)
- PUBLISH_SMTP_USERNAME
- PUBLISH_SMTP_PASSWORD (provider-issued credential; never share it in chat)
- PUBLISH_SMTP_FROM
- PUBLISH_OWNER_EMAIL (Helina)
- PUBLISH_ADMIN_EMAIL

The notification job contacts each recipient separately, so one rejected address does not prevent an attempt to notify the other. Owner email has plain-language next steps and status/editor links. Administrator email also includes the workflow diagnostics link. SMTP acceptance is not proof of inbox delivery.

After branch promotion and setup, run the **Deploy to GitHub Pages** workflow from **main**, choose mode **test-alerts**, and confirm both recipients receive the explicitly marked test email. This mode does not deploy. If unavailable or unconfigured, the alert job reports failure in GitHub rather than claiming notification succeeded.

## Reliability and recovery

- Deployment packages have unique run/attempt names, including an alternate name for a retry. The workflow waits for the selected artifact to become visible before deployment. A failed deployment gets one bounded retry using the same uniquely identified package. Retry cannot fix invalid content.
- Every publish produces a receipt containing the commit SHA and hashes of public HTML pages. Live HTTP verification checks the exact receipt, all generated HTML page bodies, the exact bytes of CMS-managed photos at their versioned browser URLs, and that unpublished or previously published removed routes return HTTP 404/410. Image URLs include a fingerprint of their contents, so replacing a photo under the same filename changes the browser cache key. Validation is retried to allow propagation.
- The first rollout has no previous receipt to enumerate historical deleted routes; current draft routes are still checked.
- When a failure is not superseded by a new update, the workflow tries both email alerts. A failed alert is visible in Actions. Full GitHub outage, workflow syntax error, runner unavailability or cancellation before notification execution can prevent email; there is no independent monitoring service in this architecture.
- Never rerun an older commit after newer content was saved. Use main's latest workflow via **Run workflow → publish** after fixing the cause. Preserve the CMS content, do not revert solely to force a rebuild.
- Public status uses GitHub's anonymous API and may show unknown if rate-limited or inaccessible. The status link is not added to public navigation. It exposes no recipient information, drafts or credentials.
- If moving to a custom domain or another repository in the future, update SITE_URL, EDITOR_URL and the status-page API/CMS URLs and re-run all acceptance tests.

## Tests

Run `python3 -m unittest discover -s tests -p 'test_*.py' -v` and `python3 scripts/build.py`. The branch CI runs without deploying. The final end-to-end deployment and real email delivery must be verified after promotion and SMTP configuration.

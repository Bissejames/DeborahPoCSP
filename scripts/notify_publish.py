"""Send individual, plain-language failure alerts through an approved SMTP account."""
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage

def message(to, sender, role, run_url, status_url, editor_url, stage="deployment"):
    msg = EmailMessage()
    msg["From"], msg["To"] = sender, to
    msg["Subject"] = "Deborah Circle Ministry: website update needs attention"
    body = (
        "Your latest website update could not be confirmed as published. "
        "The earlier version may still be visible, even if you turned publishing off. "
        "Your submitted changes are saved in the editor.\n\n"
        "What to do next:\n"
        "1. Open publishing status and check whether a newer attempt has succeeded.\n"
        "2. In the editor, check the title, URL name, date and photo descriptions. "
        "If something needs correcting, correct it and save once.\n"
        "3. If everything looks right or the issue persists, contact your website administrator "
        "and share this email. Do not repeatedly toggle publishing.\n\n"
        f"Publishing status: {status_url}\nEditor: {editor_url}\n"
    )
    if stage == "content":
        body = "The website could not be prepared from the saved content. Check the editor fields and correct any invalid or missing information.\n\n" + body
    elif stage == "verification":
        body = "The website was deployed, but automatic checks could not confirm all page updates or removals. Contact the administrator promptly if you intended to remove content.\n\n" + body
    else:
        body = "The publishing service could not complete the update. If your content looks correct, you do not need to change it; ask the administrator to retry.\n\n" + body
    if role == "administrator":
        body += (f"\nAdministrator: inspect the workflow, identify the failed stage, and "
                 f"retry from the latest main branch after resolving the cause.\nWorkflow: {run_url}\n")
    msg.set_content(body)
    return msg

def send_alerts(config, smtp_ssl=smtplib.SMTP_SSL, smtp=smtplib.SMTP):
    required = ("SMTP_HOST", "SMTP_USERNAME", "SMTP_PASSWORD", "SMTP_FROM")
    if any(not config.get(key) for key in required):
        raise ValueError("Notification settings incomplete; configure both recipients and SMTP.")
    port = int(config.get("SMTP_PORT") or 465)
    if port not in (465, 587):
        raise ValueError("Use SMTP over TLS on port 465 or STARTTLS on 587.")
    context = ssl.create_default_context()
    failures = []
    for role, key in (("owner", "OWNER_EMAIL"), ("administrator", "ADMIN_EMAIL")):
        try:
            if not config.get(key):
                raise ValueError("Recipient not configured")
            connection = (smtp_ssl(config["SMTP_HOST"], port, timeout=25, context=context)
                          if port == 465 else smtp(config["SMTP_HOST"], port, timeout=25))
            with connection as server:
                if port == 587:
                    server.ehlo(); server.starttls(context=context); server.ehlo()
                server.login(config["SMTP_USERNAME"], config["SMTP_PASSWORD"])
                msg = message(config[key], config["SMTP_FROM"], role,
                              config["RUN_URL"], config["STATUS_URL"], config["EDITOR_URL"], config.get("FAILURE_STAGE", "deployment"))
                if config.get("TEST_ALERT") == "true":
                    msg.replace_header("Subject", "TEST — Deborah Circle Ministry publishing alert")
                    msg.set_content("This is only a test. No website update has failed.\n\n" + msg.get_content())
                if server.send_message(msg):
                    raise RuntimeError("Recipient rejected")
            print(f"Notification accepted by SMTP server for {role}.")
        except Exception:
            # Avoid logging private addresses, server responses or credentials.
            failures.append(role)
            print(f"Notification could not be sent to {role}.", file=sys.stderr)
    if failures:
        raise RuntimeError("One or more notification deliveries failed.")

if __name__ == "__main__":
    try:
        send_alerts(os.environ)
    except Exception:
        print("Publishing alert delivery failed or is not configured. Check repository secrets.", file=sys.stderr)
        sys.exit(1)

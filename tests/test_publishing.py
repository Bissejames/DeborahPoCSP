import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import publish_check as p
import notify_publish as n

class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dist = self.root / "dist"
        self.content = self.root / "content"
        for route in ("", "news/", "publishing-status/", "pages/new/"):
            f = self.dist / route / "index.html"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("Page: " + route)
        for collection in ("pages", "articles"):
            (self.content / collection).mkdir(parents=True)
        (self.content / "articles/draft.json").write_text(json.dumps({"title":"Draft article","published":False}))
        (self.content / "pages/new.json").write_text(json.dumps({"title":"New page","published":True}))
        self.expected = p.create(self.dist, "latest", self.content, {"routes":{"news/deleted/":"previous"}})

    def live(self, base, route, nonce):
        route = route.split("?", 1)[0]
        path = self.dist / (route + "index.html" if route.endswith("/") or not route else route)
        return (200, path.read_bytes()) if path.exists() else (404, b"")

    def test_public_receipt_excludes_draft_and_removed_urls(self):
        r = json.loads((self.dist / "publish-receipt.json").read_text())
        self.assertEqual(set(r["routes"]), {"", "news/", "publishing-status/", "pages/new/"})
        self.assertEqual(self.expected["absent"], ["news/deleted/", "news/draft/"])
        self.assertNotIn("draft", json.dumps(r))

    def test_successful_publish_and_unpublish(self):
        with patch.object(p, "get", side_effect=self.live):
            self.assertEqual(p.verify("https://example.test", self.expected, "x"), (4,2))

    def test_versioned_photo_bytes_verified(self):
        photo = self.dist / "images" / "founder.jpg"
        photo.parent.mkdir()
        photo.write_bytes(b"new photo")
        version = p.digest(photo.read_bytes())
        url = f"images/founder.jpg?v={version}"
        (self.dist / "index.html").write_text(f'<img src="{url}" alt="Founder">')
        expected = p.create(self.dist, "latest", self.content)
        self.assertEqual(expected["receipt"]["images"], {url: version})
        with patch.object(p, "get", side_effect=self.live):
            self.assertEqual(p.verify("https://example.test", expected, "x"), (4, 1))
            photo.write_bytes(b"old photo")
            with self.assertRaisesRegex(ValueError, "photo is missing or stale"):
                p.verify("https://example.test", expected, "x")
            with self.assertRaisesRegex(ValueError, "does not match its version"):
                p.create(self.dist, "bad", self.content)
            photo.unlink()
            with self.assertRaisesRegex(ValueError, "photo is missing or stale"):
                p.verify("https://example.test", expected, "x")

    def test_stale_release_detected(self):
        self.expected["receipt"]["sha"] = "newer"
        with patch.object(p, "get", side_effect=self.live):
            with self.assertRaisesRegex(ValueError, "receipt"):
                p.verify("https://example.test", self.expected, "x")

    def test_stale_page_detected(self):
        (self.dist / "pages/new/index.html").write_text("Old version")
        with patch.object(p, "get", side_effect=self.live):
            with self.assertRaisesRegex(ValueError, "missing or stale"):
                p.verify("https://example.test", self.expected, "x")

    def test_unpublished_page_still_live(self):
        f = self.dist / "news/draft/index.html"
        f.parent.mkdir(); f.write_text("Old article")
        with patch.object(p, "get", side_effect=self.live):
            with self.assertRaisesRegex(ValueError, "still accessible"):
                p.verify("https://example.test", self.expected, "x")

    def test_unpublished_output_rejected(self):
        f = self.dist / "news/draft/index.html"
        f.parent.mkdir(); f.write_text("Draft accidentally built")
        with self.assertRaisesRegex(ValueError, "Unpublished"):
            p.create(self.dist, "bad", self.content)

class NotificationTests(unittest.TestCase):
    def setUp(self):
        self.config = {"SMTP_HOST":"smtp.example.test","SMTP_USERNAME":"test","SMTP_PASSWORD":"not-a-real-password",
                       "SMTP_FROM":"alerts@example.test","OWNER_EMAIL":"owner@example.test",
                       "ADMIN_EMAIL":"admin@example.test","RUN_URL":"https://example.test/run",
                       "STATUS_URL":"https://example.test/status","EDITOR_URL":"https://example.test/editor"}
        self.factory = MagicMock()
        self.server = self.factory.return_value.__enter__.return_value
        self.server.send_message.return_value = {}

    def test_separate_owner_and_admin_emails(self):
        n.send_alerts(self.config, smtp_ssl=self.factory)
        messages = [call.args[0] for call in self.server.send_message.call_args_list]
        self.assertEqual([m["To"] for m in messages], ["owner@example.test","admin@example.test"])
        self.assertIn("contact your website administrator",messages[0].get_content())
        self.assertNotIn("https://example.test/run",messages[0].get_content())
        self.assertIn("https://example.test/run",messages[1].get_content())

    def test_owner_delivery_failure_does_not_stop_admin_alert(self):
        self.server.send_message.side_effect = [OSError("simulated"), {}]
        with self.assertRaises(RuntimeError):
            n.send_alerts(self.config, smtp_ssl=self.factory)
        self.assertEqual(self.server.send_message.call_count,2)

    def test_missing_secrets_is_explicit_failure(self):
        del self.config["OWNER_EMAIL"]
        with self.assertRaises(RuntimeError):
            n.send_alerts(self.config, smtp_ssl=self.factory)
        self.assertEqual(self.server.send_message.call_args.args[0]["To"], "admin@example.test")

    def test_test_email_is_clearly_labeled(self):
        self.config["TEST_ALERT"]="true"
        n.send_alerts(self.config, smtp_ssl=self.factory)
        msg=self.server.send_message.call_args_list[0].args[0]
        self.assertIn("TEST", msg["Subject"])
        self.assertIn("No website update has failed",msg.get_content())

if __name__ == "__main__":
    unittest.main()

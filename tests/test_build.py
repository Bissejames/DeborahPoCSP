import json
import pathlib
import shutil
import tempfile
import unittest
from unittest.mock import patch
import sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
import build as b

class SiteTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=pathlib.Path(self.temp.name)
        shutil.copytree(b.ROOT/"content",self.root/"content")
        shutil.copytree(b.SITE,self.root/"site")
        self.out=self.root/"dist"
        self.patch=patch.multiple(b,ROOT=self.root,SITE=self.root/"site",DIST=self.out)
        self.patch.start()
    def tearDown(self):
        self.patch.stop();self.temp.cleanup()
    def write(self,path,data):
        (self.root/"content"/path).write_text(json.dumps(data))
    def entry(self,slug="outreach",published=True,**extra):
        return {"title":"Community Outreach","slug":slug,"published":published,"layout":"feature","body":"<h2>New heading</h2><p><strong>New text</strong> and <em>more</em></p><ul><li>First item</li></ul><p><a href=\"https://example.com\">Learn more</a></p>","cover":"/images/about-cms/about.png","cover_alt":"Photo of ministry work",**extra}
    def build(self):
        b.build();return (self.out/"index.html").read_text()
    def test_baseline_sections(self):
        html=self.build()
        for section in ["about","vision","founder","mentorship","fundraising","donate","programs","gallery","podcast","who","involve","contact"]:
            self.assertIn(f'id="{section}"',html)
        self.assertIn("News &amp; Updates",html)
        self.assertNotIn("{{FIELD:",html)
        self.assertTrue((self.out/"images").is_dir())
    def test_about_rich_text_photo_and_restore(self):
        path=self.root/"content/about.json";original=path.read_text();data=json.loads(original)
        data["body"]='<h2>New heading</h2><p>Updated <strong>paragraph</strong>.</p><img src="/images/about-cms/about.png" alt="Ministry photo">'
        self.write("about.json",data);html=self.build()
        self.assertIn("<h2>New heading</h2>",html);self.assertIn("<strong>paragraph</strong>",html)
        self.assertIn('alt="Ministry photo"',html)
        path.write_text(original);self.assertNotIn("New heading",self.build())
    def test_new_page_navigation_article_publish_unpublish_delete(self):
        self.write("pages/outreach.json",self.entry(navigation=True))
        self.write("articles/news.json",self.entry(slug="news",date="2026-12-24"))
        html=self.build();self.assertIn('href="pages/outreach/"',html)
        page=self.out/"pages/outreach/index.html"
        self.assertIn('<base href="../../">',page.read_text())
        self.assertIn("New heading",page.read_text())
        self.assertIn("news/news/",(self.out/"news/index.html").read_text())
        self.assertTrue((self.out/"news/news/index.html").exists())
        self.write("pages/outreach.json",self.entry(published=False,navigation=True))
        self.assertNotIn('href="pages/outreach/"',self.build());self.assertFalse(page.exists())
        (self.root/"content/articles/news.json").unlink();self.build()
        self.assertFalse((self.out/"news/news/index.html").exists())
    def test_title_only_entries_keep_stable_routes(self):
        page = self.entry(navigation=True)
        article = self.entry(date="2026-12-24")
        for entry in (page, article):
            entry.pop("slug")
        self.write("pages/community-outreach.json", page)
        self.write("articles/ministry-update.json", article)
        self.assertIn('href="pages/community-outreach/"', self.build())
        self.assertTrue((self.out/"news/ministry-update/index.html").exists())
        page["title"] = "Changed title"
        article["title"] = "Updated announcement"
        self.write("pages/community-outreach.json", page)
        self.write("articles/ministry-update.json", article)
        self.assertIn("Changed title", self.build())
        self.assertIn("Updated announcement", (self.out/"news/ministry-update/index.html").read_text())
        page["published"] = article["published"] = False
        self.write("pages/community-outreach.json", page)
        self.write("articles/ministry-update.json", article)
        self.build()
        self.assertFalse((self.out/"pages/community-outreach/index.html").exists())
        self.assertFalse((self.out/"news/ministry-update/index.html").exists())

    def test_filename_routes_are_safe_and_stable(self):
        from pathlib import Path
        for name in ("Upper Case.json", "ሰላም.json", "a"*120+".json"):
            slug = b.entry_slug(Path(name), {})
            self.assertTrue(b.SLUG.fullmatch(slug))
            self.assertLessEqual(len(slug), 80)
            self.assertEqual(slug, b.entry_slug(Path(name), {"title": "Edited title"}))
        self.assertNotEqual(b.entry_slug(Path("a b.json"), {}), b.entry_slug(Path("a+b.json"), {}))
        self.assertEqual(b.entry_slug(Path("old-filename.json"), {"slug": "old-address"}), "old-address")

    def test_draft_preview_not_public(self):
        self.write("pages/draft.json",self.entry(slug="draft",published=False,navigation=True))
        self.assertNotIn("pages/draft/",self.build())
        self.assertFalse((self.out/"pages/draft/index.html").exists())
        b.build(preview=True,output=self.root/"preview")
        self.assertIn("Draft preview",(self.root/"preview/pages/draft/index.html").read_text())
    def test_gallery_upload_and_reorder(self):
        p=self.root/"content/gallery.json";data=json.loads(p.read_text())
        shutil.copy(self.root/"site/images/about-cms/about.png",self.root/"site/images/new-photo.png")
        data["items"].insert(0,{"image":"/images/new-photo.png","alt":"New ministry photo"})
        self.write("gallery.json",data);html=self.build()
        self.assertLess(html.index("images/new-photo.png"),html.index("images/gallery/"))
        self.assertTrue((self.out/"images/new-photo.png").exists())
    def test_replacing_photo_under_same_filename_changes_rendered_url(self):
        path = self.root/"site/images/about-cms/about.png"
        before = b.image_url("/images/about-cms/about.png")
        self.assertIn(before, self.build())
        path.write_bytes(b"different photo bytes for cache-version test")
        after = b.image_url("/images/about-cms/about.png")
        self.assertNotEqual(before, after)
        rendered = self.build()
        self.assertIn(after, rendered)
        self.assertNotIn(before, rendered)
        self.assertEqual((self.out/"images/about-cms/about.png").read_bytes(), path.read_bytes())

    def test_invalid_content(self):
        for bad in ['<script>alert(1)</script>','<a href="javascript:alert(1)">Link</a>','<img src="/images/no.png" alt="Missing">','<img src="/images/about-cms/about.png">']:
            with self.assertRaises(ValueError): b.rich(bad)
        self.write("pages/invalid.json",self.entry(slug="../outside"))
        with self.assertRaises(ValueError):self.build()
    def test_duplicate_slug(self):
        self.write("pages/one.json",self.entry())
        self.write("pages/two.json",self.entry())
        with self.assertRaises(ValueError):self.build()
    def test_all_layouts(self):
        for layout in ["standard","wide","feature"]:
            self.write("pages/"+layout+".json",self.entry(slug=layout,layout=layout))
        self.build()
        for layout in ["standard","wide","feature"]:
            self.assertIn('entry-shell '+layout,(self.out/"pages"/layout/"index.html").read_text())

if __name__=="__main__":unittest.main()

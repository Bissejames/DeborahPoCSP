"""Build the ministry website from validated JSON content; standard library only."""
import argparse
import hashlib
import unicodedata
import json
import re
import shutil
from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DIST = ROOT / "dist"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TAGS = {"p","h1","h2","h3","h4","h5","h6","strong","b","em","i","u","s","del","ul","ol","li","blockquote","a","img","br","hr","figure","figcaption","pre","code","table","thead","tbody","tr","th","td","div","span"}
VOID = {"img","br","hr"}


def text(value):
    if not isinstance(value, str):
        raise ValueError("Expected text")
    return escape(value)


def image_url(value):
    if not isinstance(value, str):
        raise ValueError("Expected an image path")
    path = PurePosixPath(unquote(value).removeprefix("/"))
    if (not path.is_relative_to("images") or ".." in path.parts or
        path.suffix.lower() not in IMAGE_EXTENSIONS or not (SITE/path).is_file()):
        raise ValueError(f"Image must refer to an existing uploaded photo: {value!r}")
    version = hashlib.sha256((SITE/path).read_bytes()).hexdigest()
    return quote(path.as_posix(), safe="/") + "?v=" + version


def safe_url(value, video=False):
    if not isinstance(value, str) or not value or any(ord(c)<32 or c=="\\" for c in value):
        raise ValueError("Invalid link")
    v = urlsplit(value)
    if video:
        if v.scheme != "https" or v.hostname not in {"drive.google.com","www.youtube.com","youtube.com","www.youtube-nocookie.com"} or v.username or v.password:
            raise ValueError("Use a Google Drive or YouTube embed URL")
        if not (v.path.startswith("/embed/") or (v.hostname=="drive.google.com" and v.path.startswith("/file/d/") and v.path.endswith("/preview"))):
            raise ValueError("Use an embed/preview video URL")
    elif v.scheme:
        if v.scheme not in {"https","http","mailto","tel"} or (v.scheme in {"https","http"} and not v.hostname):
            raise ValueError("Only public web, email and telephone links are supported")
    elif v.netloc or value.startswith("//") or ".." in PurePosixPath(unquote(v.path)).parts:
        raise ValueError("Invalid internal link")
    elif value.startswith("/"):
        value=value[1:]
    return escape(value,quote=True)


class RichText(HTMLParser):
    """Allow formatted editorial content; never allow arbitrary code or embeds."""
    def __init__(self, paragraph_attrs=""):
        super().__init__(convert_charrefs=True)
        self.parts=[];self.stack=[];self.paragraph_attrs=paragraph_attrs

    def handle_starttag(self, tag, attrs):
        if tag not in TAGS:
            raise ValueError(f"Unsupported rich-text element: {tag}")
        a=dict(attrs)
        out=""
        if tag=="a":
            if a.get("href"):out=' href="'+safe_url(a["href"])+'"'
            if a.get("title"):out+=' title="'+text(a["title"])+'"'
        if tag=="img":
            alt=a.get("alt","")
            if not alt.strip():raise ValueError("Add a description (alt text) to each inserted photo")
            out=' src="'+image_url(a.get("src"))+'" alt="'+text(alt)+'" loading="lazy" decoding="async"'
        if tag=="p":out+=self.paragraph_attrs
        self.parts.append("<"+tag+out+">")
        if tag not in VOID:self.stack.append(tag)

    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)

    def handle_endtag(self,tag):
        if tag in VOID:return
        if not self.stack or self.stack[-1]!=tag:raise ValueError("Malformed rich text")
        self.stack.pop();self.parts.append("</"+tag+">")

    def handle_data(self,data):self.parts.append(escape(data,quote=False))

    def handle_comment(self,data):pass

    def result(self):
        self.close()
        if self.stack:raise ValueError("Unclosed rich-text element")
        return "".join(self.parts)


def rich(value, attrs=""):
    if not isinstance(value,str):raise ValueError("Expected formatted text")
    parser=RichText(attrs);parser.feed(value);return parser.result()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def list_items(section, items):
    result=[]
    for item in items:
        if section in {"gallery","fundraising"}:
            alt=item["alt"]
            if not alt.strip():raise ValueError("Add a photo description")
            img=f'<img src="{image_url(item["image"])}" alt="{text(alt)}"/>'
            if section=="gallery":result.append(f'<div class="gallery-item">{img}</div>')
            else:result.append(f'<div class="fund-card">{img}<div class="fund-card-body"><p>{text(item["caption"])}</p></div></div>')
        elif section=="programs":
            result.append(f'<div class="program-video-block"><iframe src="{safe_url(item["url"],True)}" allow="autoplay" title="{text(item["video_title"])}"></iframe><h4>{text(item["title"])}</h4> <p>{text(item["description"])}</p></div>')
    return "\n".join(result)


def render_fields(template,content):
    about=content["about"]
    repl={"EYEBROW":text(about["eyebrow"]),"HEADING":text(about["heading"]),"PARAGRAPHS":rich(about["body"])}
    for key in ("main","secondary"):
        if not about[key+"_alt"].strip():raise ValueError("About photo descriptions are required")
        repl[key.upper()+"_IMAGE"]=image_url(about[key+"_image"])
        repl[key.upper()+"_ALT"]=text(about[key+"_alt"])
    for i,k in enumerate(("mentorship","empowerment","maternal_support"),1):
        repl[f"PILLAR_{i}_HEADING"]=text(about[k+"_heading"])
        repl[f"PILLAR_{i}_BODY"]=text(about[k+"_body"])
    template=re.sub(r"\{\{ABOUT_([A-Z_0-9]+)\}\}",lambda m:repl[m[1]],template)
    def field(section,key,kind,attrs=""):
        value=content[section][key]
        try:
            if kind=="rich-text":return rich(value,attrs)
            if kind=="image":return image_url(value)
            if kind=="url":return safe_url(value)
            if kind=="video":return safe_url(value,True)
            if kind=="list":return list_items(section,value)
            if kind=="number":
                if type(value)!=int or value<0:raise ValueError("Enter a nonnegative whole number")
                return str(value)
            return text(value)
        except (ValueError,TypeError,KeyError) as err:raise ValueError(f"{section}.{key}: {err}") from err
    template=re.sub(r"\{\{RICHATTR:FIELD:([^:]+):([^:]+):rich-text:([0-9a-f]*)\}\}",lambda m:field(m[1],m[2],"rich-text",bytes.fromhex(m[3]).decode()),template)
    return re.sub(r"\{\{FIELD:([^:]+):([^:]+):([^}]+)\}\}",lambda m:field(*m.groups()),template)


def entry_slug(path, entry):
    """Keep old links; otherwise derive a stable route from the CMS filename."""
    legacy = entry.get("slug")
    if legacy not in (None, ""):
        if not isinstance(legacy, str) or not SLUG.fullmatch(legacy) or len(legacy) > 80:
            raise ValueError(f"{path.name}: invalid legacy URL name")
        return legacy
    stem = path.stem
    if SLUG.fullmatch(stem) and len(stem) <= 80:
        return stem
    # Unusual or long filenames must not break the whole website. Retain a
    # deterministic suffix to distinguish names that normalize to the same text.
    normalized = unicodedata.normalize("NFKD", stem).encode("ascii", "ignore").decode().lower()
    prefix = re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")[:63].rstrip("-") or "entry"
    suffix = hashlib.sha256(stem.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{suffix}"


def entries(collection, preview=False):
    found=[];slugs=set()
    for path in sorted((ROOT/"content"/collection).glob("*.json")):
        entry=read(path)
        slug=entry_slug(path, entry)
        entry["slug"]=slug
        if slug in slugs:raise ValueError(f"Duplicate URL name: {slug}")
        slugs.add(slug)
        if not entry.get("published",False) and not preview:continue
        if not entry.get("title","").strip():raise ValueError(f"{path.name}: a title is required")
        if entry.get("layout","standard") not in {"standard","wide","feature"}:raise ValueError("Invalid layout")
        if collection=="articles":date.fromisoformat(entry["date"][:10])
        entry["rendered_body"]=rich(entry.get("body",""))
        if entry.get("cover"):
            if not entry.get("cover_alt","").strip():raise ValueError("Cover photo description required")
            entry["rendered_cover"]=f'<img class="entry-cover" src="{image_url(entry["cover"])}" alt="{text(entry["cover_alt"])}" decoding="async"/>'
        found.append(entry)
    return found


EXTRA_CSS="""<style>
.entry-shell{padding:120px 24px 75px;max-width:850px;margin:auto;min-height:65vh}
.entry-shell.wide{max-width:1160px}.entry-shell.feature{max-width:1000px}
.entry-shell h1{font-family:'Cormorant Garamond',serif;font-size:clamp(2.4rem,5vw,4rem);line-height:1.15;margin:0 0 24px}
.entry-content{font-size:1rem;line-height:1.8}.entry-content>*{margin:0 0 1em}
.entry-content h2,.entry-content h3,.entry-content h4{font-family:'Cormorant Garamond',serif;line-height:1.2;margin-top:1.4em}
.entry-content ul,.entry-content ol,.about-text ul,.about-text ol{padding-left:1.5em}
.entry-cover,.entry-content img,.about-text img{max-width:100%;height:auto}
.entry-cover{display:block;width:100%;max-height:560px;object-fit:cover;margin:0 0 25px;border-radius:4px}
.entry-content a{color:#84601d;text-decoration:underline}.entry-date{color:var(--text-mid);margin-bottom:20px}
.news-list{list-style:none;padding:0}.news-list li{border-bottom:1px solid var(--border);padding:20px 0}
.news-list h2{font-family:'Cormorant Garamond',serif;font-size:1.85rem}
.extra-nav{position:relative;color:white;font-size:.78rem;text-transform:uppercase}
.extra-nav summary{cursor:pointer;color:var(--gold-light);list-style:none;white-space:nowrap}
.extra-nav div{position:absolute;top:100%;right:0;min-width:190px;background:var(--navy);padding:12px;display:grid;gap:12px;z-index:110}
.extra-nav:not([open]) div{display:none}.mobile-menu .extra-nav div{position:static}
.mobile-menu{max-height:calc(100vh - 72px);overflow:auto}.preview-notice{background:#fff4cc;color:#332700;padding:10px;text-align:center}
@media(max-width:1100px){.nav-links{display:none}.nav-hamburger{display:flex}}
</style>"""


def generated_shell(home, title, body, depth):
    # Base keeps original image paths, navigation hashes and internal content links
    # rooted at the GitHub Pages project, not at the GitHub domain root.
    head,rest=home.split("<!-- HERO -->",1)
    footer=rest[rest.index("<!-- FOOTER -->"):rest.index("<script>",rest.index("<!-- FOOTER -->"))]
    head=head.replace("<head>",'<head><base href="'+("../"*depth)+'">',1)
    head=re.sub(r"<title>.*?</title>","<title>"+text(title)+" | Deborah Circle Ministry</title>",head,count=1)
    script="<script>function toggleMenu(){document.getElementById('mobile-menu').classList.toggle('open')}function closeMenu(){document.getElementById('mobile-menu').classList.remove('open')}</script>"
    return head+body+footer+script+"</body></html>"


def build(preview=False, output=None):
    dist=Path(output) if output else DIST
    content={p.stem:read(p) for p in (ROOT/"content").glob("*.json")}
    template=render_fields((SITE/"index.template.html").read_text(encoding="utf-8"),content)
    pages=entries("pages",preview);articles=entries("articles",preview)
    articles.sort(key=lambda e:(e["date"],e["slug"]),reverse=True)
    nav='<details class="extra-nav"><summary>More</summary><div><a href="news/">News &amp; Updates</a>'+''.join(f'<a href="pages/{e["slug"]}/">{text(e["title"])}</a>' for e in pages if e.get("navigation"))+'</div></details>'
    template=template.replace("{{EXTRA_NAV}}",nav).replace("</head>",EXTRA_CSS+"</head>",1)
    if re.search(r"\{\{(?:ABOUT_|FIELD:|RICHATTR:|EXTRA_NAV)",template):raise ValueError("Unresolved content field")
    outputs={"index.html":template}
    for collection,items in (("pages",pages),("news",articles)):
        for entry in items:
            draft='<div class="preview-notice">Draft preview — not published</div>' if not entry.get("published") else ""
            when=f'<p class="entry-date">{text(entry["date"][:10])}</p>' if collection=="news" else ""
            body=f'<main class="entry-shell {entry.get("layout","standard")}">{draft}<p class="section-eyebrow">{"News &amp; Updates" if collection=="news" else "Deborah Circle Ministry"}</p><h1>{text(entry["title"])}</h1>{when}{entry.get("rendered_cover","")}<div class="entry-content">{entry["rendered_body"]}</div></main>'
            outputs[f'{collection}/{entry["slug"]}/index.html']=generated_shell(template,entry["title"],body,2)
    listing=''.join(f'<li><p class="entry-date">{text(e["date"][:10])}</p><h2><a href="news/{e["slug"]}/">{text(e["title"])}</a></h2></li>' for e in articles)
    outputs["news/index.html"]=generated_shell(template,"News & Updates",f'<main class="entry-shell"><p class="section-eyebrow">Ministry updates</p><h1>News &amp; Updates</h1><ul class="news-list">{listing}</ul>{"" if listing else "<p>Check back for ministry news and announcements.</p>"}</main>',1)
    if dist.exists():shutil.rmtree(dist)
    dist.mkdir(parents=True);shutil.copytree(SITE/"images",dist/"images")
    for path,rendered in outputs.items():
        target=dist/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(rendered,encoding="utf-8")
    status_dir = SITE / "publishing-status"
    if status_dir.exists():
        shutil.copytree(status_dir, dist / "publishing-status")
    print(f"Built {len(outputs)} content pages in {dist}")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--preview",action="store_true",help="Include drafts. Never deploy this output publicly.")
    parser.add_argument("--output",type=Path,help="Separate output location")
    args=parser.parse_args()
    if args.preview and not args.output:parser.error("--preview requires separate --output")
    build(args.preview,args.output)

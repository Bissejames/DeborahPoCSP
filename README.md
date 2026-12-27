# Deborah Circle Ministry — Phase 2

Extends the existing About PoC (base commit 94b6f6cb23eaa88c9fc31e30a94f1d4012c8d194). The original template, images, section IDs, styles, navigation and integrations are retained. The original production domain is separate and unchanged.

## Architecture
- .pages.yml defines editable fixed section JSON files and two JSON collections (pages and articles).
- site/index.template.html preserves existing layout and uses typed field placeholders.
- scripts/build.py validates fields and sanitizes visual HTML using an allowlist, builds the original index, /pages/<slug>/, /news/<slug>/ and /news/.
- site/images is the CMS media library; generated URLs work on GitHub Pages project paths. Image files are copied unchanged, with a 5 MB CMS upload limit, rather than transformed automatically.
- The public build excludes unpublished pages/articles; an explicit local preview build can include drafts. Public Git history and uploaded images are not private.
- The main deploy job is guarded by a main-only condition. The development branch workflow builds an artifact only, never deploys GitHub Pages.

## Run
Requires Python 3.9+ (no runtime third-party packages).
    python3 scripts/build.py
    python3 -m http.server 8000 --directory dist
    python3 -m unittest discover -s tests -v

Local preview including drafts:
    python3 scripts/build.py --preview --output preview
    python3 -m http.server 8001 --directory preview

Do not deploy preview output. For Pages CMS editor steps see OWNER-GUIDE.md.

## Rollout and limitations
For the approved PoC rollout, select main in Pages CMS to edit the GitHub Pages test website at https://bissejames.github.io/DeborahPoCSP/. Saving changes to main triggers its automatic deployment. The phase2-editable-site branch builds an artifact only and remains available for development. The ministry production domain is not connected and requires separate approval for any rollout. The current public repo is not a private storage location, even for draft JSON/media. Full-site preview before saving is not configured; the tested Entry history menu opens GitHub commits rather than restoring content directly. Helina's independent sign-in and owner-experience testing are outstanding. Actual media upload, inline photo with alt text, article creation, unpublishing and manual correction were verified on the deployed PoC. Keep donation destinations fixed; non-payment links can be edited in fixed sections; footer and contact values are separate, so update both if they change. Existing subscription forms still have no backend.

## QA
Eight local simulated owner-flow tests validate section presence, content edit and correction, image selection and gallery reordering, all three layouts, page and article listing/navigation, unpublish/delete, draft preview isolation, unsafe content rejection and duplicate slug detection. The live CMS schema, test account sign-in, user-created page, article creation and publication, automatic routing, existing image selection, actual JPEG upload, cover and inline image rendering with alternative text, manual correction and unpublishing were verified. Helina's independent sign-in has not been tested. Hosted Chromium smoke tests passed on 1440×900 desktop and 390×844 mobile in Actions run 51675310741. See TEST-RESULTS.md for evidence and remaining acceptance checks.

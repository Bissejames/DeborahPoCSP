# Phase 2 development verification — December 24, 2026

Base: 94b6f6cb23eaa88c9fc31e30a94f1d4012c8d194 (the latest About CMS commit on main).
Development branch: phase2-editable-site. Initial tested code: bb0ad14a21080659a8df85ef49ad802d41b3cb64. Latest verified test commit: 07bf55d281d6da6f2a6e5362d03203382e9c3bbf.
GitHub Actions run: https://github.com/Bissejames/DeborahPoCSP/actions/runs/51673650251

## Passed locally
- Eight unittest cases: original section presence, rich About headings/paragraphs/inline photo and correction, page/article creation and navigation, publishing/unpublishing/deletion, exclusion of public drafts and isolated draft preview, gallery upload simulation and reorder, three layouts, invalid rich HTML and duplicate slugs rejected.
- Baseline comparison: all 12 original tabbed sections have matching normalized text, image addresses, alternative text and link destinations. All 24 referenced source photographs were retrieved from the current repository; no replacement art was generated.
- Original main content and workflow remain unchanged; no production domain or account settings changed.

## Passed on GitHub Actions
- Static site built successfully.
- Browser tests at 1440×900 desktop and 390×844 mobile: home, About navigation, original section hashes, images, mobile menu, generated page in menu, generated article listing/link and no document-level horizontal overflow. Network requests outside the test site were blocked by the browser harness; third-party video/donation/font behavior was not exercised.
- First browser CI attempt failed at setup because ubuntu-latest resolved to Ubuntu 26.04, unsupported by pinned Playwright. Pinned Ubuntu 24.04 and used a virtual environment; rerun passed.
- Development-site artifact uploaded. Artifact ID 17803529460; expires Dec 31, 2026. This is a downloadable build, not a public website deployment.

## Authenticated Pages CMS acceptance
- Signed in with the existing repository account and selected the development branch. All 14 fixed sections, New Pages and News and Articles loaded. About rich-text editor and entry-history menu opened successfully.
- Created a temporary page with a title, slug, formatted heading, paragraph, list, existing photo, publication and navigation flags. CMS saved to GitHub and triggered a successful development build: https://github.com/Bissejames/DeborahPoCSP/actions/runs/51674707063.
- Unpublished the page and disabled navigation using CMS; verified both flags in GitHub. Created a temporary unpublished article with a publication date and rich content. Article save triggered a successful build: https://github.com/Bissejames/DeborahPoCSP/actions/runs/51674830500.
- Both temporary entries remain unpublished; main and production remain unchanged. No actual historical restore or new photo upload was performed. The existing About content was inspected but not changed.
- An intermittent image-load assertion and a subsequent scroll timeout on a hidden mobile image exposed smoke-test timing problems. The harness now waits for decoding and handles hidden photos separately. Final build, desktop and mobile browser smoke tests and artifact upload all passed: https://github.com/Bissejames/DeborahPoCSP/actions/runs/51675310741.

## Deployed PoC acceptance — December 24–26, 2026
- Approved Phase 2 merge to main on Dec 24: 581f8efb9bdc9aae42e1aa06e739c9be7f613d13. Successful GitHub Pages deployment: https://github.com/Bissejames/DeborahPoCSP/actions/runs/51676009169. The two temporary development test entries were removed before merging. The separate production ministry domain was not changed.
- User edited About and independently created, published, navigated to, and renamed a new page. The page remains published at https://bissejames.github.io/DeborahPoCSP/pages/test-test/. The menu is under More, not an extra top-level link.
- Created and publicly verified a clearly marked sample article via Pages CMS, including title, publication date, rich content, existing cover photo and automatic news listing: https://github.com/Bissejames/DeborahPoCSP/actions/runs/52057503679.
- Deliberately revised the title, then used Entry history. Selecting a past revision opened a GitHub commit in a new tab; no native restore action was available in this tested interface. Corrected the title with the editor and saved as unpublished; confirmed the public listing was empty: https://github.com/Bissejames/DeborahPoCSP/actions/runs/52057638939.
- Uploaded a renamed copy of an existing ministry JPEG through the actual browser file picker (cms-uat-photo-test.jpg), used it as cover and inserted it inline with the slash Image command, selected it and saved ALT text. Verified both images decoded at 1000px width with expected alt attributes on the public article: https://github.com/Bissejames/DeborahPoCSP/actions/runs/52057845508. This is an actual new media upload, not simply existing image selection.
- After the test, switched publishing off; verified repository draft flag and empty public listing after refresh: https://github.com/Bissejames/DeborahPoCSP/actions/runs/52057937224. The sample draft and media file are intentionally retained for owner practice; users can access the media file directly because the repo and site are public. No user-created entries were deleted.

## Outstanding acceptance
- Helina's independent invitation and sign-in; actual CMS deletion of a disposable page; owner experience assessment and formal handoff. Historical one-click restoration is not available through the tested CMS history menu; administrator-assisted recovery remains necessary for unknown prior content. Full rendered preview before saving is not present. The published PoC is a post-save review site.
- Full rendered pre-save browser preview and one-click historical recovery are not provided or verified natively. The development build can preview saved content after a branch edit. Unsaved edits stay in browser; published entries can be corrected by editing again; older history may require admin help.
- Do not store confidential drafts in public GitHub. No production rollout or preview hosting settings were modified.
- Separate approval required for any production migration or additional hosting setup; no live production domain changes.

## Deployment failure during owner testing — December 26, 2026
- Owner correctly saved the article as unpublished, but GitHub Pages deployment run 52059314611 failed to find its uploaded artifact. A retry reported duplicate artifacts in the same run. Existing public output remained online; the content change itself was saved. Trigger a fresh deployment from current main rather than retrying that same run again. This is a deployment failure, not a CMS publishing flag error.

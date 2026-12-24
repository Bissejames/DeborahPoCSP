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

## Outstanding acceptance
- Owner invitation and independent sign-in, actual new-photo upload, real historical restore, actual publication of an article via CMS, and a publicly hosted browser preview remain unverified. Existing image selection and simulated publication were tested.
- Full rendered pre-save browser preview and one-click historical recovery are not provided or verified natively. The development build can preview saved content after a branch edit. Unsaved edits stay in browser; published entries can be corrected by editing again; older history may require admin help.
- Do not store confidential drafts in public GitHub. No production rollout or preview hosting settings were modified.
- Approval required to promote to the existing PoC test website or provision a separate preview site; no live production domain changes.

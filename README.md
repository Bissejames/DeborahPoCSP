# Deborah Circle Ministry About page proof of concept

## Implementation

The supplied archive contains one HTML entry point with inline styling and JavaScript, two standalone CSS files unreferenced by that entry point, and an image collection. About is the section with the ID `about` in that page. Desktop navigation, the mobile menu, hero links, and footer links select sections by hash. The script toggles the selected section and its active links, uses `history.replaceState`, honors direct links such as `#about`, and uses the logo to return to the home view.

- `.pages.yml` describes the About editor and its dedicated media folder. The editor exposes the eyebrow, heading, paragraph list, three pillar cards, two photos, and their descriptions.
- `content/about.json` is the editable content. Pages CMS saves it to the selected branch. Choose `main` for this PoC.
- `site/index.template.html` preserves the supplied markup, styling, and JavaScript. All 24 image references that previously targeted the live domain are relative and use byte-identical files from the archive. The two About photos are in a separate folder so the CMS media picker covers only About assets. Embedded logos, fonts, external video links, and PayPal links retain their source behavior. The archive's Subscribe button has no wired backend.
- `scripts/build.py` renders escaped plain text and validated photo references into static HTML using Python’s standard library. It copies images to `dist/`. The initial output uses the source content and images.
- `.github/workflows/pages.yml` builds and deploys the generated site on pushes to `main`; it can also run manually. The workflow uploads only `dist/`. A CMS save is designed to trigger this workflow through the GitHub App's commit.

## Run locally

Requires Python 3.9 or newer. From the extracted project directory:

```sh
python3 scripts/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [local About preview](http://127.0.0.1:8000/#about).

## Publish the test website

1. Open [Bissejames/DeborahPoCSP](https://github.com/Bissejames/DeborahPoCSP). The public repository uses the `main` branch.
2. In [Settings → Pages](https://github.com/Bissejames/DeborahPoCSP/settings/pages), set **Source** to **GitHub Actions**. Leave the custom domain field empty.
3. Open **Actions → Deploy to GitHub Pages → Run workflow**, select **main**, and run it if a successful deployment has not already completed.
4. Open the test URL shown on the workflow's deployment record and append `#about`. Confirm the original About section and both photos load.

## Connect Pages CMS and test

1. Open [Pages CMS](https://app.pagescms.org/), sign in with the GitHub account that manages the PoC, and review its requested permissions. At the GitHub App installation screen, choose **Only select repositories** and select **DeborahPoCSP**. Open that repository and branch **main** in Pages CMS. **About** should appear in the sidebar.
2. Open **About**, append a distinct test marker to the heading, revise a paragraph, and save. For the photo check, switch the main image to the other bundled About photo and update its description. Check GitHub for the resulting commit and its successful **Deploy to GitHub Pages** run. If no run appears, check the selected branch, GitHub Actions settings, and whether branch rules blocked the app's commit. Manually dispatching the workflow can isolate a build problem. Acceptance still requires a subsequent save that deploys automatically.
3. Open the test URL in a fresh browser tab. Open **About** from the menu and via `#about`, then confirm the marker, revised paragraph, and photo. Check a desktop tab, the mobile menu, and the logo link back to Home. Check that gallery photos load if you open Gallery. Avoid submitting donations or forms during the test.
4. Restore the original heading, paragraph, photo and description through Pages CMS. Verify the restore deploys. If an invalid image path ever fails a build, reselect an existing image and save. Git history also supports reverting a CMS commit.
5. After authorization, invite the ministry owner by email through **Collaborators** in Pages CMS. The owner can edit content through Pages CMS with the invitation. Share `OWNER-GUIDE.md` and the verified test URL. Repeat the heading save and verification using the owner’s access for final acceptance.

## Verification status

- Passed locally: archive integrity, CMS schema/data field alignment, dependency-free build, and source/output markup equivalence after normalizing the bundled image paths and HTML entity for an apostrophe. Confirmed all 24 local image files resolve under a GitHub Pages project path and match the supplied bytes.
- Passed locally: simulated CMS data save with changed heading, paragraphs and photo; safe handling of text characters and spaces in filenames; rejection of a missing image; restoration of the original content.
- Passed in a simulated document: original navigation JavaScript selected all 12 section hashes, honored a direct About link, closed the mobile menu and returned home.
- Pending: browser visual and interactive checks, actual GitHub deployment, Pages CMS connection and save-triggered deployment, and owner sign-in. Local Chromium could not start because the environment blocked a socket it needs. External fonts, video playback and payment flows were outside the local checks.

## References

- [GitHub Pages custom deployment workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [Pages CMS quick start](https://pagescms.org/docs/quick-start/)
- [Pages CMS collaborators](https://pagescms.org/docs/configuration/collaborators/)

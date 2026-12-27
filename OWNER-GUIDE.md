# Helina's website editing guide

## Getting started (test environment)
Your administrator will send an invitation from Pages CMS. The PoC test website is https://bissejames.github.io/DeborahPoCSP/. It is separate from the ministry's production website.
1. Open https://app.pagescms.org/ and sign in using the invited email address.
2. Open DeborahPoCSP; for this test, choose **main** in the branch menu. Direct link: https://app.pagescms.org/github/Bissejames/DeborahPoCSP/main
3. The left menu lists Home, About, Vision and Mission, Founder, Mentorship, Fundraising, Giving and Donations, Programs, Gallery, Podcast, Who We Serve, Get Involved, Contact, Footer, New Pages, and News and Articles.

Saving on main automatically rebuilds the PoC test website; existing section edits publish only after the deployment and live website checks succeed. New pages and articles remain unpublished until you switch Publish to website on. Do not edit the development branch unless your administrator directs you to.

## Required: confirm every website update

Use **Start here — Publishing checklist** in Pages CMS or open https://bissejames.github.io/DeborahPoCSP/publishing-status/ directly.

1. Choose **Start editing**. Pages CMS opens in another tab.
2. Make your changes and save once. Return to the confirmation page.
3. Choose **Check again** if necessary. Wait until **Website is up to date** appears.
4. Choose **Open live website** and review your intended change. For a removal or a saved draft, verify that it is not visible.
5. Return, tick the review checkbox and select **Confirm and finish**. The page rechecks the latest release before recording completion.

If you already saved directly in Pages CMS, start at step 3. Confirmation is stored in your own browser and applies only to the verified release. A newer save requires fresh confirmation. Pages CMS cannot stop you leaving its editor without completing these steps; do not treat the update as finished until the checklist says it is complete. If publishing fails, follow the on-screen guidance or contact the administrator.

## Edit an existing page
1. Select the section (for example, About).
2. Change the heading or click inside the formatted story. Press Enter for a new paragraph; use the editor toolbar for heading styles, bold, italic, links and lists. Use the visual editor rather than source code.
3. To add a photo within formatted text, start a new paragraph, type `/`, choose **Image**, then choose **Upload** (or select an existing image). Choose the photograph from your computer and wait for it to appear in the media library. Select the image and click **Select**. Click the inserted image, select **ALT** on the toolbar, enter a short meaningful description and click **Save alt text**. For an existing cover photo field, use Select, Upload or Replace and update its description beside it.
4. Check the wording and images in the editor before selecting **Save**. The editor is not an exact preview of the rendered website.
5. Complete the required publishing confirmation checklist above.

## Gallery, campaigns and program videos
Open the relevant section; add a row to add another photo or video, fill in its description and reorder or remove rows using the list controls. For video, use a Google Drive preview address or YouTube embed address, not a regular watch link. Ask the administrator for help if necessary.
Use JPG, PNG or WebP for normal photographs; preferably resize very large images to around 1600 pixels wide before uploading. The upload limit is 5 MB per file. The original photos are preserved. Do not delete a media file if another page uses it.

## New page
1. Select **New Pages** and **New entry**.
2. Enter a page title and a short, unique URL name, e.g. community-outreach. Use lowercase letters, numbers and hyphens only. The resulting address is /pages/community-outreach/.
3. Choose Standard, Wide or Feature with cover photo. All support formatted text and inline images; Wide provides more room, and Feature puts more emphasis on a cover photo.
4. Enter the content and optionally select a cover photo with a description.
5. Leave **Publish to website** off until ready. Turn **Show in main navigation** on if the page should appear under More after publishing.
6. Select **Create entry**. When ready, open it again, turn Publish to website on, then Save. Complete the publishing confirmation checklist and look under **More** in the main menu; new pages do not appear as separate top-level menu items.
7. Turn Publish to website off to remove the page from the generated site and menu while retaining the entry. Complete the confirmation checklist and check that the page is no longer accessible. Use Delete only when certain. Avoid changing a URL name on an already shared page because old links will stop working.

## Article or announcement
1. Select **News and Articles**, then New entry.
2. Add title, URL name, publication date, layout, cover photo and formatted content.
3. Leave Publish to website off for a draft. When ready, switch it on and save. The article automatically appears in More → News & Updates, newest dates first. Its address is /news/your-url-name/. Complete the publishing confirmation checklist.
4. To remove an article, turn Publish off or delete the entry. Complete the checklist to confirm the article is no longer accessible.

## Drafts, preview and recovery
- Unsaved edits may be kept in the browser's Pages CMS local draft (not shared across devices). A saved unpublished page or article stays out of the built public site, but the current GitHub repository is public; never store private information in a saved draft or upload.
- The rich-text editor lets you review formatting before saving; an exact live full-site preview is not configured. For a full-site preview, ask the administrator to prepare a separate development build. Saving edits to existing sections on main publishes them directly to the PoC.
- If you make a mistake before saving, use Undo or discard the editor draft. If already saved, reopen the section, correct the content and save again.
- Pages CMS has an **Entry history** button next to Save. Selecting an earlier revision opens its GitHub commit; it does not automatically restore the old content. If you know what was wrong, edit the content back and save. For a large accidental deletion or an older version whose contents you do not know, contact your administrator to recover it.
- The original website's subscriptions are not connected to a mailing service. Do not expect the Subscribe or Join buttons to collect addresses.

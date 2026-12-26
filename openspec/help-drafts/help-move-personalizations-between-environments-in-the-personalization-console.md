---
page_keys: []
source-element: features/move-personalizations-between-environments-in-the-personalization-console
status: draft
screenshots: []
---
# Move personalizations between environments

Take tested personalizations from one application to another. Only administrators see **Move between environments**.

## Export

1. In the Explore view, choose a model, a module or the whole application.
2. Open **Move between environments** and press **Choose elements**.
3. Untick what should not move and press **Export**. A file is downloaded.

Types that cannot be exported are named above the list. The file holds no password, key or secret.

## Import

1. In the other application, open **Move between environments** and choose the file.
2. Check the preview: each element is added, changed, unchanged or refused, with the reason. Nothing has changed yet.
3. Added elements are ticked. Tick a changed one only if you want to overwrite the element there.
4. Press **Import**. Each element reports its own result; a failure does not stop the others.

You are now working on revision round 1 for the existing frontend implementation.

Context:
- The frontend is already built and working.
- Do NOT rebuild the project from scratch.
- Do NOT change anything unrelated to the requested fixes.
- Preserve the current structure, routing, components, and overall styling as much as possible.
- Inspect the feedback screenshots in the folder `revision_feedback_round1/` and use them as references for the issues to fix.

Goal:
Apply the following UI/UX fixes carefully and keep the app stable.

---

## Fix 1: Center the "Admin" title

Reference image:
- `revision_feedback_round1/Locate_Admin_in_middle.png`

Issue:
- On the admin page, the word "Admin" is not positioned correctly.

Required fix:
- Move the "Admin" title so it is horizontally centered in the page.
- Keep it on the same horizontal line area where it already exists.
- Do not move it to another section.
- Preserve the rest of the admin layout.

---

## Fix 2: Allow spaces in user input fields and enforce word limits correctly

Reference images:
- `revision_feedback_round1/3al_Tayer_entered_text_issue.png`
- `revision_feedback_round1/Specify_what_u_need_issue.png`

Issue:
- In `3al Tayer` mode, the input field is not allowing the user to press space.
- In `Customed` mode, the input field also does not allow spaces.
- Because of this, the entered text becomes one long joined word and the word-limit logic is wrong.

Required fix:
- Allow normal typing with spaces in both input fields.
- The user must be able to type multiple words normally.
- Enforce the word limit by counting words, not by blocking the space key.

Detailed behavior:
1. In `3al Tayer` mode:
   - Allow normal spaces.
   - Limit input to **maximum 8 words**.
   - If the user reaches 8 words, prevent additional words from being added.
   - Do not prevent typing spaces between earlier words.
   - Keep the word counter behavior accurate.

2. In `Customed` mode:
   - Allow normal spaces.
   - Limit the "Explain more" field to **maximum 15 words**.
   - Enforce the limit by word counting.
   - Keep the UI responsive and user-friendly.

Implementation note:
- Trim repeated spaces safely.
- Do not count empty space as a word.
- Use robust word counting logic.

---

## Fix 3: Replace bad cropped assets with better appropriate images

Reference images:
- `revision_feedback_round1/1_Croped_products_issue.png`
- `revision_feedback_round1/2_Croped_products_issue.png`

Issue:
- Some cropped product images look bad or incomplete.
- Some product cards show broken/poorly cropped visuals.
- The hero/product visual at the top is also not good enough.

Required fix:
- Replace the bad cropped assets with appropriate, visually clean grocery/product images.
- Use suitable assets that match the product names and fit the e-commerce grocery theme.
- Make the site look polished and believable.

Detailed requirements:
1. Hero section:
   - Replace the current bad cropped image with a good grocery bag / shopping bag image containing food or groceries.
   - The image should visually fit the green/teal color palette of the website.
   - It should align nicely with the existing hero section layout.

2. Product cards:
   - Replace missing/bad product images with proper images that suit the corresponding product names.
   - Ensure no broken or blank-looking product visuals.
   - Keep the images clean, centered, and consistent in card layout.
   - Make sure image rendering is stable and does not distort the cards.

3. Asset handling:
   - Use stable local assets in the project, preferably under `public/assets`.
   - Avoid fragile or broken paths.
   - Preserve performance and visual consistency.

---

## Fix 4: Improve Admin page notifications and logs behavior

Reference images:
- `revision_feedback_round1/After_uploading_file_logs.png`
- `revision_feedback_round1/After_Clear_logs.png`

Issue:
- After selecting/uploading a file, the Logs section immediately shows basic messages like:
  - file selected
  - preview loaded
  - upload prepared
- After clearing, it also shows a log about clearing.
- This is not the desired behavior.

Required fix:
### A) File selected / preview loaded behavior
When the admin selects a file:
- Show a popup notification / toast at the **top middle** of the page.
- The popup should indicate that the file was uploaded/selected successfully.
- The popup should remain visible for about **5 seconds** and then disappear automatically.
- The Logs section should remain **empty** at this stage.

### B) Clear button behavior
When the admin clicks `Clear`:
- Show a popup notification / toast at the **top middle** of the page.
- The popup should indicate that the selected file was cleared successfully.
- The popup should remain visible for about **5 seconds** and then disappear automatically.
- The Logs section should remain **empty** after clear.

### C) Logs section behavior
The Logs section should only be used after clicking `Post`.

When the admin clicks `Post`:
- Use the Logs section to show processing progress/status messages.
- Since backend functionality is not connected yet, simulate realistic progress updates in the UI.

Example placeholder processing states:
- `Preparing upload...`
- `Reading file...`
- `Embedding data...`
- `Storing vectors in Qdrant...`
- `Upload completed successfully.`

Behavior requirements:
- The Logs section should help the admin track what is happening after pressing `Post`.
- Before `Post`, keep Logs empty.
- After `Post`, show a sequential, user-friendly progress flow.
- Make the experience polished and easy to understand.

---

## Additional implementation constraints

- Keep the current frontend architecture.
- Make only targeted fixes.
- Do not break working pages or navigation.
- Keep styling aligned with the existing design.
- Keep responsive behavior intact.
- Make sure the app still runs successfully after the modifications.

---

## What to do before editing
1. Inspect the current implementation.
2. Inspect the screenshots in `revision_feedback_round1/`.
3. Explain briefly what you are going to change.
4. Then apply the fixes.

## After editing
Provide:
1. A short summary of what you changed.
2. The files you modified.
3. Any assumptions you made.
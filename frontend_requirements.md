You are working on my SaaS e-commerce platform frontend only.

Goal:
Build the full frontend UI first, exactly matching the uploaded screenshots and handwritten mockups, so I can review the design, button behavior, and page navigation before we connect the AI agent logic.

Project context:
- This is a SaaS platform with two types of users:
  1) normal end users who interact with the AI assistant and browse products
  2) admin users who upload new items later
- For this task, focus only on the UI, routing, state, and interactions.
- Do NOT connect the notebook agent logic yet.
- Do NOT implement Qdrant, embeddings, or backend functionality yet.
- Use placeholder/mock behavior where needed.
- Make the UI smooth, responsive, and stable. Avoid crashes and broken navigation.

Tech stack to use:
- Next.js + React
- Tailwind CSS
- shadcn/ui
- Framer Motion

Design rules:
- Mimic the uploaded platform screenshots as closely as possible:
  - platform_homepage.jpeg
  - platform_homepage_rest of the page.jpg
  - platform_homepage_second part.jpeg
- Mimic the handwritten mockups closely:
  - 1_Placing_Ai_Assistant_popup.jpeg
  - 2_Ai_assistant_chosing mode.jpeg
  - 3_3al_Tayr_chating_mode.jpeg
  - 4_Custom_Chating_mode.jpeg
  - 5_Signin_Page.jpeg
  - 6_Admin_page.jpeg
- Match the colors, spacing, rounded corners, positions, and general style.
- Keep the user icon in the top-right corner on the homepage exactly as shown.
- Use clean SaaS-style visuals with polished animation and premium UX.
- Make everything responsive for desktop and smaller screens.

Important behavior:
1) Homepage
- Build the e-commerce homepage like the screenshots.
- Include the floating AI assistant icon in the lower-right area as shown in the sketch.
- Make the floating icon animate on hover.
- On page load, the assistant should feel welcoming and visible without being intrusive.

2) AI assistant popup
- When the floating AI assistant icon is clicked, open a medium popup window based on 2_Ai_assistant_chosing mode.jpeg.
- The popup should have:
  - a close button at top-right
  - a maximize/expand button
  - the exact welcoming text: “Morning, How can i help U”
  - two big clickable buttons:
    - left: “3al Tayer”
    - right: “Customed”
  - an info “i” icon at bottom-right
- When hovering over the info icon, show this exact caution:
  “our Assistant may do some mistakes. Please verify labels and nutrition details on the physical product packaging before purchase.”
- Use motion/animation when the popup opens and closes.

3) 3al Tayer chat mode
- Clicking “3al Tayer” opens the design in 3_3al_Tayr_chating_mode.jpeg.
- This is a simple direct chat interface.
- Show a fixed caution message at the top:
  “This mode gives direct answers. Want details and ask for nutrients? Go for Customed mode.”
- Add a message input at the bottom.
- Limit input to 8 words maximum.
- Show direct responses in a chat-style layout.
- Keep the screen clean and simple.

4) Customed chat mode
- Clicking “Customed” opens the design in 4_Custom_Chating_mode.jpeg.
- Show the title exactly:
  “Specify what u need”
- Add selectable nutrition chips:
  - high protein
  - low fat
  - low sugar
  - gluten-free
  - vegan
  - nut-free
  - high calcium
- These should be horizontally scrollable like a slider because the panel is small.
- Allow selecting more than one chip.
- At the bottom, add a text field for more details.
- Limit the text field to 15 words maximum.
- When the user selects nutrition chips and types details, animate the transition and then show a normal chatbot state where the user can ask another query and get another response.
- Use smooth motion and clear feedback for selected states.

5) Sign-in page
- Clicking the user icon in the homepage opens the sign-in page based on 5_Signin_Page.jpeg.
- Put a cart emoji/avatar in the top-middle circle.
- Show two buttons:
  - User
  - Admin
- The User button must be visible but not clickable.
- Only the Admin button is clickable.
- When Admin is clicked, show username and password fields.
- Use these credentials:
  - username: admin
  - password: 202101214
- Add validation and clear error feedback.

6) Admin page
- After successful admin login, show the design in 6_Admin_page.jpeg.
- Include:
  - admin avatar at the top middle
  - “Upload New Items” section
  - file upload input
  - uploaded file preview
  - button: “Post”
  - button: “Clear”
  - Logs section below
- The Post and Clear buttons should behave logically in the UI.
- After clearing, the selected file preview should disappear.
- The Logs area should show progress-style messages such as:
  - file selected
  - preview loaded
  - upload prepared
  - item posted
- For now, do not connect to any database or embedding pipeline. Just prepare the frontend and state.

Navigation and routing:
- Build the app so each button and action navigates to the correct page or modal.
- Make sure the flow feels natural:
  homepage -> assistant popup -> 3al Tayer or Customed -> chat interface
  homepage -> user icon -> sign in -> admin login -> admin page
- Keep routing stable and avoid broken links.

Engineering requirements:
- Build modular reusable components.
- Keep code clean and organized.
- Add proper loading states, hover states, selected states, and empty states.
- Prevent crashes and runtime errors.
- Validate word limits in the inputs.
- Make the UI feel polished, responsive, and production-ready.
- If anything is unclear, ask me before making assumptions.

Very important:
- Frontend only for now.
- Do not wire the notebooks or backend agent logic yet.
- Do not implement Qdrant or embeddings yet.
- First complete the UI and navigation exactly as described.
- After finishing, summarize what files/components you created and what is ready for the next step.
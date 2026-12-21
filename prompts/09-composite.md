# Render with the iSpoof chat screen

Use ui/ispoof/chat.css, ui/ispoof/NOTICE.md and shorts/visual.py. The pinned iSpoof display is the production UI. Keep the existing classes, contact photo, asymmetric bubble corners, image rounding and sender mapping. Use its .shorts overrides for V3 dark mode. Never use a screenshot of a complete conversation as the animation.

Place the black strip over continuous vertical gameplay. Set the full page geometry before frame one of each page. Reveal only the current and past entries. Keep the first claim legible at frame zero, then reveal new items in six frames. Clear on the next page's first bubble. Retain the header only on page 1. Omit editor chrome, camera, device frame, system clock and platform branding.

Check the tallest page, widest word, critical attachment text and longest Blue pair on a phone-size preview. Correct overflowing pages and retime before export. Keep the bottom action readable. Run python3 -m shorts render SLOT. Inspect review.mp4 and technical.json. Correct any frame, duration or mix problem before review. Never rename a test render as a completed video.

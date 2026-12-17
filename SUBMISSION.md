# SignCaption — IRIS 5 submission pack (draft, not submitted)

Submit at https://www.sign-speak.com/hackathon — target by 2026-12-21,
deadline 2027-01-01 12:59 CST. **Do not submit before 大总管 approves.**

## One-liner
SignCaption: Deaf creators upload a sign-language video and get English
text, timed captions and an editable SRT in under a minute — powered by
Sign-Speak IRIS 5 (`iris.5.glance`).

## Description (paste-ready)
Deaf creators who post signed videos to YouTube/TikTok still caption them
by hand. SignCaption closes that loop with the new Sign-Speak API:
drag in a video, watch it move processing → ready → queued → completed,
then review the transcript as timed segments. Clicking a timestamp jumps
the player to that moment; each segment is editable inline and can be
rated 👍/👎, which posts segment feedback (with your correction) back to
the API so the model learns from real creator fixes. Export the edited
SRT, or download the original caption_file SRT from the API. History is
kept locally so creators can re-export without re-running (and
re-paying for) a translation.

Built on the three things the new API does that a plain upload→text demo
doesn't: timed segments, the SRT caption_file, and per-segment feedback.
Zero backend cost: the static page calls the API directly with the
creator's own key (CORS-open), and an optional 150-line Python proxy
keeps a secret key server-side for self-hosting.

Verified live 2026-12-17: sample ASL clip (18.6s) → 2 timed segments,
confidence 0.98, ~35s end to end; feedback and usage endpoints exercised.

## Links
- Live demo: https://muse-gs32.github.io/signcaption/ (bring your own
  free key from client.sign-speak.com; "Try the sample ASL video" button)
- Repo: https://github.com/muse-gs32/signcaption
- Screenshot: docs/screenshot.png

## Demo video script (~90s, screen record + voiceover)
1. (0:00) "Deaf creators caption their own videos by hand. SignCaption
   does it with Sign-Speak IRIS 5." — show landing page.
2. (0:10) Click "Try the sample ASL video"; narrate status changes
   queued → in_progress → completed (~35s, can speed-ramp).
3. (0:45) Result: transcript + 2 timed segments. Click a timestamp,
   player jumps. Edit a word inline.
4. (1:05) 👍 one segment, 👎 + correction on the other — "feedback goes
   straight back to the API."
5. (1:20) Download edited SRT; show it open. "Ready for YouTube."
Voiceover: needs user recording (English script above; phonetic version
on request) OR silent captions-only cut. Warn user a day ahead.

## Checklist before submit
- [ ] 大总管 approves this pack
- [ ] Demo video recorded + uploaded (YouTube unlisted ok?)
- [ ] Confirm submission form fields at sign-speak.com/hackathon
- [ ] Screenshot final (docs/screenshot.png)

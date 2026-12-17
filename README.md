# SignCaption — captions for Deaf creators

Sign-Speak IRIS 5 Hackathon ($7,500) prototype. Upload a sign-language
video → English transcript + timed caption segments (click a timestamp to
jump, edit inline, 👍/👎 per segment) → downloadable SRT (edited, or the
original from the API). History in localStorage. Model `iris.5.glance`.

**Live demo:** https://muse-gs32.github.io/signcaption/
(Bring your own free Sign-Speak key — it stays in your browser and is sent
only to api.sign-speak.com. Click "Try the sample ASL video" to test.)

## Run locally (key stays server-side)
```sh
python3 server.py          # http://127.0.0.1:8765
```
Secret key source: env `SIGN_SPEAK_API_KEY`, or
`~/workspace/deals/claimed/sign-speak.txt`
(`SIGN_SPEAK_API_KEY=` / `SIGN_SPEAK_BASE_URL=`, mode 600).
Base URL default `https://api.sign-speak.com/v1`.
The static page also works standalone (GitHub Pages): with no proxy it
calls the API directly with the visitor's own key (API allows CORS from
any site; use a publishable key with a quota for public deployments).

## API surface — live-verified 2026-12-17
- `GET /models` → iris.5.glimpse/glance/view/gaze active
- `POST /files` multipart, `purpose` field **before** `file`;
  purpose is `"input"` (or `"fine_tune"`) → 201, processing → ready
- `POST /sign/translations` `{input:{file_id}|{url}, model:"iris.5.glance",
  response_format:"srt"}` → 202 queued → in_progress → completed with
  `text`, timed `segments` (id/start/end/text), `confidence`,
  `caption_file` {file_id, mime_type, presigned SRT url, expires_at}
  (without `response_format:"srt"`, caption_file is null)
- `POST /feedback` `{segment_id, rating:"good"|"bad", correction?, comment?}` → 201
- `GET /usage?start_time=<epoch>` → quota: input_seconds limit 36000s
  (600 min) rolling 30d on this hackathon account; console balance
  $100 / 400 credits, expires 2027-12-17
- Sample ASL video (18.6s) translated in ~35s, 2 segments, confidence 0.98

## Status (2026-12-17)
Activated, key claimed, three-step flow + feedback + usage all verified
against the live API; local end-to-end test passed. Target: submit by
2026-12-21 (deadline 2027-01-01 12:59 CST). See SUBMISSION.md.

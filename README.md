# hrp-media

Public image host for HRP Travel social posts (Buffer pulls images from here).

- `studio/` holds the post templates in HRP's house style: off-white background, Instrument Serif headlines with blue accent words, small letter-spaced blue kicker, the real logo (`studio/logo.png`, never altered), and hrptravel.com at the bottom.
- `posts/YYYY-MM-DD/` holds the rendered PNGs.
- Public URL of a file: `https://raw.githubusercontent.com/brandonmarciano7-ux/hrp-media/main/<path>`

## Render

```
python3 studio/render.py spec.json
```

Templates (all 1080x1350, 4:5): `t_faq.html` (KICK, HEAD, BODY, SIZE), `t_headline.html` (KICK, HEAD, BODY, SIZE), `t_number.html` (NUM, NUMSIZE, HEAD, BODY, SIZE, ARROW=none|block), `t_poll.html` (KICK, HEAD, A, B, SIZE), `t_steps.html` (KICK, HEAD, ITEMS, SIZE). Wrap accent words in `<b>…</b>`. See `posts/samples/` for examples.

# Friday 4 December 2026 — the world on one page

Entry for the make.fun contest "Sum up 4 December's world news in one
image" (news-image-20261204).

The image is a code-drawn broadsheet: one page that names the day,
leads with the strongest story of 4 December 2026, maps where the
day's news happened, and lists dozens of dated, attributed stories
across regions and fields so a reader who missed the day can tell
what happened from the image alone.

- `entry.png` — the finished page, drawn by `draw.py`
- `draw.py` — the drawing program (Pillow, flat vector scenes, no
  network, deterministic)
- `main.py` — the contest entrypoint: it checks the image against
  the gate limits and copies it to the output directory, so two
  runs write identical bytes

License: MIT.

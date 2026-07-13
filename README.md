# Charmander GitHub Profile Pet

## Setup
Sprites already included in `sprites/`:
- `dp_frame1.png` / `dp_frame2.png` — Diamond/Pearl style bounce animation
- `hs_frame1.png` / `hs_frame2.png` — HeartGold/SoulSilver style bounce animation

On each request, one of the two sets is picked at random and looped
3 times (see `LOOPS` in `app.py`) to make a short greeting animation.
White backgrounds are auto-converted to transparent.

1. Install deps: `pip install -r requirements.txt`
2. Run locally: `python app.py`, then open `http://localhost:5000/`

## Deploying (Render, same as Claire)
1. Push this folder to a GitHub repo.
2. On Render: New -> Web Service -> connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Once deployed, you'll get a URL like `https://charmander-pet.onrender.com`

## Embedding in your GitHub profile README
Add this to your profile repo's `README.md`:

```markdown
![Charmander](https://charmander-pet.onrender.com/charmander.gif)
```

## Notes
- Render's free tier spins down after inactivity, so the first load after
  a while will be slow (~30-50s cold start) — same as you saw with Claire.
- GitHub's image proxy (camo) caches the image for a while based on the
  `Cache-Control` header (currently set to 5 minutes in `app.py`), so it
  won't re-randomize on literally every page view, just periodically.
- The greeting text uses IST, hardcoded for you (Abhi). Change the `IST`
  offset or the name in `get_greeting_text()` if that ever needs to change.

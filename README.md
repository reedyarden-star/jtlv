# JTLV website

Static site for jtlv.org. Netlify publishes this repository's `main` branch.

- `index.html` – the whole page (styles and scripts are inside it)
- `img/` – photos and logo
- `netlify.toml` – Netlify settings

Updates: changes pushed to `main` go live on jtlv.org automatically.

## Events list

The events list on the page is generated from `events.json` by `python3 tools/update_events.py`
(it rewrites the block between the `EVENTS` and `EVBTN` markers in `index.html`).
`tickchak` holds events on sale in the JTLV Tickchak account; `coming` holds announced events with no ticket page yet.

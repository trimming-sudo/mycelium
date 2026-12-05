# mycelium promo kit

Ready-to-post copy and assets for launching **mycelium 2.6.0**. Everything here
is written to be pasted as-is; replace the `<...>` placeholders with your setup.

The only thing this kit cannot do is press publish. Post from your own accounts
and answer the comments — that part is the promotion.

## Assets

| File | Size | Use |
|---|---|---|
| [`docs/demo.gif`](demo.gif) | 3.9 MB | README hero, long demo (9 s, menu + food rally) |
| [`docs/demo-social.gif`](demo-social.gif) | 1.4 MB | X, Mastodon, Telegram, Reddit (4 s, clean growth) |
| [`docs/social-preview.png`](social-preview.png) | 1280×640 | GitHub **Settings → Social preview** |
| [`docs/promo-square.png`](promo-square.png) | 1080×1080 | Telegram, Instagram, Product Hunt gallery |

Direct links for posts:

```
https://raw.githubusercontent.com/trimming-sudo/mycelium/main/docs/demo-social.gif
https://raw.githubusercontent.com/trimming-sudo/mycelium/main/docs/promo-square.png
https://raw.githubusercontent.com/trimming-sudo/mycelium/main/docs/social-preview.png
```

## Alt text

Use this when a platform asks for an image description.

**demo-social.gif**

```
Animated terminal recording: a glowing cyan and violet fungal network grows
across a dark background. Pink food dots appear and the threads rush toward
them, branching and fusing into a dense web.
```

**social-preview.png**

```
Dark card with the word mycelium and a mushroom emoji. The tagline reads "A
living, glowing fungal network that grows in your terminal." On the right is a
terminal screenshot of the cyan network, and below it the install command and
the GitHub URL.
```

**promo-square.png**

```
Square version of the mycelium card: a large terminal screenshot of the glowing
network on top, and the title, tagline, feature chips and GitHub URL below.
```

## Positioning

**One line (EN):** A living, glowing fungal network that grows in your terminal.

**One line (RU):** Живая светящаяся грибница, которая растёт прямо в терминале.

**Elevator pitch:** mycelium is a terminal toy that simulates a bioluminescent
fungal network. Colonies spread, sniff out food, branch, fuse and flash when
they feed. Mushrooms sprout and puff spores, old strands decay, and new colonies
germinate in the empty parts of the screen. It is one Python file with no
dependencies, 12 themes, mouse support and a live theme picker.

**Proof points to repeat:**

- one Python file, standard library only, Python 3.10+
- 12 themes: aurora, pandora, cordyceps, amethyst, catppuccin, tokyonight,
  toxic, crimson, nord, gruvbox, dracula, solarized
- live theme picker with color swatches and arrow-key preview
- adjustable colony spacing with `--cluster` and `[` / `]`
- settings panel with saved theme, spacing, speed, decay and FPS
- presets: calm, balanced, bloom, chaos
- PNG snapshots of the live network with `s`
- food rallies every tip at 2.3× speed
- mushrooms, drifting spores, decay and re-colonisation
- transparent background, tmux and tiling-WM friendly
- native Windows support in Windows Terminal (keyboard only)
- installable with pipx on every platform and with `yay` on Arch
- `--seed` for reproducible runs, MIT license

---

## Show HN

Post Tuesday–Thursday, around 14:00–17:00 UTC. Link the repository, put the GIF
in the first comment or rely on the README preview.

**Title**

```
Show HN: Mycelium – a glowing fungal network that grows in your terminal
```

**Body**

```
Hi HN — I built mycelium, a terminal toy that simulates a bioluminescent
fungal network.

A spore lands and threads creep out. They sniff for food, branch, fuse with
each other and flash when they feed. Mushrooms sprout and puff spores into the
dark, old strands decay, and new colonies germinate in the empty parts of the
screen so the picture never repeats.

There are 12 palettes (Catppuccin, Tokyo Night, Nord, Gruvbox, Dracula,
Solarized...) with a live picker: arrow keys preview a theme on the network
behind the menu.

It is one Python file, standard library only. The screen is a grid of
brightness values drawn with ▀/▄ and 24-bit color. Only changed cells are
redrawn, and dark cells keep the terminal background, so opacity and blur show
through. The mouse drops food and every tip sprints to it.

Demo and source: https://github.com/trimming-sudo/mycelium

I would love feedback on the growth model, and on CPU use in very large
terminals.
```

**First comment (optional, for context)**

```
A few implementation notes:

- The world is a grid of brightness values, two per character cell. Drawing
  uses ▀ and ▄, so one cell carries two vertical samples.
- Everything decays a little each frame. Growth is just "write brightness into
  the field", and the old web fades on its own.
- Colonies are placed with farthest-point sampling, so they do not bunch up in
  the middle. When one dies out, a new one is seeded in the emptiest region.
- Dropping food sets a global lure for up to nine seconds; tips ignore normal
  targets and run to it faster.
- No dependencies, no build step: `python3 mycelium.py`.

Happy to answer anything about the rendering or the simulation.
```

---

## Reddit

### r/unixporn

Use the GIF as the post image. r/unixporn requires `[OC]` and a details
comment.

**Title**

```
[OC] mycelium — a living bioluminescent network growing in my terminal
```

**Post body**

```
A little generative thing I wrote: fungal colonies grow across the terminal,
branch, fuse, eat, and decay. Dropping food makes every tip sprint to it.
Mushrooms sprout and release drifting spores.

It is one Python file with no dependencies, so it runs anywhere Python 3.10+
and a truecolor terminal exist. 12 themes, including Catppuccin, Tokyo Night,
Nord, Gruvbox and Dracula, with a live preview menu.

Repo + GIF: https://github.com/trimming-sudo/mycelium
```

**Details comment**

```
Details:
- terminal: <kitty / alacritty / wezterm / foot>
- font: <JetBrains Mono Nerd Font>
- theme: aurora (built in)
- OS: <your distro>
- WM: <your WM or "fullscreen terminal">

This is my own project. It is a single Python file, no dependencies, MIT.
Press `t` for the theme picker and click to drop food.
```

### r/commandline

**Title**

```
mycelium – a fungal network screensaver for the terminal (single Python file, stdlib only)
```

**Body**

```
Colonies grow toward food, fuse, decay and re-seed empty space. The mouse drops
food and rallies the whole network; `t` opens a theme picker with 12 palettes.
Runs in tmux, respects terminal transparency, and `--seed` makes runs
reproducible.

No dependencies, one file, Python 3.10+.

https://github.com/trimming-sudo/mycelium

Feedback welcome, especially on CPU use in large terminals and on the growth
parameters.
```

### r/Python

Use a technical angle, not a pure link drop.

**Title**

```
I wrote a bioluminescent fungal network for the terminal in one stdlib-only Python file
```

**Body**

```
Over the last few versions I kept adding to a small terminal toy: colonies grow
toward food, branch, fuse and decay, mushrooms sprout and release spores, and
new colonies germinate in empty regions.

Some implementation bits that were fun:

- The world is a grid of brightness values, two samples per character cell.
  Rendering uses half blocks (▀/▄) with 24-bit color; only changed cells are
  redrawn.
- Decay is applied to the whole field every frame, so the web fades without any
  explicit "erase" pass.
- Colony placement uses farthest-point sampling; the simulation also
  re-colonises the emptiest region when a colony dies.
- Food sets a global lure: every tip turns toward it and runs at 2.3× speed
  until the meal is gone.
- No dependencies, no build step, no graphics library.

Source and demo: https://github.com/trimming-sudo/mycelium

I would be glad to hear feedback on the simulation model, code structure, or
performance on very large terminals.
```

---

## X / Twitter

### Single post

```
Your terminal deserves to be alive. 🍄

mycelium grows a glowing fungal network in pure Python: colonies spread, food
triggers a feeding frenzy, mushrooms puff spores, 12 themes preview live.

One file. No deps. MIT.
github.com/trimming-sudo/mycelium
```

### Thread

**1/4**

```
Your terminal deserves to be alive. 🍄

mycelium grows a glowing fungal network in pure Python: colonies spread, food
triggers a feeding frenzy, mushrooms puff spores, 12 themes preview live.

One file. No deps. MIT.
github.com/trimming-sudo/mycelium
```

**2/4**

```
It is one Python file, standard library only. The screen is a grid of
brightness values drawn with ▀ and ▄ in 24-bit color. Only changed cells are
redrawn, and dark cells keep the terminal background, so your wallpaper and
blur show through.
```

**3/4**

```
Colonies are seeded far apart. Food dropped with the mouse rallies every tip at
2.3× speed. Mushrooms sprout where strands fuse, then puff spores. 12 palettes,
including Catppuccin, Tokyo Night, Nord and Gruvbox, preview live with `t`.
```

**4/4**

```
Install:

pipx install git+https://github.com/trimming-sudo/mycelium.git
mycelium

Try `mycelium --menu` or `mycelium -t random`.
Source: github.com/trimming-sudo/mycelium
```

Hashtags for a reply or the last post: `#terminal #python #opensource
#generativeart #unixporn`.

---

## Mastodon

```
Your terminal can grow a forest. 🍄

mycelium is a bioluminescent fungal network that lives in your terminal:
colonies spread, food triggers a feeding frenzy, mushrooms puff spores, old
strands decay and new ones germinate. 12 themes with live preview, mouse
support, one Python file, zero dependencies, MIT.

https://github.com/trimming-sudo/mycelium

#unixporn #terminal #generativeart #python #opensource
```

---

## Telegram (RU)

Attach `docs/demo-social.gif` or `docs/promo-square.png`.

```
🍄 mycelium — живая грибница в терминале

Спора падает, нити растут, ветвятся, срастаются и вспыхивают, когда находят
еду. Грибы пускают споры, старые нити затухают, а пустые места заселяют новые
колонии — картинка никогда не повторяется.

Что внутри:
— 12 тем, включая Catppuccin, Tokyo Night, Nord, Gruvbox и Dracula
— живое меню выбора темы: стрелки примеряют палитру прямо на сети
— еда с мыши или клавиши сзывает все кончики гифов
— прозрачный фон: видно обои и blur терминала
— один файл на Python, без зависимостей

Установка:
pipx install git+https://github.com/trimming-sudo/mycelium.git
mycelium

Демо и исходники: https://github.com/trimming-sudo/mycelium
Релиз 2.6.0: https://github.com/trimming-sudo/mycelium/releases/tag/v2.6.0
```

**Короткая версия для чатов**

```
🍄 mycelium — живая светящаяся грибница в терминале. Колонии растут, еда
сзывает все гифы, грибы пускают споры, 12 тем с живым превью. Один файл на
Python, без зависимостей: https://github.com/trimming-sudo/mycelium
```

---

## Product Hunt

**Name:** mycelium

**Tagline (60 chars):**

```
A living, glowing fungal network for your terminal
```

**Description (260 chars):**

```
mycelium grows a bioluminescent fungal network in your terminal. Colonies
spread, food triggers a feeding frenzy, mushrooms puff spores, and 12 themes
preview live. One Python file, zero dependencies, MIT.
```

**Topics:** Developer Tools, Open Source, Terminal, Generative Art, Design
Tools.

**Gallery:** `docs/promo-square.png`, `docs/demo-social.gif`, a screenshot of
the theme picker, and `docs/social-preview.png`.

**First comment:**

```
Hi Product Hunt! I make small terminal toys, and mycelium started with a
question: what if a screensaver actually grew instead of just moving?

A spore lands, threads creep out, and the network starts looking for food.
When you drop food, every tip abandons what it was doing and sprints toward it.
Mushrooms sprout, puff spores, and die; old strands fade and new colonies
germinate in the empty space. The theme picker previews palettes live on the
network behind the menu.

The whole thing is one Python file, standard library only. No build step, no
dependencies, MIT.

I would love feedback on the growth model and on which themes feel best. If you
run it, show me a screenshot — especially on unusual terminals.
```

---

## LinkedIn

```
Side project: mycelium, a bioluminescent fungal network that grows in a
terminal.

It started as a rendering experiment — can a terminal feel alive using only
half-block characters and 24-bit color? — and turned into a small simulation:
colonies spread toward food, branch, fuse, decay, and re-seed empty space.
Mushrooms sprout and release spores. A live picker previews 12 themes on the
network behind the menu.

It is one Python file, standard library only, MIT.
Demo and source: https://github.com/trimming-sudo/mycelium

#opensource #python #generativeart #terminal
```

---

## Publishing plan

| When | Where | Asset |
|---|---|---|
| Day 0 | GitHub: upload social preview | `social-preview.png` |
| Day 1 | X thread + Mastodon + Telegram | `demo-social.gif` |
| Day 2, morning UTC | Show HN | repo link, GIF in README |
| Day 2, evening | r/unixporn | `demo-social.gif` |
| Day 3 | r/commandline | `demo-social.gif` |
| Day 4 | r/Python | `demo.gif` or `demo-social.gif` |
| Next Tuesday | Product Hunt (optional) | square + GIF + picker shot |

**GitHub social preview:** repository → **Settings** → **Social preview** →
**Edit** → upload `docs/social-preview.png` → **Save**. There is no API for this
step, so it has to be done in the web UI.

**Show HN:** submit the repository URL, not a blog post. Stay in the thread for
the first two hours; answer technical questions with specifics, not marketing.

**Reddit:** post the GIF natively, then add the details comment immediately.
Do not put the link in the title. Read each subreddit's self-promotion rules
before posting.

**X:** attach the GIF natively, put the link in the last post of the thread
(links in the first post reduce reach). Quote-post your own thread the next day
with a theme-picker screenshot.

**Telegram:** attach the GIF, keep the install block in one message so people
can copy it.

---

## Etiquette

- Disclose that you are the author in every post.
- Do not ask for upvotes, stars or reposts. Ask for feedback instead.
- Do not post the same link to five subreddits in one hour. Stagger by a day.
- Do not use alt accounts or vote rings; it gets accounts and domains banned.
- Reply to criticism with details: performance numbers, design trade-offs,
  what you would change.
- If a post takes off, pin a comment with install instructions and a direct
  link to the release.
- After the launch, collect the most common request and ship it as 2.4.1 or
  2.6.0. That is the second wave of attention.

## What to measure

- GitHub **Insights → Traffic**: views, clones, referrers.
- Stars and release asset downloads (`mycelium_term-2.6.0*`).
- Which platform sent the most referrers in the first 48 hours.
- Comments asking for the same feature twice — that is your next release.

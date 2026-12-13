# Keyboard analysis: editor stack × OS × keyboard

December 2026. **Every frequency here is an estimate.** No usage had been
logged when this was written. Loggers are now running (see TODO.md), and the
verdicts below get re-checked against measured counts around 2027-01-02.

## Questions

1. Which keys and chords carry the load in the two stacks?
    - **nvim stack:** Ghostty + tmux + Neovim + zsh, with Claude Code in a tmux
      pane.
    - **Emacs stack:** GUI Emacs with vterm and claude-code-ide.
2. What are the best settings for a MacBook keyboard (on macOS), a PC laptop
   keyboard (on Linux, which is the daily Linux machine) and the ZSA Voyager?
3. Is one combination of tool, OS and keyboard _clearly_ best?
4. Would a new keyboard, in particular a split with more thumb keys, be
   clearly better?

## Short answers

- **The keyboard is the biggest lever, and it is the only clear result.**
    - The best split layout has 19–26% less load than the best laptop
      layout, and a laptop never came first in any sensitivity sample.
    - Even the weakest split layout (Voyager A) is 12–16% below the best
      laptop at the point estimates.
    - The gap is mostly Esc, Backspace, Enter, Ctrl and the symbols moving
      under the thumbs or onto a layer.
- **The editor matters less than its reputation suggests, and the result is
  not clear-cut.**
    - At the point estimates the nvim stack has 4–15% less load than the Emacs
      stack.
    - It is lower in only 62–85% of samples, short of the 95% bar.
    - The Emacs penalty is really a _Ctrl-placement_ penalty. On a keyboard
      with a thumb Ctrl it shrinks to 4–6%.
- **The OS barely matters for load, but it matters for consistency.**
    - On the same split keyboard, macOS and Linux score within 1–3%.
    - What changes is _where_ keys are. Emacs Meta moves for 12 common
      commands (Cmd on macOS, Alt on Linux), and terminal paste differs
      (Cmd-V vs Ctrl-Shift-V).
    - Both can be fixed in config (see Recommendations).
- **A new keyboard is not clearly better for the main (nvim) stack.**
    - A Lily58/Glove80-class board (plain thumb Ctrl, Esc and Meta) ties a
      Voyager with home-row mods for nvim: 2334 vs 2341.
    - For Emacs it wins in 99–100% of rate samples, but the margin disappears
      if home-row mods are nearly free. By this doc's own bar, that is not
      clear either.
    - That last part is a personal, testable question: try home-row mods on
      the Voyager for two weeks before buying anything.
- **The cheapest worthwhile change:** Caps Lock = tap Esc / hold Ctrl on both
  laptops, with right Alt = Ctrl on the PC laptop. That cuts load by 9% (nvim)
  and 15% (Emacs) on the PC laptop, and by 2–4% on the MacBook, which already
  has right Option = Ctrl. Use Karabiner-Elements on macOS and keyd on Linux
  for now; see Recommendations for why not kanata yet.

## Method

`keyboard-analysis/score.py` (`uv run docs/keyboard-analysis/score.py`) reads
`keyboard-analysis/estimates.toml`. The TOML has two parts:

- **Events:** about 50 per stack plus 15 common editing keys. Each has a rate
  per active hour and the chord sequence actually typed, using this repo's
  bindings.
- **Keyboards:** 7 definitions. Each places Ctrl, Shift, Alt, Gui, Esc, Tab,
  Enter, Backspace, Space and the symbol layer on a physical position with a
  cost.

Letters, digits and punctuation use a QWERTY finger/row table. It has
row-stagger costs for laptops and column-stagger costs for splits.

How a chord is scored:

- Each chord is realised in the cheapest way the keyboard allows. With a left
  and a right Ctrl, the model uses whichever suits the other key. This is
  optimistic: it assumes you actually use the opposite-hand modifier.
- Penalties:
    - same-hand finger modifier: +0.6
    - same finger for modifier and key: +2.0
    - each extra held key: +0.4
    - tap-hold key: +0.15
    - home-row-mod hold: +0.3
- Home-row mods use chordal hold, so they only work with the other hand.
- A modifier held across a sequence (`C-x C-s`) is paid once.
- The unit is one index-finger home-row tap.

Check against published data: the Emacs rates match the few real key logs
that exist, all of them single-user and from 2008–2013.

- Chris Done logged 22 hours of keys. Chords were 44.6% of all key presses,
  and the top five were C-n, C-p, C-f, C-/ and C-b
  ([post](https://chrisdone.com/posts/emacs-key-analysis)).
- Capello's keyfreq table has next-line and previous-line at 13% and 12% of
  commands ([gist](https://gist.github.com/dacap/2778489)).
- The absolute rates here run about 2× Done's. That raises both stacks
  roughly equally.
- Done concluded that a modal scheme would save little, which agrees with the
  editor verdict below.
- No comparable vim study was found.

Sensitivity tests:

- **Rates:** 1000 samples, with each event's rate independently ×⅓, ×1 or ×3
  (about one tier either way).
- **Cost constants:** the tap-hold/home-row penalty was varied from 0.1/0.05
  to 0.6/0.3, and the same-hand penalty from 0.6 to 1.2.

A result is called **clear** only if it holds in ≥95% of rate samples _and_
under every constant variant.

What the model leaves out:

- Prose and code letters, which cost the same in every cell.
- Mouse and trackpad trips.
- Tenting and wrist posture.
- Switch force.
- Learning cost.
- Home-row-mod misfires while typing letters (only the hold side is
  charged).

All of these favour the splits except learning cost.

## 1. Where the load is (estimated)

Rates are per active hour, from `estimates.toml`.

**nvim stack.** Most load is unmodified keys:

- `j/k` (150), `<Esc>` (95, including cancels), `i/a/o` (70), `w/b/e` (50),
  `h/l` (50).
- The most frequent chords are the scroll and blink.cmp keys `C-d`, `C-n` and
  `C-y` (25/15), and the smart-splits pane moves `C-h/j/k/l` (20).
- Leader sequences (`<Space> s f`, `<Space> w`) add up to about 35/h, all on
  the thumb.
- Ctrl is about 140 presses/h, Alt about 5/h.
- `<Esc>` is the single most expensive key on a laptop: 95/h, at a top-left
  pinky reach.

**Emacs stack.**

- Most frequent commands are chords: `C-n/C-p` (150 plus 25 for corfu),
  `C-f/C-b` and `M-f/M-b` (50 each), `C-s` (32), `C-a/C-e`, `C-k`, `C-y`,
  `C-g`, `C-SPC`.
- Ctrl is about 400 presses/h, roughly 3× the nvim stack.
- Meta is about 120/h.

There is no Esc load, which is why Emacs is competitive once Ctrl is cheap.

**Common to both.**

- Backspace (150), Enter (60), Tab (25), capitals (60) and brackets/parens
  (76) dominate the keyboard comparison.
- On a laptop, Backspace is a far right-pinky reach, and brackets are pinky
  reaches or Shift+number.

**Conflicts** (keys typed as a workaround):

- The nvim stack has 3. In a zsh pane, `C-a` needs `C-a C-a` (tmux prefix),
  `C-k` and `C-l` belong to smart-splits, and `C-j` is lost to Claude Code
  (Shift-Enter instead).
- The Emacs stack has 0. vterm passes them all through.

## 2. Scores

Per active hour. "Command load" excludes the common editing keys. "Pinky-mod"
counts Ctrl/Alt/Gui held by a pinky (Shift excluded), with the cheapest
choice taken.

| Stack | OS    | Keyboard                                           | Command load | + common keys | Pinky-mod/h |
| ----- | ----- | -------------------------------------------------- | -----------: | ------------: | ----------: |
| nvim  | mac   | Lily58/Glove80 class: plain thumb Ctrl, Esc, Gui   |         1526 |          2334 |           0 |
| nvim  | mac   | Voyager B: home-row mods, Esc outer column         |         1598 |          2341 |           8 |
| nvim  | mac   | Voyager A: Esc/Ctrl outer column, dual-role thumbs |         1668 |          2491 |         154 |
| nvim  | mac   | MacBook + Caps tap Esc / hold Ctrl                 |         1758 |          2952 |          70 |
| nvim  | mac   | MacBook, current repo (right Option = Ctrl)        |         1874 |          3068 |           0 |
| nvim  | linux | Lily58/Glove80 class                               |         1542 |          2350 |           0 |
| nvim  | linux | Voyager B: home-row mods                           |         1609 |          2352 |           0 |
| nvim  | linux | Voyager A: dual-role thumbs                        |         1691 |          2514 |         162 |
| nvim  | linux | PC laptop + Caps Esc/Ctrl, right Alt = Ctrl        |         1719 |          2914 |           0 |
| nvim  | linux | PC laptop, current repo (no remap)                 |         2003 |          3197 |         162 |
| emacs | mac   | Lily58/Glove80 class                               |         1636 |          2443 |           0 |
| emacs | mac   | Voyager B: home-row mods                           |         1875 |          2619 |         130 |
| emacs | mac   | Voyager A: dual-role thumbs                        |         1951 |          2774 |         514 |
| emacs | mac   | MacBook + Caps tap Esc / hold Ctrl                 |         2104 |          3298 |         241 |
| emacs | mac   | MacBook, current repo (right Option = Ctrl)        |         2186 |          3380 |           0 |
| emacs | linux | Lily58/Glove80 class                               |         1692 |          2500 |           0 |
| emacs | linux | Voyager B: home-row mods                           |         1849 |          2593 |           0 |
| emacs | linux | Voyager A: dual-role thumbs                        |         1952 |          2775 |         524 |
| emacs | linux | PC laptop + Caps Esc/Ctrl, right Alt = Ctrl        |         1960 |          3154 |           0 |
| emacs | linux | PC laptop, current repo (no remap)                 |         2535 |          3729 |         514 |

**Robustness.**

- **Which split wins:**

    | Comparison                      | Share of rate samples won |
    | ------------------------------- | ------------------------- |
    | Emacs: Lily58-class lowest      | 99–100%                   |
    | nvim: Lily58-class vs Voyager B | 47–53% each (a coin flip) |

- **Cost constants.** If a home-row-mod hold costs only 0.1, Voyager B beats
  Lily58-class for nvim and nearly ties it for Emacs. At 0.6 (sloppy timing),
  Lily58-class wins both.
- **nvim stack below Emacs stack:**

    | Keyboard     | Share of rate samples |
    | ------------ | --------------------- |
    | Lily58-class | 62–67%                |
    | Voyager      | 74–77%                |
    | Laptops      | 73–85%                |

**Notes on the numbers.**

- The MacBook's "current repo" row shows zero pinky-mod presses only because
  the model always picks the right-Option Ctrl. If you actually use the
  corner Ctrl, Emacs on the MacBook is about as bad as the stock PC laptop.
- The PC laptop with no remap (`emacs | linux`, 3729) is the worst cell. That
  supports the hypothesis that Emacs on a laptop is worst. On the MacBook the
  existing right-Option remap already absorbs most of it.
- Voyager A first came out untypable: Emacs `M-<BS>` on Linux had Alt as the
  hold on the Backspace thumb. The fix (a second Alt on the outer column) is
  in the TOML. It shows the real limit of two thumb keys per hand: Space,
  Enter, Backspace, Esc, Ctrl, Meta and a layer key don't fit, so something
  must be tap-hold or go on a finger.

## 3. Cross-OS consistency

Same keyboard, macOS vs Linux, counting events whose physical keys differ:

- **nvim stack: 1.** Terminal paste is Cmd-V on macOS and Ctrl-Shift-V in
  Ghostty on Linux.
- **Emacs stack: 12.** Every Meta command moves, because
  `ns-command-modifier 'meta` makes Meta the Gui key on macOS, while on Linux
  Meta is Alt.

    - On a laptop this is harmless. Cmd on a MacBook and Alt on a PC laptop are
      both the key beside Space.
    - On the Voyager, which sends the same keycodes on both OSes, it is a
      genuine split.

- **Laptop vs laptop:** right Option = Ctrl exists only on macOS
  (`keyboard/Library/LaunchAgents/com.local.KeyRemapping.plist`). Linux has
  no remap at all (TODO.md, Linux parity → Keyboard).

## 4. Verdict: is one combination clearly more optimal?

**Keyboard: yes.** Use a split (the Voyager you already own) wherever
possible. The best split beat the best laptop layout in every rate sample and
under every constant variant, by 19–26% at the point estimates.

**Editor: no clear winner.**

- The nvim stack is lower at the point estimate, but not robustly.
- With a thumb Ctrl the gap is about 5%, within the error of the guessed
  rates.
- Ten years of Emacs muscle memory and six of vim is a bigger factor than
  anything this model measures.
- The deciding numbers, Ctrl presses/h and Esc presses/h, are exactly what the
  loggers will measure.

**OS: no meaningful difference in load.**

- The only costs are the Meta-location split and the paste chord. Both are
  config fixes.
- On laptops the Linux PC is worse, but only because it has no remap yet.

**Best cell today: nvim stack on the Voyager with home-row mods, either OS.**
It ties the hypothetical Lily58-class board and needs no purchase.

## 5. Recommendations

### Laptop keyboards (both OSes)

1. **Caps Lock = tap Esc / hold Ctrl.**
    - **Tools, for now:** Karabiner-Elements on macOS, keyd on Linux
      (`capslock = overload(control, esc)`). The MacBook's existing
      right-Option remap moves into Karabiner, replacing the hidutil launch
      agent.
    - **Why not kanata yet:** kanata could do both OSes from one config
      (`(tap-hold 200 200 esc lctl)` plus `platform` blocks). But stable 1.12.0
      breaks with the VirtualHIDDevice v8 driver that current
      Karabiner-Elements ships
      ([#2105](https://github.com/jtroo/kanata/issues/2105)). The fix is only
      in the 1.13 prerelease, and driver v9 (2026-12-11) changed the API again.
      Revisit once kanata 1.13 is stable.
    - Caps Lock: tap = Esc, hold = Ctrl (about 200 ms tap-hold).
    - MacBook: keep right Option = Ctrl.
    - PC laptop: right Alt = Ctrl, so both machines have a thumb Ctrl on the
      right.
    - Left Alt/Option stays Alt for Emacs Meta (Linux) and tmux `M-h/l`.
2. **Use the opposite-hand Ctrl:** right-thumb Ctrl for left-hand keys
   (`C-a`, `C-s`, `C-d`, `C-f`) and Caps-Ctrl for right-hand keys. Caps-Ctrl +
   `a` (tmux prefix) is a same-finger pinky chord. The model assumes you
   avoid it, and you should.

### Voyager

**Layout B (home-row mods) is the recommendation.**

- Home row: GACS (a/; Gui, s/l Alt, d/k Ctrl, f/j Shift).
- Hold settings, all in Oryx:
    - Chordal Hold: opposite-hand rule, thumbs excluded
      ([ZSA](https://blog.zsa.io/chordal-hold/))
    - Tap Flow: about 150 ms ([ZSA](https://blog.zsa.io/tap-flow/))
    - tapping term: about 200–220 ms
- Esc: plain key on the left outer home column (Caps position).
- Thumbs:

    | Thumb key | Function                 |
    | --------- | ------------------------ |
    | L1        | Space                    |
    | L2        | tap Tab / hold Sym layer |
    | R1        | Enter                    |
    | R2        | Backspace                |

- Sym layer, opposite the layer thumb: `( ) { } [ ] - _ =` on the home and
  top rows, arrows on `hjkl`.
- **OS layer:** Oryx has no OS detection, so use a toggle layer (ZSA's own
  [suggestion](https://blog.zsa.io/match-win-macos-shortcuts/)) that swaps
  Gui and Alt on the home row, so Emacs Meta
  is the same physical key on both OSes. This removes the 12 Emacs cross-OS
  differences.
    - Alternative without the layer: on Linux, set Emacs `x-super-keysym` to
      `'meta`. This is the wrong choice on the PC laptop, where Super is far
      away.
- Layout A (Esc/Ctrl on the outer column, dual-role thumbs) is worse on every
  metric and puts about 500 Ctrl presses/h on the pinky for Emacs. Avoid it.
- **Your current Oryx layout isn't in this repo, so it wasn't scored.** Add a
  `keyboards.voyager_mine` entry to the TOML (or link the layout) to compare
  it.

### Config follow-ups these imply (not made here)

- **Ghostty on Linux:** `keybind = super+v=paste_from_clipboard` (and
  `super+c`), so paste is Gui-V on both OSes.
- **tmux prefix:** `C-a` takes shell line-start. `C-Space` or `C-s` frees it.
  With home-row mods, `C-a` is cheap anyway, so the issue is the conflict, not
  the effort.
- **Shell `C-k`/`C-l` lost to smart-splits outside nvim:** accept it, or move
  pane navigation to `M-h/j/k/l` and resize to the prefix.
- **Claude Code newline:** use Shift-Enter. `C-j` is taken in tmux.

## 6. Would a new keyboard be clearly better?

The candidates are boards with more thumb keys than the Voyager's 2 per hand.
The model's "Lily58/Glove80 class" means **3 comfortable thumb keys per hand
plus one outer key**, which is enough for plain (not tap-hold) Ctrl, Esc and
Meta beside Space, Enter and Backspace. Facts below are as of 2026-12-12, from
vendor pages and reviews. Shop prices marked ≈ come from search snippets
because the shops blocked automated reads.

| Board                           | Thumb keys/hand (comfortable)      | Keywell / tenting                  | Firmware, wireless                                    | Switches             | Price              |
| ------------------------------- | ---------------------------------- | ---------------------------------- | ----------------------------------------------------- | -------------------- | ------------------ |
| ZSA Voyager (owned)             | 2 (2)                              | flat / magnetic legs               | QMK + Oryx; Wireless Voyager $429 launched 2026-11-24 | Choc                 | $365               |
| Lily58 / Lily58 Pro             | 4 + 1 inner (≈3)                   | flat / none                        | QMK; ZMK on nice!nano                                 | MX or Choc           | ≈$140–175 prebuilt |
| Iris CE (Keebio)                | 4 (≈3)                             | flat / unverified                  | QMK + VIA, wired                                      | Choc                 | ≈$200–240 built    |
| Sofle v2 / Choc                 | 5 on the bottom row, ≈3 true thumb | flat / none                        | QMK; wireless prebuilds                               | MX or Choc           | ≈$170–300          |
| Corne                           | 3 (3), no number row               | flat / none                        | QMK/Vial or ZMK                                       | MX or Choc           | ≈$110–270          |
| splitkb Kyria / Elora (Halcyon) | 7 in an arc (≈4)                   | flat / puck                        | QMK/Vial or ZMK wireless                              | MX (Elora also Choc) | ≈$90–140 kit       |
| ZSA Moonlander                  | 4 (2, by one reviewer)             | flat / built-in leg                | QMK + Oryx, wired                                     | MX                   | $365               |
| MoErgo Glove80                  | 6 in 2 rows (≈3)                   | **keywell** / built-in, adjustable | ZMK, BLE                                              | Choc                 | ≈$399              |
| MoErgo Go60                     | 3 (3)                              | unverified / built-in              | ZMK, BLE                                              | low-profile          | ≈$300–315          |
| Kinesis Advantage360            | 6? (unverified)                    | **keywell** / built-in             | SmartSet or ZMK (Pro, BT)                             | MX-style             | $499–599           |
| Dactyl / Charybdis / Skeletyl   | 3–6                                | **keywell** / tripods or included  | QMK                                                   | MX                   | ≈$390–500 prebuilt |
| Svalboard Lightly               | 5 per thumb cluster                | per-finger clusters                | QMK/Vial                                              | magnetic             | $800–1050          |

Sources:

- [ZSA Voyager](https://www.zsa.io/voyager)
- [Wireless Voyager](https://keebpedia.com/news/zsa-wireless-voyager-launch)
- [Lily58](https://deskthority.net/wiki/Lily58)
- [Iris CE](https://keeb.io/products/iris-ce-keyboard)
- [Sofle thumbs](https://yal.cc/sofle-keymap/)
- [Elora](https://splitkb.com/products/halcyon-elora)
- [Moonlander thumbs](https://koaning.io/posts/moonlander)
- [Glove80 spec](https://moergo.com/pages/glove80-technical-specification)
- [Go60](https://benfrain.com/review-moergo-go60-a-split-ergonomic-and-fully-programmable-keyboard/)
- [Advantage360](https://kinesis-ergo.com/keyboards/advantage360/)
- [Bastard KB](https://bastardkb.com/dactyl/)
- [Svalboard](https://svalboard.com/)

The Kinesis Advantage2 is being wound down, and there is no Advantage3.

**The thumb-key test.**

- Which high-rate keys want a thumb:

    | Stack | Keys                                           | Presses/h            |
    | ----- | ---------------------------------------------- | -------------------- |
    | nvim  | `<Esc>`, plus Ctrl for scroll/completion/panes | 95, about 140        |
    | Emacs | Ctrl, Meta                                     | about 400, about 120 |
    | Both  | Backspace, Enter                               | 210                  |

- **Voyager B covers the nvim needs** with home-row Ctrl and an outer-column
  Esc. A 3rd thumb key per hand saves only the home-row-mod timing tax, which
  is why the two tie for nvim (2334 vs 2341).
- **For Emacs, a 3rd thumb key matters more.** About 400 Ctrl holds/h each pay
  the home-row-mod tax, so Lily58-class leads by 7% overall (13% on command
  load) at the default constants.

**Verdict: no new keyboard is clearly better** for the main nvim stack.
What would change that:

- **Home-row mods don't work for you.** You get misfires, or rolls slow down.
  Then a board with a plain thumb Ctrl is clearly better. This is a cheap
  test: run Voyager layout B for 2–3 weeks.
- **You go back to Emacs as your main editor.** The Ctrl load roughly triples,
  and Lily58-class leads in every rate sample.
- **Wrist posture or reach is the problem, not the key count.** The model
  doesn't measure this. Only keywell boards (Glove80, Advantage360,
  Dactyl-family) change it; another flat split with more thumb keys doesn't.

If one of those holds:

- **Glove80** is the most distinct upgrade: Choc switches like the Voyager,
  keywell, built-in tenting, 3 comfortable thumb keys and wireless. Its
  outer thumb row is reportedly a reach.
- **A Lily58 or Iris CE (≈$150–240)** is a cheap way to test whether thumb
  Ctrl/Esc actually beats home-row mods for you.
- **Moonlander doesn't solve this.** By one review only 2 of its 4 thumb keys
  are comfortable, the same as the Voyager.

## 7. Problems found in passing

- `reference-cards/reference-cards.tex:30`: `C-a L` is listed as "Last
  session", but tmux-pain-control binds `L` to resize-right.
- `reference-cards/reference-cards.tex:50`: `v` is listed as "Begin
  selection", but live `copy-mode-vi v` is `rectangle-toggle`. `Space` begins
  a selection.
- `tmux/dot-tmux.conf` plugins: tmux-resurrect and tmux-continuum are listed
  but not installed under `~/.tmux/plugins`, so `prefix C-s/C-r` from the
  card do nothing. Old `vim-tmux-navigator`, `nord-tmux` and `tmux-copycat`
  checkouts are still on disk.
- `emacs/dot-emacs.d/lisp/org-config.el:38` binds `C-c l` to org-store-link
  globally, and `lisp/dev.el:38-42` makes `C-c l` the eglot prefix in eglot
  buffers. Storing an org link from a code buffer doesn't work there.
- `nvim/.config/nvim/lua/kwb/basics.lua:164`: `<Esc><Esc>` leaves terminal
  mode, so Claude Code's own `Esc Esc` (rewind) can't be used in the
  claudecode.nvim split. It works in a tmux pane.

## Re-running with measured data

1. Emacs: `M-x keyfreq-show`, or read `~/.emacs.d/var/keyfreq.el`.
2. nvim: read `~/.local/state/nvim/keylog.json`. It holds counts per mode,
   plus `minutes` of activity to turn counts into rates.
3. Copy `estimates.toml` to `measured.toml` and replace the `rate` of each
   event the logs cover. tmux, zsh and Claude Code stay estimates.
4. Run `uv run docs/keyboard-analysis/score.py docs/keyboard-analysis/measured.toml`
   and update sections 2 and 4.

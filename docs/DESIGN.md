# MedTier design

Picked in December 2026 after comparing four mockups. Phone only, roughly 360 to 430 px wide. It starts with a light theme; a dark theme that follows the phone's setting comes later.

## Principles

The most important thing on each screen should be visible without scrolling. Someone who feels awful at night shouldn't have to hunt for the answer.

Emergency help is always one tap away. "911 Emergency" and "988 Crisis" sit in the top-right corner of every screen.

It should feel calm and warm rather than cold and clinical: soft white, a deep teal, and red kept for emergencies only.

Colour is never the only signal. A status always comes with an icon and a word, like "Open now" or "Closed".

And it should look made by a person, with real prices, real "checked on" dates and plain words. No gradient backgrounds, glassy cards, emoji icons or typing dots.

## Tokens

These live in one place as CSS variables, and the Tailwind theme reads from them. Colours are in OKLCH.

| Token | Value | Use |
|---|---|---|
| `--color-paper` | `oklch(98% 0.006 150)` | Screen background |
| `--color-paper-2` | `oklch(95% 0.02 160)` | Assistant bubbles, plan row |
| `--color-paper-3` | `oklch(91% 0.03 165)` | Pressed states |
| `--color-field` | `oklch(99.5% 0.004 150)` | Inputs and cards |
| `--color-ink` | `oklch(24% 0.03 200)` | Main text |
| `--color-ink-2` | `oklch(35% 0.03 200)` | Secondary text |
| `--color-muted` | `oklch(45% 0.025 200)` | Notes and dates (passes 4.5:1) |
| `--color-rule` | `oklch(88% 0.015 180)` | Dividers |
| `--color-rule-strong` | `oklch(60% 0.03 185)` | Input borders, ladder line |
| `--color-accent` | `oklch(40% 0.07 180)` | Deep teal: primary buttons, logo |
| `--color-accent-ink` | `oklch(98% 0.005 180)` | Text on teal |
| `--color-tint` | `oklch(94% 0.045 150)` | Recommended step, chips, "Why" box |
| `--color-tint-ink` | `oklch(32% 0.07 160)` | Text on tint |
| `--color-caution-bg` | `oklch(95% 0.05 85)` | Notes, "Closed" badge |
| `--color-alert` | `oklch(46% 0.18 27)` | 911 button only |
| `--color-focus` | `oklch(46% 0.17 265)` | Focus ring |

Type: Public Sans 400 / 600 / 700. Body 16 px minimum. Sizes: 14, 16, 19, 23, 28 px.
Spacing: 4, 8, 12, 16, 24, 40 px. Radius: 14 px controls, 24 px screen corners, full pills for chips.
Touch targets: 44 x 44 px minimum. Primary buttons 52 px tall.

## Logo

The logo is a teal rounded square with a white three-step staircase inside, next to the word MedTier in Public Sans Bold. The steps stand for the care ladder, where you only climb as high as you need to. On very narrow screens that also have a back arrow, just the square is shown. There are no ASU logos and no maroon or gold, since those need ASU's permission.

## Layout

```
+----------------------------------+
| [logo] MedTier   [911] [988]     |  header, scrolls away
|                                  |
|  Screen content                  |
|                                  |
+----------------------------------+
| Care  Places  Medicines  Learn   |  tab bar, always visible
+----------------------------------+
```

The tab bar belongs to the app layout rather than to each page, so it stays put and never reloads when you move between pages. The emergency buttons sit in the header of every page, Result and Emergency included.

## Screens

The mockups themselves aren't in the repo. Here's what each screen shows:

| Screen | First screen shows | Below the fold |
|---|---|---|
| Care | Title, large text box, "Or tap to start" chips, plan row, Find my care level, AI note | Nothing (fits 390 x 800) |
| Assistant | What the AI understood, Yes / Change, up to two tap questions | "The assistant only asks and reads" note, See my next step |
| Result | Headline answer, why in two lines, Call button, Urgent care nearby | Ladder, Why this recommendation, Go higher if, sources |
| Emergency | One big action (Call 911 / 988), no animation | Other numbers |
| Places | Filters, List or Map, first cards | More cards |
| Medicines | Country, search, result card | Note, Copy for pharmacist, source |

## Page transitions and motion

Movement in the app should feel smooth and calm and help you understand where you're going. It must never slow down an emergency.

| Moment | Motion | Duration and easing |
|---|---|---|
| **Switching tabs** (Care, Places, Medicines, Learn) | Quick cross-fade of the content area. No sliding, because tabs are side by side, not forward or back | 150 ms, ease-out |
| **Going forward** (Care to Assistant to Result) | New page slides in 24 px from the right while fading in | 220 ms in, ease-out `cubic-bezier(0.16, 1, 0.3, 1)` |
| **Going back** | Reverse: slides in 24 px from the left. Faster than forward | 160 ms, ease-out |
| **Result appears** | Headline and Call button appear at once. The ladder steps fade up one after another, then the recommended step's tint fades in | 40 ms between steps, 180 ms each. Total under 400 ms |
| **Emergency screen** | **No animation.** It appears instantly | 0 ms |
| **Header and tab bar** | Never move during a page change. They stay put while the content changes | n/a |
| **Bottom sheet** (Change insurance, filters) | Slides up from the bottom, backdrop fades in. Swipe down or tap outside to close | 240 ms up, 180 ms down |
| **Buttons and chips** | Pressed state darkens the background. Selected chips fill with teal | 120 ms |
| **Waiting for the AI** | Status line under the button changes: "Checking for warning signs", then "Reading your words". Button shows a small spinner. No typing dots, no fake chat delay | Starts after 300 ms so fast answers show no spinner |
| **Places list loading** | Grey placeholder cards at the real card size, so nothing jumps | Until data arrives |

Rules:
A few ground rules make this work. Only `transform` and `opacity` get animated, never width, height or position, and never `transition: all`, which keeps things smooth on cheaper phones. Only the content area animates as the new page comes in. The header and tab bar sit outside it, so they never move. I first tried the browser's View Transitions API, but while one runs the browser sends every tap to the page itself, so for about a quarter of a second after each page change a tap on 911 would do nothing. Plain CSS animations never block taps, so that's what the app uses.

If someone has "Reduce motion" turned on, page changes become an instant switch or a short fade, and the ladder shows up all at once. The aim is a steady 60 frames per second on a mid-range Android phone, checked in Chrome's performance panel. And nothing about a page change is allowed to delay the 911 or 988 buttons; they work even in the middle of a transition.

## Accessibility

The target is WCAG 2.2 AA: text contrast of at least 4.5 to 1, a visible focus ring, tap targets of 44 px or more, a label on every input, and real buttons and links rather than clickable boxes. A screen reader reads things in the same order you see them, and the recommended ladder step is marked with `aria-current="step"`. The emergency buttons have full spoken labels ("Call 911, emergency" and "Call or text 988, crisis line"). Text can be enlarged to 200% without the layout breaking. All of this gets checked with axe-core and by hand with VoiceOver and TalkBack.

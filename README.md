# colfit

[![Lianes8 Certified](https://lianes8studio.com/certified/lianes8-certified-badge.svg)](https://lianes8studio.com/certified)

Fit text to terminal columns: measure it, cut it with an ellipsis, pad or centre it, wrap
it, and lay lists out in columns. The fixed terminal-width model counts wide East Asian
characters as two columns, accents none, an emoji sequence or a flag two, and escape
sequences (colours, links) none. Nothing is ever cut through the middle of a character.

## Install

```
pip install colfit
```

Python 3.10 or newer, no dependencies.

## Usage

```python
from colfit import display_width, fit, pad, truncate

print(display_width("日本語"), display_width("👩‍👩‍👧"), display_width("\x1b[31mred\x1b[0m"))
# 6 2 3

print(truncate("The quick brown fox", 12))
print(truncate("The quick brown fox", 12, side="middle"))
print(truncate("The quick brown fox", 12, side="start", ellipsis="..."))
# The quick b…
# The qu…n fox
# ...brown fox

print("[" + pad("ok", 6, align="center") + "]")
print("[" + fit("日本語テキスト", 7) + "]")
# [  ok  ]
# [日本語…]
```

`wrap` breaks at spaces, then between characters for words that are too long:

```python
from colfit import wrap

for line in wrap("The quick brown fox jumps over the lazy dog", 12):
    print(line)
# The quick
# brown fox
# jumps over
# the lazy dog

print(wrap("The quick brown fox jumps over the lazy dog", 12, max_lines=2))
# ['The quick', 'brown fox…']
```

`columnize` lays a list out in the most columns that fit, row by row or down the columns
like `ls`:

```python
from colfit import columnize

fruits = ["apple", "fig", "cherry", "date", "elderberry", "kiwi", "lime"]
print(columnize(fruits, width=30))
# apple       fig   cherry  date
# elderberry  kiwi  lime

print(columnize(fruits, width=30, order="columns"))
# apple   date        lime
# fig     elderberry
# cherry  kiwi
```

`graphemes` splits text into what a reader sees as characters:

```python
from colfit import graphemes

text = "🇪🇸👍🏽👩‍👩‍👧"
print(len(text), len(graphemes(text)))
# 9 3
```

## API

| Function | Result |
| --- | --- |
| `display_width(text)` | columns the text takes |
| `graphemes(text)` | the extended grapheme clusters of the text |
| `truncate(text, width, *, ellipsis="…", side="end")` | at most `width` columns, the cut marked |
| `pad(text, width, *, align="left", fill=" ")` | at least `width` columns |
| `fit(text, width, *, align, ellipsis, side, fill)` | exactly `width` columns |
| `wrap(text, width, *, max_lines=None, ellipsis="…")` | a list of lines of at most `width` columns, except for an indivisible cluster wider than the line |
| `columnize(items, width=80, *, gap=2, order="rows")` | one string, lines joined by `\n` |

`Align` (`"left"`, `"center"`, `"right"`), `Side` (`"end"`, `"start"`, `"middle"`) and
`Order` (`"rows"`, `"columns"`) are the literal types of those arguments.

The rules in short: widths per grapheme cluster on fixed Unicode 18.0.0 tables, escape
sequences take no columns and are never lost, and clusters are never split. The reading
functions accept any string. Layout rejects control characters such as tabs outside
escape sequences; `wrap` accepts line breaks as paragraph boundaries. The
[GUIDE](https://github.com/JaviLianes8/colfit/blob/main/GUIDE.md) has every rule with
examples, and how the results were checked. See the [CHANGELOG](https://github.com/JaviLianes8/colfit/blob/main/CHANGELOG.md)
for changes since the published 0.2.0 version.

## Command line

`colfit` lays items out in columns, from arguments or one per line from standard input
(empty lines are skipped). Input and output are UTF-8. The width defaults to the
terminal's.

```
$ colfit -w 30 apple fig cherry date elderberry kiwi lime
apple       fig   cherry  date
elderberry  kiwi  lime
$ colfit -w 30 --down apple fig cherry date elderberry kiwi lime
apple   date        lime
fig     elderberry
cherry  kiwi
```

`-g N` sets the gap between columns; `python -m colfit` works too. Bad options or input,
and a gap too large for memory, exit with status 2 without repeating the input.
A downstream reader closing stdout normally, as with `| head`, is not an error.

## Why

`len()` is wrong for terminal output as soon as a string holds CJK text, accents, emoji or
colour codes, and `textwrap` counts code points too. Code that cuts by code points also
splits emoji and accented letters in half.

`wcwidth` is the reference for terminal widths. Version 0.9.2 also offers `width`,
`ljust`, `rjust`, `center`, `clip` and `wrap`, with tab stops, cursor movement and a choice
of Unicode versions and terminals. `colfit` is a smaller, layout-first alternative with no
dependency: cells cut to an exact width with an ellipsis at the end, the start or the
middle, written tie rules, escape sequences kept when text is cut, and `ls`-style columns
(the layout of GNU `ls` unless the search stops early, see the GUIDE), all typed, on fixed
Unicode 18.0.0 data.

Its widths agree with `wcwidth` 0.9.2, called with `control_codes="ignore"` (`colfit`
counts control characters as zero), on every single code point, on Devanagari, Bengali,
Gujarati, Oriya, Telugu and Malayalam syllables measured alone, on the spacing marks of
Myanmar, Tai Tham and Ahom that Unicode puts in clusters of their own, and on Hangul and
styled text. For one line of text with at least one word, whose words and indent fit a
line, its `wrap` gives the lines of `wcwidth.wrap(text, width, break_on_hyphens=False)`.

Where they differ, `colfit` counts the clusters Unicode makes. For U+2764 (heart) with a
skin tone, and for two U+2764 hearts joined by a ZWJ, `colfit` counts two columns and
`wcwidth` 0.9.2 counts one. Both count two for a thumbs-up with a skin tone and a family
joined by ZWJs. Consonant, virama, consonant and vowel sign in a script whose virama
Unicode does not treat as a linker (Kannada `ಕ್ಕಾ`, Gurmukhi, Sinhala, Tamil) are two
clusters, three columns, where `wcwidth` counts one conjunct of two. A syllable that ends
in a spacing virama (Balinese `ᬓ᭄`, Grantha) takes two columns where `wcwidth` counts one.
After a syllable that ends in a virama (in any of the six scripts named above), `wcwidth`
gives that syllable and the next character at most two columns together, where `colfit`
measures two clusters: `क्क्` before a comma takes three columns and `जगत्` before an emoji
five, where `wcwidth` counts two and four. With its default `control_codes="parse"`,
`wcwidth` also splits a cluster at an escape sequence inside it, so a colour code between
the two regional indicators of a flag gives four columns there and two in `colfit`.

Not covered: line breaking by UAX #14 (text without spaces breaks between any two
characters), ambiguous characters as two columns, tab stops, and cursor movement
sequences (they count zero like every escape sequence).

## Documentation

- [GUIDE](https://github.com/JaviLianes8/colfit/blob/main/GUIDE.md): every rule, with
  examples that run as tests.
- [CHANGELOG](https://github.com/JaviLianes8/colfit/blob/main/CHANGELOG.md): what changed
  in each release.

## License

MIT. See [LICENSE](https://github.com/JaviLianes8/colfit/blob/main/LICENSE). The width and
grapheme tables are derived from the Unicode Character Database and ship with the
[Unicode License v3](https://github.com/JaviLianes8/colfit/blob/main/LICENSES/Unicode-3.0.txt)
notice.

## Links

- Website: https://lianes8studio.com
- GitHub: https://github.com/JaviLianes8
- LinkedIn: https://www.linkedin.com/in/jlianes/

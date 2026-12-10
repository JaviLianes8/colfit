# colfit 1.0.0 certification report

Reviewed revision: `6fae5bdda6aac2e0aab175dc260ad43ae563db39`. The release archives do not include this report.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | Seven public callable signatures and defaults and three public Literal aliases match the installed 0.2.0 release. Deliberate behavior corrections are in the changelog. |
| 2 | PASS | The ten names in `__all__` resolve from `colfit`. Public examples do not import private modules. |
| 3 | PASS | 26 doctests across eight objects, plus four README and six GUIDE examples, verified against the candidate. |
| 4 | PASS | Strict mypy passed on 13 source files and 46 files with tests. The wheel ships `py.typed`. |
| 5 | PASS | Fixed errors do not echo rejected inputs. Regression tests cover invalid controls, out-of-range values and non-built-in argument types. |
| 6 | PASS | 850 tests cover public width, clipping, fitting, truncation, wrapping, columns, Unicode, ANSI and both installed launchers. |
| 7 | PASS | Twelve pinned Unicode and ECMA references, independent comparisons with wcwidth, textwrap and real GNU coreutils output. |
| 8 | PASS | Three clean installs outside the checkout: the wheel, actual PyPI 0.2.0 followed by the wheel, and an sdist rebuild. Tested both launchers. |
| 9 | PASS | Seeded width and layout properties, ANSI boundaries, fixed diagnostics, closed pipes and scaling checks. |
| 10 | PASS | 850 passed with none skipped on all seven available Windows interpreters and Ubuntu 3.14.4 under WSL. |
| 11 | PASS | Both native release archives passed strict Twine. Examples and the stated comparison domains were verified. |
| 12 | PASS | Dated 1.0.0 changelog records the released API and deliberate changes from 0.2.0. |
| 13 | PASS | Version 1.0.0, Production/Stable, Python 3.10 to 3.14, MIT metadata, project links and no runtime dependencies. |
| 14 | PASS | 20 wheel RECORD entries; 63 regular sdist files, including 62 exact tracked blobs and generated package metadata. Both licenses and typing marker included. |
| 15 | PASS | Ruff format and lint, strict mypy and pytest each passed separately. All source files are at or below 200 lines. |
| 16 | PASS | The independent review checked the exact archives, 12 pinned references, examples and ANSI cases, plus eight installed test logs and all 26 mutation results. No findings remain. |
| 17 | Ready | Release branch `release/1.0.0`; repository checks clean. Merge and distribution are recorded separately. |
| 18 | PASS | 26 deliberate changes each failed a named shipped contract; baseline and restoration passed. |
| 19 | PASS | Five independent lenses checked the same revision; see below. |

## Interpreter results

| Platform and CPython | Passed | Skipped | Time | Clean install, PyPI upgrade and installed CLI |
| --- | ---: | ---: | ---: | --- |
| Windows 3.10.19 | 850 | 0 | 129.92 s | PASS |
| Windows 3.11.9 | 850 | 0 | 123.33 s | PASS |
| Windows 3.12.12 | 850 | 0 | 110.23 s | PASS |
| Windows 3.13.2 | 850 | 0 | 91.08 s | PASS |
| Windows 3.13.17 | 850 | 0 | 106.83 s | PASS |
| Windows 3.14.2 | 850 | 0 | 112.57 s | PASS |
| Windows 3.14.2t (GIL disabled) | 850 | 0 | 140.04 s | PASS |
| Ubuntu WSL 3.14.4 | 850 | 0 | 66.11 s | PASS |

## Independent checks

| Lens | Result | Evidence |
| --- | --- | --- |
| A | PASS | Seven signatures, three aliases and both CLI entry points checked across an actual PyPI upgrade; ten public examples, six ANSI cases and six real closed pipes. |
| B | PASS | Twelve fresh references, 853 grapheme vectors, 3,963 emoji vectors, 1,355 flag and keycap combinations, 15 width checks, 70 wrap comparisons, six ECMA cases and 20 comparisons with GNU coreutils 9.7. |
| C | PASS | 104 focused regressions passed. Tested 1,200 seeded inputs (3,600 fit, truncate and wrap calls), fixed diagnostics and malformed UTF-8. An eightfold input increase took 8.06 to 9.26 times as long across the four measured paths. |
| D | PASS | Exact archives, fresh external wheel, real no-cache upgrade with matched baseline hash, and sdist rebuilt to the same wheel hash on Windows 3.13.17. Both launchers passed, as did the installed matrix audit. |
| E | PASS | 16 test witnesses detected 15 independent mutations. 28 cases passed before and after without skips, and 48 hashes matched after each restoration. |

## Build and installation

- Wheel: `fa1e5ab32ab567702e5c9301da4647faa04111fd6d06a9c02c07708ec7ed2b09`.
- Source archive: `2587cc5f9872461b2d3cdd328a7c831e24573535511369a8f5219778b471db47`.
- Real PyPI 0.2.0 wheel: `f0fe810ff01bb7f71ff84141c27eca4b0733b1b0d9b9b965b82c7e368438d3c5`.

The public wheel was downloaded without the cache, verified by hash, and
removed by an upgrade to the audited 1.0.0 wheel. Both installed launchers
and the application API ran from outside the checkout. The native Windows
sdist rebuilt to the audited wheel digest. Ubuntu produced a byte-identical sdist. Its wheel has the same 20 member contents; only the ZIP central-directory host bytes differ. Its SHA-256 is `3aa5ee5c4314662a8d01765ea54d652c65a18bc9cce0ac46fc1dbc2b6d96f963`.

## Deliberate mutations (item 18)

Each change was applied and restored separately. The test in each row failed
with the change in place. The selected tests passed before and after the replay.

| ID | Deliberate bug | Contract that failed |
| --- | --- | --- |
| M01 | accept bool as a width | `tests/test_errors.py::test_width_must_be_an_int` |
| M02 | reject a permitted exact minimum | `tests/test_truncate.py::test_width_zero_keeps_only_escape_sequences` |
| M03 | invoke operations from string subclasses | `tests/test_release_regressions.py::test_text_and_integer_arguments_are_read_as_immutable_values` |
| M04 | echo a rejected choice | `tests/test_release_regressions.py::test_unknown_values_and_types_are_not_in_messages` |
| M05 | shorten the range of CSI final bytes | `tests/test_escapes.py::test_each_sequence_is_one_escape_piece` |
| M06 | shift regional-indicator pair boundaries | `tests/test_graphemes.py::test_regional_indicators_pair_up_from_the_start` |
| M07 | ignore the width floor set by spacing signs | `tests/test_release_regressions.py::test_a_spacing_mark_sets_a_floor_independently_of_emoji_style` |
| M08 | ignore emoji variation selectors | `tests/test_width.py::test_emoji_presentation_selector_widens_a_text_default_base` |
| M09 | measure wide East Asian characters as narrow | `tests/test_width.py::test_wide_east_asian_counts_two_columns` |
| M10 | put odd centre padding on the wrong side | `tests/test_pad_fit.py::test_pad_centre_puts_the_odd_column_on_the_right` |
| M11 | allow an unrepresentable padding result through | `tests/test_release_regressions.py::test_a_fill_whose_result_cannot_fit_a_python_string_reports_memory_error` |
| M12 | keep an indent that forces a fitting word to break | `tests/test_contract_edges.py::test_the_indent_goes_when_the_first_word_fits_a_line_but_not_after_it` |
| M13 | exclude layouts that exactly fit | `tests/test_columnize.py::test_exact_fit_is_accepted_and_one_more_column_is_not` |
| M14 | leak a descriptor after failed redirection | `tests/test_release_regressions.py::test_a_failed_pipe_redirect_releases_its_owned_descriptor` |
| M15 | defer pipe errors to interpreter shutdown | `tests/test_release_regressions.py::test_module_help_and_version_are_quiet_with_no_stdout_reader` |
| M16 | echo an unrecognized option | `tests/test_release_regressions.py::test_cli_parse_errors_do_not_quote_caller_values` |
| M17 | give an odd middle-cut column to the wrong end | `tests/test_truncate.py::test_ascii_middle_cut_puts_the_odd_column_at_the_start` |
| M18 | treat non-ASCII spaces as line breaks | `tests/test_contract_mutants.py::test_wrap_breaks_only_at_the_ascii_space` |
| M19 | strip trailing characters other than ASCII spaces | `tests/test_contract_mutants.py::test_columnize_strips_only_ascii_spaces_at_line_ends` |
| M20 | ignore column-major layout | `tests/test_columnize.py::test_column_order_fills_top_to_bottom` |
| M21 | omit visible prepended-width contributions | `tests/test_width.py::test_prepended_concatenation_mark_is_drawn` |
| M22 | change the CLI default gap | `tests/test_cli.py::test_items_are_laid_out_in_rows` |
| M23 | let text presentation overwrite a joined emoji width | `tests/test_release_regressions.py::test_text_presentation_selector_does_not_remove_emoji_structure` |
| M24 | drop distinct base width inside an emoji-led cluster | `tests/test_release_regressions.py::test_a_nonemoji_base_joined_after_an_emoji_keeps_its_width` |
| M25 | let an escape end a paragraph indent | `tests/test_wrap.py::test_escape_sequences_do_not_hide_the_paragraph_indent` |
| M26 | hide stand-alone tones on flags and keycaps | `tests/test_release_regressions.py::test_only_a_pictographic_base_absorbs_a_skin_tone` |

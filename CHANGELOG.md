# Changelog

## [Unreleased]

### Added

- CI on the released Okkama 0.7.5: format, lint, type check, tests, examples and a clean Blade consumer
  (`scripts/check.sh`).

### Changed

- License: MIT OR Apache-2.0 at your option (was GPL-3.0).

### Fixed

- Builds again on Okkama 0.6.4 and later (checked on 0.7.3 and 0.7.4). Since
  0.6.4 (#1018) std has one constructor, `Duration(seconds is rat)`, and no
  `DurationUnit`; the whole-second clock passed an `int`
  (`compose.ok:407`, "argument \"seconds\" must be rat, got int") and the test
  fixtures used `DurationUnit`. Both now pass `rat` seconds, the same idiom
  std's `MailMessage` uses (`Duration(seconds: whole.rat())`).
- Regression test: the draft clock's Duration is whole seconds and floors the
  origin clock.

## [0.1.0] — 2026-11-13

### Added

- Independent Blade package `mailcompose`, distributed as `Okkama-lang/ok-mail`.
- `MailDraft(...).message()` for text, HTML alternatives, attachments and headers.
- `MailAttachment(...).part()` with UTF-8 filename serialization and base64 bytes.
- Lazy stable composition, explicit clock/random capabilities, MIME bounds and
  header policy; compatibility with Okkama 0.5.4 fractional system clocks.
- Inline/integration tests, executable examples and a Blade consumer fixture.

| Before | With ok-mail |
|---|---|
| Build MimePart/MultipartBody trees and headers manually | MailDraft(...).message() |
| Hand-encode attachment metadata | MailAttachment(name:, media:, bytes:) |

# Changelog

## [Unreleased]

### Changed

- License: MIT OR Apache-2.0 at your option (was GPL-3.0).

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

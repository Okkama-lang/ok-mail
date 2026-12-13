# ok-mail

Compose text, HTML alternatives and attachments as standard Okkama `MailMessage`
objects. No MIME tree assembly at the call site and no network or filesystem I/O.

## Install

Requires Okkama and Blade **0.5.4** or later. Compatibility is verified against
0.5.4; future standard-library API changes may require a package update.

```sh
blade add mailcompose https://github.com/Okkama-lang/ok-mail 0.1.0
```

```typescript
import "pkg/mailcompose/src/compose" take MailDraft, MailAttachment;

let message = MailDraft(
    from: "Ada <ada@example.test>",
    to: ["grace@example.test"],
    subject: "Report",
    text: "The report is attached.",
    html: "<p>The report is attached.</p>",
    attachments: [
        MailAttachment(name: "report.pdf", media: "application/pdf", bytes: report_bytes)
    ]
).message();
```

`message.bytes()` gives CRLF wire bytes; `message.string()` gives a readable
representation with LF line endings. Pass the message to your delivery code;
the SMTP envelope remains explicit and separate.

The Git repository is `ok-mail`; the Blade package is `mailcompose` so it does
not shadow standard-library `mail/…` modules. Imports use **source paths**:
`pkg/mailcompose/src/compose`, not `mailcompose/compose`.

## Contract

- Plain text is required (an empty string is valid). Empty HTML means no alternative.
- Attachments take in-memory bytes and an explicit media type. Names are display
  metadata, never paths. UTF-8 filenames are MIME-encoded automatically.
- Construction binds inputs. The first successful `message()` observes sequences,
  clock and randomness; subsequent calls return the same composed message.
- All leaf bodies use base64. Std handles MIME serialization, encoding and parsing.
- `headers: MessageHeaders(...)`, `clock:`, `random:` and `limits:` are optional.
- Invalid input fails at `message()` or `MailAttachment.part()`, before a partial
  message is returned. `MailAttachment.part()` leaves final wire bounds to `bytes()`.
- Addresses support ASCII dot-atom local parts and DNS-style domains, optionally
  a simple ASCII display name such as `Ada Lovelace <ada@example.test>`.

See [API and restrictions](docs/api.md), [test procedures](docs/testing.md),
[examples](examples), and [design discussion](https://github.com/shootnix/okkama/issues/519).

## Development

Source lives in `src/`, with versionless module declarations. `blade.toml` and
the release tag must agree on `0.1.0` / `v0.1.0`. There are no package dependencies
or native declarations. Tests/examples are copied by Blade but are never run
during installation. The consumer fixture demonstrates local path installation.

## License

Licensed under either of

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE) or
  <https://www.apache.org/licenses/LICENSE-2.0>)
- MIT license ([LICENSE-MIT](LICENSE-MIT) or <https://opensource.org/licenses/MIT>)

at your option.

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in
this package by you, as defined in the Apache-2.0 license, shall be dual licensed as above, without
any additional terms or conditions.

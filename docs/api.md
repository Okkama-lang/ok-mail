# Composition API

## MailDraft

Required constructor arguments: `from is string`, `to is Sequencing<string>`,
`subject is string`, `text is string`.

| Optional argument | Type | Default |
|---|---|---|
| html | string | empty string (absent) |
| attachments | Sequencing<MailAttachment> | empty sequence |
| headers | MessageHeaders | empty headers |
| clock | Timing | SystemClock() |
| random | Randomizing | SecureRandom() |
| limits | MimeLimits | std defaults |

`message() is MailMessage` validates inputs, snapshots the sequences, composes and
fully validates the wire representation, then caches the successful message with
`once let`. Constructors do not read supplied effect capabilities. Sequence changes
before the first call are visible; changes after it are not. The cache is per draft,
not global. Failed composition is not cached and a retry may observe new effects.
No cross-thread synchronization or concurrent-use guarantee is added to std's
`once let`; externally serialize access to a shared draft.

The package floors the clock to whole seconds, including before the Unix epoch,
before calling std origination. This also works around Okkama 0.5.4 issue #518.
Std produces Date, Message-ID and the encoded Subject. A successful draft reads
the wall clock once; random calls also generate multipart boundaries, when needed.

## MailAttachment

`MailAttachment(name is string, media is string, bytes is @byte)` binds display
metadata and immutable bytes. `part(limits is MimeLimits = MimeLimits()) is
MimePart` produces a base64 attachment. Media types `multipart/*` and `message/*`
are rejected: structured attached messages need a separate future design.

Filenames can contain safe Unicode, spaces, quotes and path-looking text; nothing
is opened, extracted or sanitized. Empty names and control characters are refused.
Consumers that extract attachments must choose their own safe storage paths.
Duplicate names are allowed and retain input order.

## MIME layout

| Contents | Tree |
|---|---|
| text | text/plain |
| text, HTML | alternative(plain, html) |
| text, files | mixed(plain, files…) |
| text, HTML, files | mixed(alternative(plain, html), files…) |

Text is UTF-8. Text bytes, including newline spelling, are preserved exactly;
base64 serialization owns its wire line wrapping. MIME-Version is root-only.
All wire serialization is delegated to std. The package does not add SMTP
dot-stuffing or infer envelope recipients.

Boundaries use 24 random bytes, hex encoded. Child wire snapshots are checked
for the whole candidate, including nested boundaries and header values. At most
32 candidates are tried per multipart. Wrong random byte counts are rejected;
random/provider errors propagate. Child snapshot totals and the final tree are
bounded by the supplied `MimeLimits`. Std's body byte bound also limits total
wire bytes, not just the unencoded attachment data; base64 and headers need room.
Header byte/line budgets apply per MIME entity; part/depth/body accounting covers
the tree. Default bounds come from std (16 MiB wire/body, 1,000 parts, depth 16,
64 KiB headers per entity and 998 bytes per header line).

## Header policy and addresses

From/To require one ASCII mailbox per string: an unquoted dot-atom local part,
`@`, DNS-style labels with no empty or leading/trailing-hyphen label. An optional
display name accepts ASCII letters, digits, spaces, hyphens and dots. This is a
deliberate subset, not a full RFC address parser. Quoted local parts, comments,
groups, domain literals and SMTPUTF8 addresses are unsupported.

Subject accepts Unicode but no controls. Additional headers accept ASCII logical
values only. `MessageHeader` itself unfolds legal folding before the package sees
it; raw invalid header syntax remains a std `InvalidMessageHeader` error.

Reserved extra fields (case-insensitive): From, To, Cc, Bcc, Subject, Date,
Message-ID, MIME-Version, all Content-* and all Resent-*. Reply-To and Sender
must each contain one supported mailbox. Reply-To, Sender, In-Reply-To and
References cannot be repeated. Other fields, including repeated X-* fields, are
preserved in order; the package does not validate every extension's semantics.

## Errors and scope

`InvalidMailDraft.because(reason)` reports package policy, boundary exhaustion
and random-length violations. Std's typed media/encoding/header/limit errors and
user clock/random failures remain distinguishable. Message creation validates
the full wire before returning; oversized messages do not become partial results.

No SMTP, HTML rendering/sanitization, templates, DKIM, CID images, streaming,
filesystem access, HTML-only messages, Cc/Bcc or manual Date/Message-ID override.
These are outside 0.1.0; the design discussion tracks future API choices.

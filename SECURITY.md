# Security policy

GlyphJet is pre-alpha and not suitable for production or untrusted-input workloads until its parser and toolchain are independently validated. No stable release is currently supported.

Please report suspected vulnerabilities privately through [GitHub private vulnerability reporting](https://github.com/mshojaei77/GlyphJet/security/advisories/new) if enabled. If unavailable, open a minimal issue requesting a private contact channel without posting exploit details or sensitive PDFs. Include affected revision, impact, safe reproduction and relevant environment.

Parser design requirements: checked bounds and arithmetic; cumulative limits for streams, object references, recursion, fonts, CMaps and reconstruction; no embedded script execution, network fetches or launch actions. Do not treat successful structural repair as proof of safe or accurate transcription. Test malformed files under isolation and resource limits.

Do not disclose private client data or exploit details in public issues.

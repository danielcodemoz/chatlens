# QA — ChatLens 0.1.0

- Verified on Linux/Python/PySide6 Qt Quick using local synthetic test fixtures only.
- Core 16 tests: WhatsApp multiline/AM-PM and date ambiguity, time zone, ZIP/media, overlapping and identical-message deduplication, Telegram provenance/conflicts, Slack ZIP/JSON, Teams manual CSV, SQLite filters and question parser, Word/PDF exact evidence, supervised visual session, API request consent and safe mocked responses/storage.
- One Qt integration test uses QTest mouse clicks and a synthetic file picker to import a local TXT asynchronously, verifies isolated demo, searches, asks count question, opens visual agent, manually steps, pauses on focus loss, stops, returns to actual archive, switches EN/dark, and renders 640×420. Full suite: 17 passing.
- `chatlens-visual-light.png`: actual Qt light-theme screenshot with archive adapter and synthetic demo data. `chatlens-visual-dark-en.png`: actual dark-theme screenshot of explicitly simulated WhatsApp adapter. Other PNGs are actual Qt views, not mockup composites.
- All data, messages and API keys used in tests are artificial. No actual WhatsApp/PC access, network requests to providers, paid API usage, or live external agent control.
- Remaining release gates: native Windows build/install/uninstall, native Credential Manager integration (not tested on Linux), real API calls with user-approved credentials and costs, broader multilingual export corpora, native PDF glyph coverage, performance test on large archives, app signing/distribution. No Windows EXE, external app integration, production deployment or signed installer claimed.

### Preparação de distribuição Windows
7/7 verificações do modo de smoke em Linux a partir do código-fonte (Qt startup, render, SQLite FTS5, time zone, evidence, Word, PDF). Ícone ICO criado. Receita Windows e CI privadas preparadas; sem compilação nativa nem teste instalado até existir runner autorizado. Consulte WINDOWS-BUILD.md.

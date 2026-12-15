# Mobile Journey Patterns

**Public display name:** **Mobile Journey Patterns**. The underlying **Mobile-first Flow Kit** remains the repository name and source package for compatibility. This free, offline reference demonstrates a fictional three-step mobile journey with predictable state transitions, validation, focus handling and recovery.

**For product designers and frontend developers:** inspect and adapt interaction patterns, not a full CRM journey platform, synthetic-user simulator or accessibility certification. It is independent of the provisional Chimovra commercial brand and contains no connected AI model.

**See the pattern in context:** [Explore Sigma Code's fictional service-request UX case study](https://esheenj.github.io/compound-intelligence-starter/#ux-case-study). It places guided mobile navigation, focus recovery and actionable feedback alongside intake, workflow decisions and staff handoff. The public examples are independent and do not share an integrated CRM, backend or measured customer results.

**Support this open-source project (optional):** [Esheen Labs crypto support](https://esheenj.github.io/compound-intelligence-starter/support.html) accepts maintainer-supplied BTC on Bitcoin and USDT on Solana, Ethereum/ERC-20 or Tron/TRC-20. The destination addresses are **custodial Pionex exchange deposits** and may change; check the exact network, current address and minimum before sending. Contributions do not buy priority, access or execution authority. All demos and source remain free.

**Explore more open-source tools:** [Browse the live Esheen Labs AI and developer playgrounds](https://esheenj.github.io/compound-intelligence-starter/) for agent trust, prompt evaluation, dataset quality, UX patterns, design systems and engineering utilities. Each featured project links to its public source and interactive demo. Additional browser tools may live within an existing repository; demo-page totals should not be mistaken for separate GitHub repositories. All examples use fictional data and have documented limitations.

**Who this is for:** Try a guided mobile journey with validation, recovery and predictable user-flow state.

**[Open the GitHub-deployed responsive fictional journey](https://esheenj.github.io/mobile-first-flow-kit-oss/)** — [GitHub Pages deployment](https://github.com/esheenj/mobile-first-flow-kit-oss/actions/runs/42483166769) succeeded on **9 November 2026**. The seven-project collection separately passed a bounded independent public HTTPS Chrome check on 11 November 2026 ([acceptance evidence](https://github.com/esheenj/compound-intelligence-starter/actions/runs/43064815195)); physical-device and assistive-technology acceptance are not claimed.

[![Offline checks](https://github.com/esheenj/mobile-first-flow-kit-oss/actions/workflows/test.yml/badge.svg)](https://github.com/esheenj/mobile-first-flow-kit-oss/actions/workflows/test.yml)

**Experimental source preview · MIT · zero runtime dependencies**

Dependency-free responsive journey demo with bounded state transitions, validation and focus management.

A small, reusable reference for developers building human-centered interfaces. MIT licensed. No runtime packages, telemetry, account, keys or remote backend.

## Run

Node.js 20+ and Python 3 for the browser demo:

```sh
git clone https://github.com/esheenj/mobile-first-flow-kit-oss.git
cd mobile-first-flow-kit-oss
npm test
npm run demo
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000 on the same computer. No npm install is required. The package is source-only; private:true prevents accidental registry publishing.

## Run the actual browser MVP and contribute

The fictional journey in `index.html` now has an **exact-source GitHub Pages artifact**: `node scripts/stage_pages.mjs dist/pages` stages only the HTML and two ESM modules, and the CI checks the staged site through real Chrome at 320–1440px. No private source, account or backend is deployed. [Pages setup and actual HTTPS acceptance](docs/PAGES_RELEASE.md) are required before a live URL is advertised.

For a first contribution, try a bounded [regression or keyboard task](docs/GOOD_FIRST_ISSUES.md), and follow [CONTRIBUTING.md](CONTRIBUTING.md). GitHub Pages deployment is confirmed by Actions; independent external browser acceptance is still pending.

## Features

- Three-step journey: choose a template, name it, review and finish.
- Back preserves input; reset clears it; invalid actions fail explicitly.
- Responsive layout, native controls, live status and heading focus on transitions.
- Frozen synthetic choices and pure model tests.

## API v1

| Export | Contract |
| --- | --- |
| initialState() | Returns a fresh step 0 state |
| transition(state, action) | Returns a new state or throws FlowError |
| TEMPLATES | Frozen synthetic choices |

Actions: SELECT_TEMPLATE on step 0, EDIT_LABEL on step 1 (up to 50 characters), NEXT with required selection/3–50 character label, BACK before completion, RESET at any valid state. Completed state is terminal except RESET. State fields are step, template and label. No persistence or network.

## Minimal model example

```js
import { initialState, transition } from './src/flow.mjs';
let state = initialState();
state = transition(state, { type: 'SELECT_TEMPLATE', value: 'booking' });
state = transition(state, { type: 'NEXT' });
state = transition(state, { type: 'EDIT_LABEL', value: 'Synthetic booking' });
state = transition(state, { type: 'NEXT' });
state = transition(state, { type: 'NEXT' });
console.log(state.step); // 3: complete
```

The model has no DOM dependency. The small browser adapter in `src/app.mjs` owns rendering, validation associations and focus recovery. Reuse the model or study the adapter independently.

## Limitations and checks

This is a reference starter, not a production framework or WCAG certification. Unit tests cover model behavior, not every browser or assistive technology. Released as an experimental source preview after maintainer review and owner visual acceptance. Real-phone recordings show narrow and expanded layouts and selected interactions. Automated model/focus checks and prior Chromium checks are distinct evidence; screen-reader announcements, full physical-device journey, high zoom and the corrected button rendering are not fully verified. See [QA.md](QA.md) for the open checks. No production backend, private API gateway or credentials are required or included.

## Contribute

Start with [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), bug reports or feature requests. Useful feedback includes a synthetic reproduction, exact revision and observable expected result. Follow [community conduct](CODE_OF_CONDUCT.md) and [private vulnerability reporting](SECURITY.md).

## Roadmap

Complete the open device/accessibility matrix, improve examples and add focused integration tests based on real use cases. Propose a small synthetic reproduction in Issues. No adoption metrics are claimed.

[License](LICENSE) · [Design System Foundations](https://github.com/esheenj/design-system-foundations-oss)



## For AI-assisted contributions

Read [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md) and the machine-readable [project-manifest.json](project-manifest.json). Inspect current source and tests before editing. Keep changes small, fixtures synthetic and verification explicit. The manifest describes this public source; it grants no access or execution authority.

## Related public tools

- [Mobile-first Flow Kit](https://github.com/esheenj/mobile-first-flow-kit-oss)
- [Data Table Interactions](https://github.com/esheenj/data-table-interactions-oss)
- [Design System Foundations](https://github.com/esheenj/design-system-foundations-oss)

## Additional hosted tool: Error Recovery Playground

The **Inspect accepted transitions** panel lists each accepted action, prior/next phase and attempt number for the current fictional scenario. Rejected actions add no entry. The existing three-attempt budget permits at most six trace entries; Reset or a scenario change clears them, and reload starts over. This in-memory explanation is not persisted or authenticated evidence of real operations.

The [offline Error Recovery Playground](https://esheenj.github.io/mobile-first-flow-kit-oss/recovery.html) is an original educational browser simulation within this existing repository. It models bounded network retries, validation correction, stale-update conflicts and empty results without requests or stored personal data. It does **not** provide real HTTP retry handling or certify accessibility.

Run `node --test tests/recovery.test.mjs` to inspect deterministic state and hostile-input cases; full `npm test` and staged Chrome checks remain required. GitHub Actions publishing and independently observed external HTTPS reachability are separate evidence gates. The source is MIT licensed with invented data and no extra runtime packages.

## Additional hosted tool: Notification UX Lab

[Open the fictional Notification UX Lab](https://esheenj.github.io/mobile-first-flow-kit-oss/notifications.html) to explore local-only in-app message severity, dismissal, snooze state and recovery. The original immutable `src/notifications.mjs` model strictly accepts 1–8 synthetic notices and rejects duplicate IDs, invalid status and forged state. Real Chrome checks exercise the staged browser UI and offline CSP. No actual push notifications, timers, scheduled delivery, account, storage, telemetry, external dependency or network requests. Snoozed means **visually snoozed in the current page only** and does not arrange a reminder. It is a second additional tool in this existing MIT repository, not a new repository.

`summarizeInbox` and `changeInbox` validate the same complete snapshot: 1–8 distinct, valid notices and an integer revision from 0 through 100. Invalid summaries throw `NoticeFault` instead of presenting plausible counts; sparse source arrays are rejected by `newInbox`. Revision 100 remains readable but further updates require starting a new local inbox. These checks validate fictional data shape, not origin, authenticity or delivery.

At the shared `INBOX_REVISION_LIMIT` of 100 actions, the browser retains the current counts, explains the limit and disables notice actions. **Reset fictional inbox** remains available to start a fresh local example; keyboard focus returns to Reset, and normal actions become available again. No automatic reset discards the visible state.


# Research: Finance UI Table, Theme Toggle & Print

## Decision 1: CSS Custom Properties for Theme & Print

- **Decision**: Define all surface, text, border, and SVG chart colors (`--chart-grid`, `--chart-axis`, `--chart-label`) via CSS custom properties in `:root` (Dark Mode default), override them under `html[data-theme="light"]`, and override them to high-contrast light values inside `@media print`.
- **Rationale**: Updating inline SVG attributes (`stroke="var(--chart-grid)"`, `fill="var(--chart-label)"`) means charts switch themes and print on white paper automatically without re-rendering SVG DOM on theme toggle.
- **Alternatives Considered**: Re-rendering SVG charts in JS on theme change. Rejected because CSS variables handle both live theme toggling and `@media print` seamlessly.

## Decision 2: Unified Print Button Pattern Across All Tabs

- **Decision**: Place a `<button class="btn btn-print" type="button">Print</button>` immediately before each tab's **Refresh** button inside `.toolbar-actions`, bound to `window.print()`.
- **Rationale**: Keeps toolbar alignment consistent across **Summary**, **Finance Summary Updater**, and **Config Mapping**, while `@media print` hides non-report UI controls (`nav.tabs`, `#theme-toggle-btn`, `.btn-print`, refresh buttons, interactive readouts, and add/edit action controls).
- **Alternatives Considered**: Single global print button in header. Rejected because the clarified requirement specifies placing **Print** immediately to the left of each tab's **Refresh** button.

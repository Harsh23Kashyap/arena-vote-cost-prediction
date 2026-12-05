# UI spec: leaderboard climb costs

## Audience and job

A reader who knows what a leaderboard is but not this paper: a professor, a student, an engineer who runs an evaluation board. The job is to learn in one screen what the paper asked (how many fake votes move a model on Chatbot Arena), what our extension tested (can a closed-form formula predict that cost per model), and that our test missed its registered target. Then the reader picks one model from the 47-model cohort, sees the simulated cost next to both predictions, compares it with a second model and exports the case.

## Direction from the research object

The object is a standings table: models in rank order, one row each, a score gap to the model above. The page is a standings sheet. Rows are ruled with hairlines like a printed league table, ranks sit in a fixed mono column on the left, and the one chart is drawn as that same table turned into a measurement: each cohort model is a row in rank order, and the row carries the prediction error on a log axis.

## Type pairing

- Headings: Big Caslon, falling back to Georgia. A table-of-standings serif with low contrast at small sizes.
- Text and labels: Avenir Next, falling back to Helvetica Neue and system sans.
- Figures, ranks and model ids: SF Mono, falling back to Menlo and ui-monospace, tabular figures.
- Weights 400 and 500 only. Sentence case labels, no tracked uppercase.

## Palette with contrast

Values and ratios are in palette.json and checked by `prt contrast`.

- Light: paper #f7f5f0, ink #1c1f24, muted ink #4d535c, hairline #c9c4b8, accent #2d4a7a (slate ink used for the Newton prediction and the selected row), control mark #6b5d45 (umber ring).
- Dark: ground #15181d, ink #e8e6e1, muted #a9adb4, hairline #3a3f47, accent #9db4dc, control #cdb791.
- The accent appears in two places only: the Newton marks in the chart and the selected-case outline.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Sections separated by 48. Table rows 32 high in the chart, 44 for controls.

## Layout archetype

Standings sheet: a two-column first screen (question, paper result and our finding on the left; the saved case card for one real model on the right), then the full-width error ladder with the case inspector and compare control, then labelled disclosures for the paper, the reproduction, the extension, methods and limits, evidence and sources.

## Signature visualisation

Error ladder: the 47 cohort models as rows in leaderboard rank order. Each row has a log10 axis of predicted over simulated cost, a zero spine and a shaded band of plus or minus 0.05 (the registered margin). The Newton prediction is a filled slate dot, the vote-count control a hollow umber ring, joined by a hairline so the reader sees which one sits nearer the spine. The selected model's row is outlined. Rows are buttons, so a click selects the case.

## Control states

Select, buttons and chart rows: default hairline border, hover a surface step, focus a 3px ring in ink, pressed a darker surface, disabled muted ink. Loading shows "Loading saved results" with aria-busy; failure shows an explanation and a Retry button.

## Motion

One user-started playback: "Step through the cohort" walks the selection down the 47 rows, one row each 600 ms, stops at the end, pauses on click and when the tab is hidden. Under reduced motion the play control is hidden and a line says to use the selector. No other motion.

## Copy tone

Plain statements with denominators. Every heading names its own setting (amended run, sealed run, development slice). The missed target is stated as missed. Headline numbers come only from claims.json display values. Per-case figures in the inspector and chart come from the validated rows of results/amendment-1/extension/extension.json, projected by build/project_data.py and compared back by build/check_projection.py.

## References and the decision each informed

1. Printed football league tables: ranks in a fixed left column, hairline rules, no fills; informed the row structure of the chart and the case table.
2. Cleveland dot plots (W. S. Cleveland, The Elements of Graphing Data): one row per item with dots on a shared axis; informed the choice of a dot ladder over bars.
3. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): one accent used once or twice, quiet chrome, one main chart; informed the two-place accent rule and the absence of cards with icons.
4. The paper's own Tables 4 and 5: votes to climb by starting rank; informed putting the 1-place climb cost, not the score, at the center of the case card.

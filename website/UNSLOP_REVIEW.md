# Unslop review

Guide: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md, every group. Screenshots looked at as images, 3 of 3 allowed: qa/screenshots/phone-text-250.png (first QA run), desktop-home.png and tablet-text-200.png (second run).

## Signs found and fixed

- Layout, phone at 250% text: the first screen stayed in two columns because the breakpoint was a media query in rem, so the headline and the case card were squeezed to a few words a line. Fixed with an auto-fit grid that stacks as text grows, smaller side padding and a lower headline minimum size.
- Chart: the ladder axis was symmetric around zero, so one outlier on the left left the right third of every row empty. Fixed by fitting the axis to the data range with zero inside it.
- Motion and stability: the page below the first screen jumped when the saved results arrived (desktop layout shift 0.116 in the first Lighthouse run). Fixed by reserving the application's space while data loads.
- Accessibility of chart rows: each row's spoken name did not contain its visible text. Fixed by putting the error values in hidden text inside the row instead of an aria-label.

## Signs checked and absent

- Surfaces and color: one paper surface and one raised step, no gradients, glows or blobs; the accent is used for the Newton marks and the selected row only.
- Type: headings at weight 400, sentence case labels, no tracked uppercase, figures in one mono face with tabular digits.
- Icons: none; the legend uses the chart's own marks.
- Copy: no greeting, no exclamation marks, no hype words; the missed target is stated as missed.
- Components: no badges or pills; one chart with two series and one highlight.

## Open

- The band of 0.05 is pale at the chart's scale; it is labelled in the help text above the chart.
- No spoken screen-reader session was run.

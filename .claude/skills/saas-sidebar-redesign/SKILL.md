---
name: saas-sidebar-redesign
description: Redesign a Vue 3 app's UI into a modern SaaS-style interface with a fixed vertical navigation sidebar on the left instead of a top nav bar, a consistent spacing scale, and a polished professional look. Use this skill whenever the user wants to move navigation from a top bar to a sidebar, modernize or "SaaS-ify" a Vue dashboard or admin UI, make the layout look more professional or consistent, or fix inconsistent spacing and styling across views, even if they never say "sidebar" or "redesign".
---

# SaaS sidebar redesign for Vue 3

Turn a Vue 3 app with a top navigation bar into a SaaS-style app shell: a fixed left sidebar for navigation, a slim page header, and a content area built on shared design tokens. The goal is a coherent look from one set of rules, not a pile of per-view tweaks.

Scope is the **shell plus shared tokens**: layout, navigation, spacing scale, and the shared card, table, button, input, and filter styles. Leave view logic, data fetching, routing, and i18n keys alone. Restyling every view individually is out of scope unless the user asks.

## 1. Discover before changing anything

Read the app first. Every project differs, and the redesign should adapt to what is there.

- Find the shell: usually `App.vue`. Note the nav markup, the router links (and which are `router-link` vs buttons), any filter bar, profile menu, language switcher, and modals mounted at the root.
- Find the existing palette and fonts. Reuse them. If the project documents a palette or rules (CLAUDE.md, a design doc), follow them; for example, no emojis in the UI means icons must be inline SVG, not emoji.
- Check whether styles are scoped, global, or in a separate stylesheet, and where the shared classes (`.card`, `.btn`, tables) live.
- Check the routes and i18n usage so nav labels keep using the existing translation keys.
- Look at two or three views to see how they use the shared classes, so token changes land everywhere.
- Grep the app for the class names you plan to use (`.page-header`, `.sidebar`, `.card`, `.main-content`). Views often already define global classes with the same names, and a collision silently restyles them. The names in `references/layout.md` are suggestions; rename on conflict (for example `.shell-header`).
- Open the components that sit in the old top bar (filter bar, profile menu, language switcher) and read their styles. They often assume the top bar: `position: sticky` with a hard-coded `top`, a max-width container, a bottom border, or dropdowns that open downward. These need overriding once they move.

Then take a "before" screenshot of the running app if a dev server and browser tooling are available.

## 2. Delegate .vue edits if the project requires it

Some projects require that significant `.vue` changes go through a specialist subagent (for example `vue-expert`). Check CLAUDE.md. If there is such a rule, hand the shell rewrite to that agent with the plan from this skill, rather than editing the file directly. If you are already running as that specialist agent, do the edit yourself; delegating to yourself only adds a hop.

## 3. Define design tokens first

Put tokens in one place (CSS custom properties on `:root` in the global stylesheet) before touching components, so spacing and color stay consistent. See `references/tokens.md` for the starting scale and how to derive tokens from an existing palette.

Why first: inconsistent spacing usually comes from many one-off pixel values. Replacing them with a small scale is what produces the "polished" feel.

## 4. Build the shell

Layout: `app` is a two-column grid, sidebar (fixed width, about 240px) and a main column that scrolls independently. See `references/layout.md` for the structure, sidebar anatomy, active-state styling, and responsive behavior.

Key points:
- Move brand, nav links, and (if present) profile and language controls into the sidebar. Nav links keep their `router-link` targets and translation keys.
- Mark the active route clearly (tinted background plus a stronger text color), not just an underline.
- Add a slim header in the main column for global controls such as filters and the mobile menu button. If views already render their own page titles, keep the header free of titles so they are not duplicated and no new translation keys are needed.
- Under about 900px, collapse the sidebar into an off-canvas drawer with a menu button, so the app stays usable on small screens.
- Keep keyboard and screen-reader basics: `nav` landmark with a label, visible focus rings, `aria-current="page"` on the active link.

## 5. Apply shared styles consistently

Update the shared classes to use the tokens: cards (border, radius, padding), tables (row height, header style), buttons, inputs and selects, badges and status colors, modal surfaces. Replace hard-coded spacing in shared styles with the scale. Do not restyle individual views beyond removing assumptions the old layout made (for example a max-width container or top padding that existed to clear the top bar).

For child components that carried top-bar assumptions (found in step 1), prefer overriding from the shell stylesheet with a more specific selector (for example `.app-shell .page-header .filter-bar`) over editing the components. That keeps the change in one file and within scope. Edit the component only if an override cannot reach the problem, and say so in the report.

Keep the app's existing status and badge colors. The sample hex values in `references/tokens.md` are placeholders for projects that have none.

## 6. Verify

- Run the dev server and open every route; check for layout breakage, horizontal scroll, and content hidden under the sidebar.
- Resize to a narrow width and confirm the drawer works. Wait for the sidebar transition to finish (or navigate) before taking a screenshot; one taken mid-resize can catch the drawer sliding and look like a bug.
- Open both footer dropdowns (profile, language) and confirm neither is clipped.
- Measure horizontal overflow on every route, not just one (`document.documentElement.scrollWidth` vs `clientWidth`).
- Take "after" screenshots and compare to "before".
- Run the project's build (`npm run build`) to catch template errors.
- Check the browser console for new errors.

Report what changed, which files, and anything deliberately left alone.

## Things to avoid

- Hard-coding spacing values outside the scale. Type sizes, 1px borders, icon sizes, control heights and grid minimum widths are exempt; they have their own scales.
- Adding a UI library or font dependency the user did not ask for.
- Changing route paths, i18n keys, or component props.
- Emojis as icons when the project forbids them; use inline SVG.

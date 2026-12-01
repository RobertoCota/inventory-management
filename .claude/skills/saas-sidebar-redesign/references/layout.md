# Shell layout

## Structure

```vue
<div class="app-shell">
  <aside class="sidebar" :class="{ open: drawerOpen }">
    <div class="sidebar-brand">...</div>
    <nav class="sidebar-nav" aria-label="Main">
      <router-link v-for="item in navItems" :key="item.to" :to="item.to" class="nav-link">
        <svg class="nav-icon" aria-hidden="true">...</svg>
        <span>{{ item.label }}</span>
      </router-link>
    </nav>
    <div class="sidebar-footer"><!-- language switcher, profile menu --></div>
  </aside>
  <div class="main-column">
    <header class="shell-header"><!-- menu button (mobile), global filters --></header>
    <main class="main-content"><router-view /></main>
  </div>
</div>
```

Build `navItems` from the existing links so route paths and translation keys stay identical. Use `router-link`'s own active class (`router-link-exact-active`) instead of comparing `$route.path` by hand. `router-link` also sets `aria-current="page"` on the active link automatically, so do not add it yourself. Class names here are suggestions: grep for collisions first (views often already use a global `.page-header`, which is why the shell header is `.shell-header`).

## CSS essentials

```css
.app-shell { display: grid; grid-template-columns: var(--sidebar-width) 1fr; min-height: 100vh; background: var(--color-bg); }
.sidebar { position: sticky; top: 0; height: 100vh; display: flex; flex-direction: column;
  padding: var(--space-4); gap: var(--space-5); background: var(--color-surface);
  border-right: 1px solid var(--color-border); }
.sidebar-nav { display: flex; flex-direction: column; gap: var(--space-1); }
.nav-link { display: flex; align-items: center; gap: var(--space-3); padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md); color: var(--color-muted); font-size: 14px; font-weight: 500; text-decoration: none; }
.nav-link:hover { background: var(--color-bg); color: var(--color-ink); }
.nav-link.router-link-exact-active { background: var(--color-accent-soft); color: var(--color-accent); }
.nav-link:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }
.sidebar-footer { margin-top: auto; }
.main-column { min-width: 0; display: flex; flex-direction: column; }
.main-content { padding: var(--space-5) var(--space-6); }
```

`min-width: 0` on the main column stops wide tables from forcing horizontal page scroll. Leave `overflow` visible on the sidebar so the footer dropdowns are not clipped; if short windows must not push the footer off-screen, make only `.sidebar-nav` scroll (`overflow-y: auto; min-height: 0`) and keep the footer outside it. A dark sidebar (`--color-ink` background, light text) is an equally valid choice if it suits the existing palette; keep the contrast rules.

## Responsive

Below 900px: single column, sidebar `position: fixed; transform: translateX(-100%)`, `.open` slides it in over a dim backdrop, and the page header shows a menu button. Close the drawer on route change, backdrop click and Escape. Use `visibility: hidden` while closed so its links leave the tab order. Make the sidebar's `transform` transition apply only inside the media query; otherwise the sidebar animates when a desktop window is resized across the breakpoint.

## Root-level pieces

Modals mounted at the app root stay where they are. Dropdowns that used to open downward from the top bar (profile menu, language switcher) now sit at the sidebar bottom, so make them open upward (`bottom: 100%; top: auto`) or to the right and check they are not clipped by `overflow`.

If the dropdown's CSS is `scoped` inside its own component, a plain override loses on specificity. Override from the shell stylesheet with a longer selector that starts at the shell, for example `.app-shell .sidebar-footer .dropdown-menu { top: auto; bottom: 100%; left: 0; right: auto; }`, rather than editing the component. The same applies to a filter bar or other child that assumed the top bar (sticky `top`, max-width container, bottom border).

## Icons

Use small inline SVGs (24px viewBox, 1.5-2px stroke, `currentColor`) so they follow text color. No emoji and no icon library unless the project already has one.

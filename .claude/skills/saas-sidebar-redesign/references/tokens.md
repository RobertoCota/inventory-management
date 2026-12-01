# Design tokens

Define once on `:root`, in the global stylesheet. Reuse the project's existing colors where they exist; the values below are a neutral slate starting point.

## Spacing (4px base)

```css
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 24px;
  --space-6: 32px;
  --space-7: 48px;
}
```

Rules of thumb: 16px inside compact components, 24px card padding, 24-32px page padding, 8px between icon and label, 4px between nav items. Use only scale values for padding, margins and gaps. Exempt: font sizes (see Type), 1px borders, icon sizes (20-24px), control heights (for example 36px buttons) and grid `minmax` widths.

## Color

Derive from the existing palette. If the project has a dark ink, a mid gray, and a light border, map them:

```css
:root {
  --color-ink: #0f172a;        /* primary text, sidebar background if dark */
  --color-muted: #64748b;      /* secondary text, inactive nav */
  --color-border: #e2e8f0;
  --color-surface: #ffffff;
  --color-bg: #f8fafc;         /* page background */
  --color-accent: #2563eb;     /* active nav, primary buttons */
  --color-accent-soft: #eff6ff;/* active nav background */
  --color-success: #16a34a;
  --color-warning: #ca8a04;
  --color-danger: #dc2626;
}
```

The success, warning and danger values are placeholders for apps with no status colors. If the app already has them, use the app's values and do not swap them for these, since badges and charts across views depend on them. Check contrast for text on tinted backgrounds (aim for at least 4.5:1).

## Shape and depth

```css
:root {
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --sidebar-width: 240px;
}
```

Prefer a 1px border over heavy shadows; use shadows only for elevated surfaces (menus, modals).

## Type

Keep the project's font. Set a clear scale: 12px captions, 14px body and nav, 16px card titles, 20-24px page titles. Use weight 500-600 for emphasis, not larger sizes.

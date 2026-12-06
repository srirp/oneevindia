# OneEV India Frontend

Next.js 14 (App Router) frontend for the OneEV India EV charging station discovery platform.

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Map**: MapLibre GL JS (OpenStreetMap tiles)
- **State**: React hooks + Zustand (optional)
- **HTTP**: Axios
- **Date**: date-fns

## Project Structure

```
frontend/
├── src/
│   ├── app/              # Next.js App Router pages
│   │   ├── globals.css   # Global styles + Tailwind
│   │   ├── layout.tsx    # Root layout
│   │   └── page.tsx      # Main map page
│   ├── components/       # React components
│   │   ├── StationList.tsx
│   │   ├── FilterPanel.tsx
│   │   └── VehicleSelector.tsx
│   └── types/            # TypeScript types
│       └── api.ts        # API response types
├── package.json
├── tsconfig.json
├── next.config.js
├── tailwind.config.js
└── postcss.config.js
```

## Quick Start

```bash
# 1. Install dependencies
npm install

# 2. Set environment variable (optional)
# Create .env.local:
# NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

# 3. Start development server
npm run dev

# 4. Open http://localhost:3000
```

## Build for Production (Static Export)

```bash
# Build static files for Cloudflare Pages / Netlify / Vercel
npm run build

# Output in ./out directory
```

## Deployment

### Cloudflare Pages (Recommended)
1. Connect GitHub repository
2. Build command: `npm run build`
3. Build output directory: `out`
4. Environment variable: `NEXT_PUBLIC_API_URL=https://your-api.onrender.com/api/v1`

### Netlify / Vercel
Similar configuration - static export supported.

## Features

### Map View
- Interactive MapLibre map with OpenStreetMap tiles
- Clustered station markers at low zoom
- Individual station markers with color coding:
  - 🔴 Red: DC Fast Charging
  - 🔵 Blue: AC Charging
  - 🟣 Purple: Mixed (AC + DC)
  - ⚫ Gray: Unknown
- Geolocation support
- Popup with station details on click

### Station List (Right Sidebar)
- All stations in current map view
- Real-time filtering sync with map
- Compatibility indicators when vehicle selected
- Data freshness status badges
- Quick "Directions" links to Google Maps

### Filter Panel (Left Sidebar)
- Connector type dropdown (CCS2, Type 2, CHAdeMO, Bharat AC/DC, etc.)
- Charging type (AC / DC / All)
- Minimum power filter (3.3kW to 150kW+)
- Operator filter
- Clear all filters button

### Vehicle Selector (Left Sidebar)
- Grouped by manufacturer + model
- Shows AC/DC connector specs per variant
- Visual compatibility badges (green check / red X)
- Enables vehicle-specific station filtering

## API Integration

The frontend expects the backend API at `NEXT_PUBLIC_API_URL` (default: `http://localhost:8000/api/v1`).

Key endpoints used:
- `GET /stations` - With geographic and filter params
- `GET /stations/{id}` - Station details
- `GET /operators` - Operator list for filter dropdown
- `GET /vehicles` - Vehicle list for selector
- `GET /vehicles/{id}/compatible-stations` - Compatibility search

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API base URL | `http://localhost:8000/api/v1` |

## Customization

### Colors
Edit `tailwind.config.js` to customize the color palette (primary green, secondary blue).

### Map Style
Change the MapLibre style URL in `page.tsx`:
```typescript
style: 'https://demotiles.maplibre.org/style.json'
// Or use other free styles:
// 'https://tiles.openfreemap.org/styles/liberty'
// 'https://tiles.openfreemap.org/styles/positron'
```

### Add New Components
Create new components in `src/components/` and import in `page.tsx`.

## Performance Notes

- Uses `next export` for static hosting (no server required)
- MapLibre only loads on client side (`'use client'`)
- Station data fetched dynamically based on map viewport
- Debounced API calls (300ms) on map move
- Clustering reduces marker overhead at low zoom

## Browser Support

- Modern browsers (Chrome, Firefox, Safari, Edge)
- Requires WebGL for MapLibre
- Mobile responsive (tested on iOS Safari, Chrome Android)

## Next Steps

1. Add user authentication for favorites/reports
2. Implement trip planning / route calculation
3. Add station detail page (`/station/[id]`)
4. Implement PWA for offline map tiles
5. Add unit tests (Jest + React Testing Library)
6. Set up CI/CD for automatic deployment
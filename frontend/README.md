# AETHER-ETL Frontend Dashboard

A modern, production-grade frontend dashboard for the AETHER-ETL distributed data synthesis engine.

## Features

- **Real-time Metrics**: Live monitoring of ETL pipeline metrics
- **Beautiful UI**: Built with Next.js 14, TypeScript, and Tailwind CSS
- **Modern Components**: Using shadcn/ui for polished, accessible components
- **Responsive Design**: Works seamlessly on desktop and mobile
- **Interactive Charts**: Visualize pipeline throughput with Recharts
- **Auto-refresh**: Automatic data refresh every 10 seconds
- **Health Monitoring**: System health status indicators
- **Pipeline Visualization**: Track progress through all ETL stages

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Components**: shadcn/ui (Radix UI primitives)
- **Charts**: Recharts
- **Icons**: Lucide React

## Prerequisites

- Node.js 18+ and npm/yarn/pnpm
- The backend ETL services running (from the main project)

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
# or
yarn install
# or
pnpm install
```

3. Configure the API URL (optional):
   By default, the frontend connects to `http://localhost:8000`. To change this:
   ```bash
   # Edit .env.local
   NEXT_PUBLIC_API_URL=http://your-api-url:8000
   ```

## Running the Frontend

### Development Mode

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

The dashboard will be available at [http://localhost:3000](http://localhost:3000)

### Production Build

```bash
npm run build
npm start
```

## Integration with Backend

The frontend connects to the existing FastAPI Metrics API:

- **Health Check**: `/health`
- **Metrics Summary**: `/api/v1/metrics/summary`

Make sure the backend services are running before starting the frontend:

```bash
# From the project root
docker compose up -d
```

## Dashboard Features

### Metrics Cards
- **Raw Records**: Total records ingested from web sources
- **Enriched Records**: Records with sentiment and quality scores
- **Geolocated Records**: Records with geographic metadata
- **Canonical Groups**: Deduplicated record groups

### Pipeline Status
Visual progress indicators for each ETL stage:
- Ingestion
- Enrichment
- Geolocation
- Deduplication

### Analytics
Interactive bar chart showing pipeline throughput across stages.

### System Health
Real-time health status of the backend API.

## Project Structure

```
frontend/
├── app/
│   ├── globals.css       # Global styles with Tailwind
│   ├── layout.tsx        # Root layout with fonts
│   └── page.tsx          # Main dashboard page
├── components/
│   ├── ui/               # shadcn/ui components
│   │   ├── badge.tsx
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── progress.tsx
│   │   └── tabs.tsx
│   ├── header.tsx        # Navigation header
│   ├── metrics-card.tsx  # Metric display cards
│   ├── metrics-chart.tsx # Analytics chart
│   └── pipeline-stage.tsx # Pipeline stage visualization
├── lib/
│   ├── api.ts            # API client functions
│   └── utils.ts          # Utility functions
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.js
```

## Customization

### Colors
The color scheme is defined in `app/globals.css` using CSS custom properties. Modify the `:root` selector to change the theme.

### Components
All UI components are in `components/ui/` and can be customized or extended.

### API Integration
Modify `lib/api.ts` to add additional API endpoints or change the data fetching logic.

## Performance

- **Optimized Images**: Next.js automatic image optimization
- **Code Splitting**: Automatic route-based code splitting
- **Tree Shaking**: Unused code is eliminated in production builds
- **Caching**: API responses are cached appropriately

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

Same as the main AETHER-ETL project.

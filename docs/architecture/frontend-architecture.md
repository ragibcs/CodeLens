# Frontend Software Architecture Specification

## 1. Executive Summary & Tech Stack

This document defines the frontend architecture for the **AI Code Review Platform**. The frontend is built using modern React, TypeScript, and a feature-first architectural pattern.

### Technology Stack:
- **Framework**: React 18 + TypeScript (Strict Mode targeting zero `any`).
- **Build Tool**: Vite (Lightning-fast HMR and optimized production bundles).
- **Server State Management**: TanStack Query v5 (React Query).
- **Client / UI State Management**: Zustand.
- **Styling & UI**: TailwindCSS + Lucide Icons.
- **Data Visualization**: Recharts (for security trends & AI agreement metrics).

---

## 2. Feature-Folder Architecture

The frontend source code (`frontend/src/`) adheres to a domain-driven feature folder structure. Code is colocated by business capability rather than technical role.

```
frontend/src/
├── assets/                  # Global static images, fonts, styles
├── components/              # Shared, generic UI design system components (Button, Modal, Table, Badge)
├── config/                  # App configuration, env variables, constants
├── features/                # Feature-based domain modules
│   ├── auth/                # GitHub OAuth SSO, JWT session management
│   ├── organization/        # Tenant organization setup, member RBAC management
│   ├── repositories/        # Repository listing, sync, size tier classification
│   ├── scans/               # Review job triggering, state machine progress tracking
│   ├── reports/             # Interactive PR diff viewer, inline AI suggestions
│   └── analytics/           # Quality trend charts, reviewer vs. AI agreement metrics
├── hooks/                   # Shared generic React hooks
├── lib/                     # Configured instances (axios client, queryClient)
├── routes/                  # React Router page definitions
├── stores/                  # Global UI state stores (theme, active tenant)
├── types/                   # Global TypeScript type definitions
└── App.tsx                  # Root Application component & provider setup
```

### Feature Module Structure Standard
Every feature directory under `src/features/{feature_name}/` MUST follow this inner structure:

```
src/features/repositories/
├── api/                     # TanStack Query query/mutation hooks & Axios endpoints
│   ├── getRepositories.ts
│   └── syncRepositories.ts
├── components/              # Feature-specific components
│   ├── RepositoryList.tsx
│   └── RepositoryCard.tsx
├── hooks/                   # Feature-specific custom hooks
├── stores/                  # Feature-specific Zustand UI state (e.g. filter state)
├── types/                   # Feature domain TypeScript interfaces
└── index.ts                 # Public API barrel file exporting public feature components/hooks
```

---

## 3. Container vs. Presentational Component Pattern

To guarantee testability and UI decoupling, components are divided into Containers and Presentational views:

### 3.1 Container Components (`*Container.tsx` or Page Routes)
- **Role**: Handles data fetching via TanStack Query hooks, connects to Zustand stores, extracts router params, and passes data/handlers down to presentational components.
- **Rule**: Contains ZERO styling or JSX layout logic beyond wrapping presentational components.

### 3.2 Presentational Components (`*View.tsx` or Atomic UI)
- **Role**: Pure, deterministic components that accept data and callback functions exclusively via React `props`.
- **Rule**: Performs ZERO direct data fetching or API calls. Renders empty states gracefully when props arrays are empty.

```tsx
// Example Presentational Component with mandatory Empty State handling (NFR-001)
interface RepositoryListProps {
  repositories: Repository[];
  isLoading: boolean;
  onSync: () => void;
}

export const RepositoryListView: React.FC<RepositoryListProps> = ({ repositories, isLoading, onSync }) => {
  if (isLoading) return <LoadingSpinner />;
  
  if (repositories.length === 0) {
    return (
      <EmptyState 
        title="No Repositories Connected"
        description="Connect your GitHub Organization to begin automated code reviews."
        actionButton={<Button onClick={onSync}>Sync Repositories</Button>}
      />
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {repositories.map((repo) => (
        <RepositoryCard key={repo.id} repository={repo} />
      ))}
    </div>
  );
};
```

---

## 4. State Management Boundaries

State is strictly partitioned into two categories:

### 4.1 Server State (TanStack Query v5)
- **Scope**: All data fetched from backend APIs (repositories, scan findings, user profiles, analytics).
- **Rule**: Server state MUST NEVER be manually duplicated into Redux/Zustand stores. Cache lifetime, background refetching, and invalidation are managed strictly via TanStack Query `queryKey` factories:

```typescript
export const repositoryKeys = {
  all: ['repositories'] as const,
  lists: () => [...repositoryKeys.all, 'list'] as const,
  list: (filters: string) => [...repositoryKeys.lists(), { filters }] as const,
  details: () => [...repositoryKeys.all, 'detail'] as const,
  detail: (id: string) => [...repositoryKeys.details(), id] as const,
};
```

### 4.2 Client / UI State (Zustand)
- **Scope**: Ephemeral browser state (sidebar open/closed, active modal ID, diff viewer expanded lines, active filters).
- **Rule**: Use lightweight, atomic Zustand stores:

```typescript
interface DiffViewerUIStore {
  selectedLine: number | null;
  activeFilter: 'ALL' | 'CRITICAL' | 'HIGH';
  setSelectedLine: (line: number | null) => void;
  setActiveFilter: (filter: 'ALL' | 'CRITICAL' | 'HIGH') => void;
}

export const useDiffViewerStore = create<DiffViewerUIStore>((set) => ({
  selectedLine: null,
  activeFilter: 'ALL',
  setSelectedLine: (line) => set({ selectedLine: line }),
  setActiveFilter: (filter) => set({ activeFilter: filter }),
}));
```

---

## 5. API Client & Data Fetching Conventions

### 5.1 Axios Client Instance & JWT Interceptors
All API traffic flows through a central configured Axios client (`src/lib/api-client.ts`):
- Auto-injects Authorization header: `Authorization: Bearer ${accessToken}`.
- Intercepts HTTP 401 response: Triggers silent JWT refresh token flow (`FR-002`). If refresh fails, clears session and redirects to GitHub OAuth login.
- Intercepts HTTP 403 response: Displays global permission notification ("Action requires Reviewer or Admin role") (`FR-022`).

### 5.2 Zero Mock Data & Mandatory Empty States
In strict compliance with `ragib.md` and `NFR-001`:
- Components MUST fetch data from real API endpoints.
- Hardcoded fallback array data (`const mockRepos = [...]`) is strictly forbidden in production code.
- If backend returns HTTP 200 with `[]`, components MUST render a dedicated `<EmptyState />` UI component.

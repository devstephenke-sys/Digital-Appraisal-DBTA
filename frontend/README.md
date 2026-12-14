# DBTA Digital Appraisal System - Frontend

Next.js frontend for the Don Bosco Tech Africa Digital Appraisal System.

## Tech Stack

- **Framework**: Next.js 16.4.3 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS v4
- **State Management**: Zustand
- **HTTP Client**: Axios
- **Authentication**: Django REST Framework Session Auth

## Prerequisites

- Node.js 18+
- npm or yarn
- Django backend running on http://localhost:8000

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment variables in `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=DBTA Digital Appraisal System
NEXT_PUBLIC_APP_VERSION=1.0.0
```

## Development

Start the development server:
```bash
npm run dev
```

The application will be available at http://localhost:3000

## Build for Production

Build the application:
```bash
npm run build
```

Start the production server:
```bash
npm start
```

## Project Structure

```
src/
├── app/                      # Next.js App Router pages
│   ├── director/            # Director dashboard pages
│   │   └── dashboard/       # Director dashboard with live statistics
│   ├── employee/             # Employee self-assessment pages
│   │   ├── dashboard/       # Employee dashboard with appraisal list
│   │   └── appraisals/[id]/ # Self-assessment form
│   ├── supervisor/           # Supervisor review pages
│   │   ├── dashboard/       # Supervisor dashboard with pending reviews
│   │   └── appraisals/[id]/ # Supervisor review form
│   ├── login/                # Login page
│   ├── unauthorized/         # Unauthorized access page
│   ├── layout.tsx            # Root layout
│   ├── page.tsx              # Home page (redirects by role)
│   └── globals.css           # Global styles
├── components/
│   ├── layout/               # Layout components
│   │   └── dashboard-layout.tsx
│   └── providers.tsx         # Context providers
├── lib/
│   ├── api.ts                # API client
│   ├── auth.ts               # Authentication utilities
│   ├── store.ts              # Zustand state store
│   └── middleware.ts         # Route protection middleware
└── types/
    ├── index.ts              # TypeScript type definitions
    └── next-auth.d.ts        # NextAuth type extensions
```

## Features

### Authentication
- Session-based authentication with Django REST Framework
- Role-based access control (Director, Supervisor, Employee)
- Automatic redirect to appropriate dashboard based on role

### Director Dashboard
- Live statistics from database (total employees, self assessments, pending approval, finalized, etc.)
- Supervisor workload tracking with pending/completed/overdue counts
- Recent appraisals list with status tracking
- Clean, card-based UI with DBTA branding

### Employee Dashboard
- List of personal appraisals with status tracking
- Quick stats (completed, in progress, total)
- Self-assessment form with section-by-section rating inputs
- Draft save and submit functionality
- Read-only mode for submitted/finalized appraisals

### Supervisor Dashboard
- Pending reviews queue with employee self-assessments
- Completed reviews list
- Team appraisal overview
- Supervisor review form with employee rating comparison
- Return for revision functionality with mandatory reason
- Independent supervisor rating input

## Design System

### Color Scheme (DBTA Brand)
- Primary: #1e3a8a (Dark Blue)
- Secondary: #64748b (Slate Grey)
- Accent: #0ea5e9 (Sky Blue)
- Success: #16a34a (Green)
- Warning: #ca8a04 (Yellow)
- Danger: #dc2626 (Red)

### Typography
- Font: Inter (sans-serif)
- Responsive sizing
- Clear hierarchy

## API Integration

The frontend communicates with the Django backend REST API:

- **Base URL**: Configured via `NEXT_PUBLIC_API_URL`
- **Authentication**: Session-based (cookies)
- **CORS**: Configured in Django settings

### API Endpoints Used
- `/api/users/login/` - Login
- `/api/users/logout/` - Logout
- `/api/users/profiles/me/` - Current user profile
- `/api/appraisals/` - Appraisal list
- `/api/appraisals/{id}/` - Appraisal details
- `/api/appraisals/{id}/ratings/` - Appraisal ratings
- `/api/appraisals/{id}/ratings/bulk/` - Bulk update ratings
- `/api/appraisals/{id}/submit_self_assessment/` - Submit self-assessment
- `/api/appraisals/{id}/submit_supervisor_assessment/` - Submit supervisor assessment
- `/api/appraisals/{id}/return_for_revision/` - Return for revision
- `/api/appraisals/dashboard_stats/` - Director dashboard statistics
- `/api/appraisals/supervisor_workload/` - Supervisor workload

## Security Features

- CSRF protection (handled by Django)
- Role-based access control on all routes
- Secure session management
- Input validation on forms
- XSS protection via React's built-in escaping

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### CORS Errors
Ensure Django CORS settings include `http://localhost:3000` in `CORS_ALLOWED_ORIGINS`.

### Authentication Issues
1. Verify Django backend is running
2. Check browser console for errors
3. Ensure session cookies are being set
4. Verify API URL in `.env.local`

### Build Errors
1. Clear Next.js cache: `rm -rf .next`
2. Reinstall dependencies: `rm -rf node_modules && npm install`
3. Check TypeScript errors: `npm run lint`

## Deployment

### Vercel (Recommended)
1. Connect repository to Vercel
2. Configure environment variables
3. Deploy automatically on push

### Docker
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

### Environment Variables for Production
```env
NEXT_PUBLIC_API_URL=https://your-api-domain.com/api
NODE_ENV=production
```

## License

Copyright © 2026 Don Bosco Tech Africa. All rights reserved.

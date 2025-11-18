# Smart Attendance System - Frontend

A production-ready biometric attendance system using face recognition technology. Built with React, TypeScript, and modern web technologies.

## 🎯 Features

- **JWT Authentication** - Secure login with role-based access control (Admin/Professor/Viewer)
- **Dashboard** - Real-time analytics with attendance trends and metrics
- **Student Management** - Complete CRUD operations with bulk CSV upload
- **3-Step Enrollment Wizard** - Info → Consent → Photo Capture workflow
- **Attendance Kiosk** - Full-screen biometric marking with live camera detection
- **Session Management** - Create, schedule, and manage class sessions
- **Reports & Analytics** - Comprehensive charts and Excel export
- **Responsive Design** - Mobile, tablet, and desktop optimized
- **Accessibility** - WCAG AA compliant with keyboard navigation

## 🚀 Tech Stack

- **Framework**: React 18 + TypeScript + Vite
- **State Management**: Zustand
- **Styling**: TailwindCSS + shadcn/ui
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Camera**: Native getUserMedia API
- **Forms**: React Hook Form + Zod validation
- **Routing**: React Router v6

## 📦 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd smart-attendance-frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your API URL
```

4. Start development server:
```bash
npm run dev
```

## 🛠️ Available Scripts

```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run preview      # Preview production build
npm run lint         # Run ESLint
npm run format       # Format with Prettier
npm test            # Run tests
npm run e2e         # Run Playwright E2E tests
```

## 🔌 API Integration

The frontend expects the following backend endpoints:

### Authentication
- `POST /api/auth/login` - Login with email/password
- `POST /api/auth/logout` - Logout user
- `POST /api/auth/refresh` - Refresh JWT token

### Students
- `GET /api/students` - List all students (with pagination/filters)
- `GET /api/students/:id` - Get student details
- `POST /api/students` - Create student (multipart/form-data)
- `PUT /api/students/:id` - Update student
- `DELETE /api/students/:id` - Delete student
- `POST /api/students/bulk` - Bulk upload CSV

### Sessions
- `GET /api/sessions` - List sessions
- `GET /api/sessions/:id` - Get session details
- `POST /api/sessions` - Create session
- `PUT /api/sessions/:id` - Update session
- `POST /api/sessions/:id/cancel` - Cancel session

### Attendance
- `POST /api/attendance/mark` - Mark attendance (with image)
- `GET /api/attendance/session/:id` - Get session attendance
- `POST /api/attendance/manual` - Manual correction

### Reports
- `GET /api/reports/dashboard` - Dashboard statistics
- `GET /api/reports/session-wise` - Session-wise report
- `GET /api/reports/student-wise` - Student-wise report
- `GET /api/reports/defaulters` - List defaulters (<75%)
- `POST /api/export/excel` - Export to Excel

## 📁 Project Structure

```
src/
├── components/          # Reusable components
│   ├── ui/             # shadcn/ui components
│   ├── Layout.tsx      # App shell with sidebar
│   └── ProtectedRoute.tsx
├── pages/              # Route pages
│   ├── Login.tsx
│   ├── Dashboard.tsx
│   ├── Students.tsx
│   ├── AddStudent.tsx
│   ├── Sessions.tsx
│   ├── Kiosk.tsx
│   └── Reports.tsx
├── hooks/              # Custom hooks
│   └── useCamera.ts    # Camera access & photo capture
├── store/              # Zustand stores
│   └── authStore.ts    # Authentication state
├── lib/                # Utilities
│   ├── api.ts          # API client & endpoints
│   └── utils.ts
├── types/              # TypeScript types
│   └── index.ts
└── index.css           # Design system tokens

```

## 🎨 Design System

The app uses a semantic design system defined in `src/index.css`:

- **Primary**: Professional blue for main actions
- **Secondary**: Green for success states
- **Success**: Attendance confirmation
- **Warning**: Alerts and low confidence
- **Destructive**: Errors and deletions

All colors use HSL tokens for consistent theming across light/dark modes.

## 📸 Photo Capture

The system captures and compresses photos:

1. **Native camera access** via `getUserMedia`
2. **Canvas-based capture** for high-quality stills
3. **Auto-compression** to <200KB per image
4. **Quality detection** (face size, blur check)
5. **Multiple angles** (minimum 3, recommended 5)

## 🔒 Security Features

- JWT token storage with auto-refresh
- CSRF protection
- Input validation with Zod schemas
- Secure image upload (multipart/form-data)
- Role-based access control
- Automatic logout on 401

## 🌐 Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Camera access requires HTTPS (except localhost)

## 🚧 Known Limitations

- Camera permission must be granted manually
- Photos processed client-side (no server-side face detection yet)
- Offline mode requires service worker setup
- Large CSV uploads may timeout (recommend <1000 rows)

## 📱 Kiosk Mode

Full-screen attendance marking:

1. Select active session
2. Enter fullscreen
3. Automatic face detection every 2 seconds
4. Visual feedback with confidence meter
5. Debouncing to prevent duplicate marks
6. ESC to exit

## 🧪 Testing

### Unit Tests (Jest + RTL)
```bash
npm test
```

### E2E Tests (Playwright)
```bash
npm run e2e
```

Mock camera input for testing:
```typescript
navigator.mediaDevices.getUserMedia = jest.fn().mockResolvedValue(mockStream);
```

## 📦 Building for Production

```bash
npm run build
```

Output in `dist/` directory. Serve with any static host:

- **Vercel**: `vercel --prod`
- **Netlify**: `netlify deploy --prod`
- **Docker**: See included Dockerfile

## 🐳 Docker Deployment

```bash
docker build -t smart-attendance-frontend .
docker run -p 8080:80 smart-attendance-frontend
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file

## 🆘 Support

For issues and questions:
- Open a GitHub issue
- Check the [troubleshooting guide](./docs/TROUBLESHOOTING.md)
- Review API contract in `/docs/API.md`

## 🎯 Roadmap

- [ ] PWA support with offline caching
- [ ] WebSocket real-time updates
- [ ] Advanced analytics dashboard
- [ ] Mobile app (React Native)
- [ ] Multi-language support
- [ ] LMS integration (Moodle/Canvas)

---

Built with ❤️ for modern education

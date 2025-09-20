# AI-Powered LeetCode Platform

A complete full-stack AI-powered coding platform with database persistence, real-time progress tracking, and interactive features. Built with Next.js 14, FastAPI, and SQLite.

## 🚀 Features

### Backend (FastAPI + SQLite)
- **Persistent Database**: SQLite database with proper schema for users, problems, submissions, and AI interactions
- **User Management**: User registration, authentication, and statistics tracking
- **Problem Management**: CRUD operations for coding problems with test cases
- **Code Submission**: Simulated judging with deterministic results
- **AI Integration**: OpenAI GPT-3.5-turbo with fallback responses
- **Progress Tracking**: Real-time statistics, success rates, and mastery levels
- **CORS Support**: Proper cross-origin resource sharing

### Frontend (Next.js 14 + React 18)
- **Interactive Dashboard**: Real-time progress tracking with animated charts
- **Advanced Code Editor**: Monaco editor with syntax highlighting and multiple languages
- **AI-Powered Assistance**: Context-aware hints, debugging help, and explanations
- **Smart UI Components**: Loading states, toast notifications, and smooth animations
- **Responsive Design**: Mobile-first approach with dark/light mode
- **Real-time Updates**: Live progress tracking and submission results
- **Enhanced UX**: Copy code, reset functionality, and interactive feedback

## 🛠 Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: SQLite (lightweight, no setup required)
- **AI Integration**: OpenAI GPT-3.5-turbo
- **Authentication**: Token-based auth
- **CORS**: Cross-origin resource sharing

### Frontend
- **Framework**: Next.js 14 (App Router)
- **UI Library**: React 18
- **Styling**: TailwindCSS
- **Components**: ShadCN UI
- **HTTP Client**: Axios
- **Charts**: Recharts
- **Code Editor**: Monaco Editor
- **Icons**: Lucide React
- **Animations**: CSS transitions and loading states

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup
1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the backend server:**
   ```bash
   python main.py
   ```
   Backend will run on `http://localhost:8000`

### Frontend Setup
1. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

2. **Start the frontend development server:**
   ```bash
   npm run dev
   ```
   Frontend will run on `http://localhost:3000`

3. **Open your browser:**
   Navigate to [http://localhost:3000](http://localhost:3000)

## Environment Setup

Create a `.env.local` file in the root directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Project Structure

```
├── app/                    # Next.js App Router pages
│   ├── dashboard/         # Dashboard page
│   ├── login/            # Login page
│   ├── problems/         # Problems listing and detail pages
│   ├── globals.css       # Global styles
│   └── layout.tsx        # Root layout
├── components/           # Reusable components
│   ├── ui/              # ShadCN UI components
│   ├── Navbar.tsx       # Navigation component
│   ├── Editor.tsx       # Monaco code editor
│   ├── ProblemCard.tsx  # Problem display card
│   ├── AIResponse.tsx   # AI response display
│   └── Chart.tsx        # Mastery chart component
├── lib/                 # Utility functions
│   ├── api.ts          # API client with Axios
│   └── utils.ts        # Utility functions
└── public/             # Static assets
```

## API Integration

The frontend integrates with the FastAPI backend through:

- **Authentication**: `/auth/login` endpoint
- **Problems**: `/problems` and `/problems/{id}` endpoints
- **Submissions**: `/submissions` endpoint
- **AI Assistance**: `/ai/hint` endpoint

## Key Features

### Authentication
- Simple email/password login
- Token stored in localStorage
- Automatic redirect to login if not authenticated

### Problem Solving
- Browse problems with search and difficulty filtering
- Monaco editor with syntax highlighting
- Multiple programming language support
- Real-time code editing

### AI Assistance
- **Hint Mode**: Get subtle hints for problem solving
- **Debug Mode**: Identify common issues and debug steps
- **Explain Mode**: Get detailed solution explanations

### Dashboard
- Topic mastery visualization with bar charts
- Recent submission history
- Quick stats and progress tracking

## Development

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

### Code Style

- TypeScript for type safety
- TailwindCSS for styling
- ShadCN UI for consistent components
- ESLint for code quality

## Deployment

The application can be deployed to any platform that supports Next.js:

- **Vercel** (recommended)
- **Netlify**
- **AWS Amplify**
- **Docker**

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - see LICENSE file for details
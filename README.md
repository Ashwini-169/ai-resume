# Dynamic AI Resume Builder with Upskilling Roadmap

An AI-powered resume builder that analyzes job descriptions, tailors resumes automatically, calculates ATS scores, and provides upskilling recommendations with learning paths.

## 🚀 Features

### Core Functionality
- **AI-Powered Resume Analysis**: Upload and parse existing resumes or build from scratch
- **Job Description Intelligence**: Extract skills and requirements from job postings
- **Dynamic Resume Tailoring**: AI-generated resumes optimized for specific positions
- **ATS Scoring**: Comprehensive ATS optimization with actionable suggestions
- **Skill Gap Analysis**: Identify missing skills and get improvement recommendations
- **Learning Path Generation**: Personalized upskilling roadmaps with course recommendations

### Technical Features
- **Drag-and-Drop Resume Builder**: Intuitive visual resume creation
- **Real-time Preview**: See changes instantly as you build
- **PDF Export**: Download professional PDF resumes
- **Version Control**: Never overwrite your master resume
- **Progress Tracking**: Monitor learning progress and skill development

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend (React + Tailwind)                   │
│  • Resume Builder Interface • Dashboard • Learning Path UI      │
└────────────┬────────────────────────────────────────────────────┘
             │ REST API
             ▼
┌─────────────────────────────────────────────────────────────────┐
│              Backend API Server (FastAPI + Python)              │
│  • Resume Processing • JD Analysis • ATS Scoring • Gap Analysis  │
└────────────┬────────────────────────────────────────────────────┘
             │
             ├─► PostgreSQL Database
             ├─► Redis (Caching)
             ├─► LLM Services (Gemini/OpenAI/Claude)
             └─► Upskilling Engine (Flask)
```

## 📋 Tech Stack

### Frontend
- **React 18** - Modern UI with hooks and context
- **Tailwind CSS** - Utility-first styling framework
- **React Beautiful DND** - Drag-and-drop functionality
- **React Router** - Client-side routing
- **Axios** - HTTP client with interceptors
- **React Hook Form** - Form management
- **jsPDF** - PDF generation

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Robust relational database
- **SQLAlchemy** - ORM with async support
- **Pydantic** - Data validation
- **Redis** - Caching and session management
- **Pyresparser** - Resume parsing
- **spaCy/NLTK** - NLP for job analysis

### Upskilling Engine
- **Flask** - Lightweight web framework
- **Pandas** - Data processing
- **BeautifulSoup** - Web scraping
- **CSV/JSON** - Course data management

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Reverse proxy (production)
- **GitHub Actions** - CI/CD (future)

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.9+ (for local development)

### Using Docker Compose (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd airesume
```

2. **Start all services**
```bash
docker-compose up -d
```

3. **Access the applications**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Upskilling Service: http://localhost:5001

### Local Development

1. **Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

2. **Upskilling Service**
```bash
cd upskilling
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

3. **Frontend**
```bash
cd frontend
npm install
npm start
```

## 📊 Database Setup

The application uses PostgreSQL with automatic schema creation. Sample data is included for development.

### Database Schema
- **users** - User accounts and authentication
- **master_resumes** - Original resumes (never modified)
- **tailored_resumes** - AI-generated customized resumes
- **job_descriptions** - Analyzed job postings
- **courses** - Learning resource catalog
- **learning_progress** - User skill development tracking

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```bash
DATABASE_URL=postgresql://postgres:password@localhost:5432/airesume
SECRET_KEY=your-secret-key-here
GEMINI_API_KEY=your-gemini-api-key
OPENAI_API_KEY=your-openai-api-key
REDIS_URL=redis://localhost:6379
```

#### Frontend (.env)
```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_UPSKILLING_URL=http://localhost:5001
```

#### Upskilling (.env)
```bash
SECRET_KEY=your-secret-key-here
COURSERA_API_KEY=your-coursera-api-key
```

## 📚 API Documentation

### Main API Endpoints

#### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration

#### Resume Management
- `POST /api/resume/upload` - Upload and parse resume
- `GET /api/resume/master/{user_id}` - Get master resume
- `POST /api/tailor/generate` - Generate tailored resume

#### Job Analysis
- `POST /api/jd/analyze` - Analyze job description
- `GET /api/gap/analysis` - Skill gap analysis

#### ATS Scoring
- `GET /api/ats/score` - Calculate ATS score
- `GET /api/ats/suggestions` - Get optimization suggestions

### Upskilling API Endpoints

#### Courses
- `GET /api/courses/search?skill={skill}` - Search courses
- `POST /api/courses/recommend` - Get recommendations

#### Learning Paths
- `POST /api/learning-path/generate` - Generate learning path
- `PUT /api/learning-path/progress/{user_id}` - Update progress

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

### Integration Tests
```bash
# End-to-end testing setup coming soon
```

## 📈 Project Status

### ✅ Completed Features
- [x] Backend API with FastAPI
- [x] Database schema and models
- [x] Resume parsing and storage
- [x] Job description analysis
- [x] Skill gap analysis
- [x] ATS scoring algorithm
- [x] Upskilling service with course data
- [x] React frontend with routing
- [x] Authentication system
- [x] Docker containerization
- [x] Database schema and seed data

### 🚧 In Progress
- [ ] Drag-and-drop resume builder UI
- [ ] Real-time resume preview
- [ ] PDF generation and export
- [ ] Learning path visualization
- [ ] Course recommendation UI
- [ ] ATS score visualization

### 📋 Planned Features
- [ ] Multi-language support
- [ ] Resume templates gallery
- [ ] Advanced analytics dashboard
- [ ] Team collaboration features
- [ ] Integration with LinkedIn/Looker
- [ ] Mobile responsive design
- [ ] Email notifications
- [ ] Subscription management

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT API
- Google for Gemini API
- React Community for excellent libraries
- FastAPI team for the amazing framework
- All contributors and testers

## 📞 Support

For support and questions:
- Create an issue in the repository
- Email: support@airesume.com
- Documentation: [docs folder](./docs/)

---

**Built with ❤️ for job seekers and career developers**
"# Terminal 1 - Backend
cd "d:\ASHWINI\project\resume ai\airesume\backend"
.\.venv-py312\Scripts\Activate.ps1
python -m uvicorn app:app --host 127.0.0.1 --port 8080 --reload

# Terminal 2 - Frontend
cd "d:\ASHWINI\project\resume ai\airesume\frontend"
npm start"
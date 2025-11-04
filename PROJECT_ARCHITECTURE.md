# Dynamic AI Resume Builder - Project Architecture
## Team Collaboration Guide (2-3 Developers)

**Version**: 2.0  
**Date**: November 4, 2025  
**Status**: Production Ready Architecture

---

## 🎯 Project Vision

**"Smart AI-Powered Resume Builder with Dynamic Job Matching & Skill Recommendations"**

Build a resume once, tailor it automatically for any job, learn what skills you need, and improve your ATS score—all powered by AI.

---

## 👥 Team Structure (2-3 People)

### **Developer 1: Backend & AI Engineer** 🧠
**Focus**: Core AI features, resume parsing, skill extraction
- Resume parser & builder
- JD analysis & matching
- ATS scoring algorithm
- LLM integration (Gemini)
- Database design & APIs

### **Developer 2: Frontend & UX Engineer** 🎨
**Focus**: User interface, drag-drop builder, dashboard
- Drag-drop resume builder
- Dashboard & analytics
- Job description input
- Resume preview & export
- User authentication UI

### **Developer 3 (Optional): Full Stack & Integration** 🔗
**Focus**: Course recommendations, market trends, integrations
- Course recommendation system
- Market trend analysis
- Third-party API integrations
- Testing & deployment
- Documentation

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       USER INTERFACE                         │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐   │
│  │ Resume Builder│  │  Job Matcher  │  │ Learning Path │   │
│  │  (Drag-Drop)  │  │  (AI-Powered) │  │ (Recommended) │   │
│  └───────────────┘  └───────────────┘  └───────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      BACKEND SERVICES                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Resume Parser│  │  JD Analyzer │  │ Skill Matcher│      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  ATS Scorer  │  │ LLM Tailor   │  │Course Suggest│      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                     DATA LAYER                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Database   │  │  File Storage│  │  AI Models   │      │
│  │ (PostgreSQL) │  │   (S3/Local) │  │   (Gemini)   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Three Core Workflows

### **WORK 1: AI Resume Builder for Students** 📝
**For**: Students with NO resume or POOR resume
**Goal**: Create professional ATS-friendly resume with AI assistance

**Features**:
1. **Blank Resume Creation**
   - Drag-drop section builder
   - AI-powered content suggestions
   - Pre-built templates (ATS-optimized)
   - Section types: Contact, Summary, Education, Experience, Projects, Skills

2. **Resume Improvement**
   - Upload existing resume (PDF/DOCX)
   - AI analyzes and scores (0-100)
   - Suggests improvements:
     - Better bullet points (STAR format)
     - Stronger action verbs
     - Quantified achievements
     - ATS-friendly formatting

3. **Master Resume Storage**
   - Save as "Master Resume" (never modified)
   - All future versions based on master
   - Easy editing and updates

**AI Components**:
- Content generation (Gemini LLM)
- Grammar checking
- Bullet point optimization
- ATS format validation

---

### **WORK 2: Dynamic Job-Specific Resume Generator** 🎯
**For**: Tailoring master resume for specific job applications
**Goal**: Generate perfect resume for each job WITHOUT changing master

**Features**:
1. **Job Description Input**
   - Paste JD or upload file
   - AI extracts: required skills, experience, keywords
   - Identifies must-have vs nice-to-have skills

2. **Skill Gap Analysis**
   - Compares your skills vs JD requirements
   - Shows: ✅ Matching, ⚠️ Partial, ❌ Missing
   - Prioritizes critical gaps
   - Calculates match percentage

3. **Dynamic Resume Generation**
   - Reorders sections to match JD priorities
   - Rewrites bullets with JD keywords (naturally)
   - Highlights relevant experience/projects
   - Maintains ATS-friendly format
   - **NEVER modifies master resume**

4. **ATS Score & Suggestions**
   - Scores tailored resume (0-100)
   - Breakdown: Skills (40%), Experience (30%), Format (30%)
   - Specific suggestions:
     - "Add keyword: React.js (mentioned 3x in JD)"
     - "Rewrite Project 2 to emphasize AWS experience"
     - "Move Python skills to top of list"

**AI Components**:
- NLP skill extraction (spaCy + Gemini)
- Semantic matching (embeddings)
- Content rewriting (LLM with context)
- Keyword optimization

---

### **WORK 3: Learning Path & Skill Recommendations** 📚
**For**: Career growth and skill development
**Goal**: Suggest courses/skills based on goals, gaps, and market trends

**Features**:
1. **Skill Gap → Learning Path**
   - Based on gap analysis from Work 2
   - Prioritizes missing skills from target jobs
   - Creates personalized learning roadmap

2. **Course Recommendations**
   - Free courses (Coursera, edX, YouTube)
   - Paid courses (Udemy, Pluralsight)
   - Certifications (AWS, Google, etc.)
   - Time estimates and difficulty levels

3. **Market Trend Analysis**
   - Hot skills in demand (based on real job data)
   - Emerging technologies
   - Salary impact of skills
   - Job market insights

4. **Interest-Based Suggestions**
   - Student chooses career path (e.g., "Full Stack Developer")
   - AI suggests complete learning track
   - Combines interest + market trends + current skills

**Data Sources**:
- Job boards (LinkedIn, Indeed APIs)
- Course platforms (Coursera, Udemy APIs)
- GitHub trending projects
- Stack Overflow trends

---

## 📂 Database Schema

```sql
-- Users Table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Master Resumes (ONE per user - never modified)
CREATE TABLE master_resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(50),
    summary TEXT,
    content JSONB NOT NULL, -- Full structured resume data
    ats_score INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id) -- One master resume per user
);

-- Resume Sections (for drag-drop builder)
CREATE TABLE resume_sections (
    id SERIAL PRIMARY KEY,
    master_resume_id INTEGER REFERENCES master_resumes(id) ON DELETE CASCADE,
    section_type VARCHAR(50), -- 'education', 'experience', 'project', 'skill'
    title VARCHAR(255),
    content JSONB,
    display_order INTEGER,
    is_visible BOOLEAN DEFAULT TRUE
);

-- Job Descriptions
CREATE TABLE job_descriptions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    company_name VARCHAR(255),
    job_title VARCHAR(255),
    jd_text TEXT,
    required_skills JSONB, -- ['Python', 'React', 'AWS']
    preferred_skills JSONB,
    experience_level VARCHAR(50), -- 'junior', 'mid', 'senior'
    extracted_keywords JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tailored Resumes (MANY per user - generated from master)
CREATE TABLE tailored_resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    master_resume_id INTEGER REFERENCES master_resumes(id) ON DELETE CASCADE,
    jd_id INTEGER REFERENCES job_descriptions(id) ON DELETE CASCADE,
    content JSONB NOT NULL, -- Tailored version
    ats_score INTEGER,
    match_percentage DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(master_resume_id, jd_id) -- One tailored version per JD
);

-- Skill Gap Analysis
CREATE TABLE skill_gaps (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    jd_id INTEGER REFERENCES job_descriptions(id) ON DELETE CASCADE,
    matching_skills JSONB, -- Skills user has
    missing_skills JSONB, -- Skills user needs
    partial_skills JSONB, -- Skills partially matching
    priority_gaps JSONB, -- Prioritized learning list
    created_at TIMESTAMP DEFAULT NOW()
);

-- Learning Paths
CREATE TABLE learning_paths (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    skill_gap_id INTEGER REFERENCES skill_gaps(id) ON DELETE SET NULL,
    career_goal VARCHAR(255),
    recommended_courses JSONB, -- [{course_name, url, duration, platform}]
    priority_skills JSONB,
    market_trends JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Course Catalog (pre-populated)
CREATE TABLE courses (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255),
    platform VARCHAR(100), -- 'Coursera', 'Udemy', etc.
    url TEXT,
    skills_taught JSONB,
    duration_hours INTEGER,
    difficulty VARCHAR(50), -- 'beginner', 'intermediate', 'advanced'
    rating DECIMAL(3,2),
    is_free BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Market Trends (updated weekly)
CREATE TABLE market_trends (
    id SERIAL PRIMARY KEY,
    skill_name VARCHAR(255),
    demand_score INTEGER, -- 1-100
    growth_rate DECIMAL(5,2), -- Percentage growth
    avg_salary DECIMAL(10,2),
    job_postings_count INTEGER,
    trend_direction VARCHAR(20), -- 'rising', 'stable', 'declining'
    updated_at TIMESTAMP DEFAULT NOW()
);
```

---

## 🔌 API Endpoints

### **Authentication**
```
POST   /api/auth/register          - Register new user
POST   /api/auth/login             - Login user
GET    /api/auth/me                - Get current user
POST   /api/auth/logout            - Logout user
```

### **WORK 1: Resume Builder**
```
POST   /api/resume/create          - Create new master resume (blank or AI-generated)
GET    /api/resume/master          - Get user's master resume
PUT    /api/resume/master          - Update master resume
POST   /api/resume/upload          - Upload existing resume to parse
POST   /api/resume/analyze         - Analyze & score resume
POST   /api/resume/improve         - Get AI improvement suggestions
GET    /api/resume/templates       - Get ATS-optimized templates
POST   /api/resume/section/add     - Add drag-drop section
PUT    /api/resume/section/{id}    - Update section
DELETE /api/resume/section/{id}    - Delete section
POST   /api/resume/section/reorder - Reorder sections
```

### **WORK 2: Job Matching & Tailoring**
```
POST   /api/jd/create              - Create/parse job description
GET    /api/jd/list                - List user's saved JDs
GET    /api/jd/{id}                - Get specific JD
POST   /api/jd/analyze             - Analyze JD for skills/keywords
POST   /api/gap/analyze            - Compare resume vs JD (gap analysis)
GET    /api/gap/{id}               - Get gap analysis result
POST   /api/tailor/generate        - Generate tailored resume from master
GET    /api/tailor/list            - List all tailored resumes
GET    /api/tailor/{id}            - Get specific tailored resume
GET    /api/tailor/{id}/download   - Download as PDF/DOCX
POST   /api/ats/score              - Calculate ATS score
GET    /api/ats/suggestions        - Get improvement suggestions
```

### **WORK 3: Learning & Skills**
```
POST   /api/learning/path          - Generate learning path from gaps
GET    /api/learning/path/{id}     - Get learning path
POST   /api/learning/courses       - Get course recommendations
GET    /api/courses/search         - Search courses by skill
GET    /api/trends/skills          - Get trending skills
GET    /api/trends/jobs            - Get job market insights
POST   /api/interests/analyze      - Analyze career interests
GET    /api/interests/suggestions  - Get career path suggestions
```

---

## 🛠️ Tech Stack

### **Backend** (Developer 1)
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL (or SQLite for dev)
- **ORM**: SQLAlchemy
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **File Processing**: 
  - PyPDF2 (PDF parsing)
  - python-docx (DOCX parsing)
- **NLP**: 
  - spaCy (skill extraction)
  - sentence-transformers (semantic matching)
- **LLM**: Google Gemini API
- **Task Queue**: Celery + Redis (for async processing)

### **Frontend** (Developer 2)
- **Framework**: React.js 18
- **State Management**: Zustand
- **Styling**: Tailwind CSS
- **Drag-Drop**: react-beautiful-dnd or dnd-kit
- **Forms**: react-hook-form
- **HTTP Client**: Axios
- **Routing**: React Router
- **PDF Generation**: jsPDF or react-pdf
- **Rich Text**: Draft.js or TipTap

### **Integration & DevOps** (Developer 3)
- **APIs**: 
  - Coursera API (courses)
  - LinkedIn API (job trends)
  - GitHub API (tech trends)
- **Storage**: AWS S3 or local filesystem
- **Caching**: Redis
- **Deployment**: Docker + Docker Compose
- **CI/CD**: GitHub Actions
- **Monitoring**: Sentry (error tracking)

---

## 📋 Development Phases

### **Phase 1: Core Infrastructure** (Week 1) 🏗️
**Developer 1**:
- ✅ Setup project structure
- ✅ Database schema implementation
- ✅ User authentication (register, login, JWT)
- ✅ File upload handling

**Developer 2**:
- ✅ React project setup
- ✅ Authentication UI (login, register)
- ✅ Dashboard layout
- ✅ Routing setup

**Developer 3**:
- ✅ Docker setup
- ✅ Environment configuration
- ✅ Database migrations

---

### **Phase 2: WORK 1 - Resume Builder** (Week 2-3) 📝
**Developer 1**:
- Resume parser (PDF/DOCX → JSON)
- Master resume CRUD operations
- AI content generation (Gemini)
- ATS scoring algorithm
- Resume improvement suggestions API

**Developer 2**:
- Drag-drop resume builder UI
- Section components (Education, Experience, etc.)
- Resume preview with real-time updates
- Template selection
- AI suggestion integration

**Developer 3**:
- Resume templates library
- PDF/DOCX export functionality
- Unit tests for parser
- API integration tests

---

### **Phase 3: WORK 2 - Job Matching** (Week 4-5) 🎯
**Developer 1**:
- JD parser and skill extraction
- Gap analysis algorithm
- Semantic skill matching
- Tailored resume generation (LLM)
- ATS score calculation

**Developer 2**:
- JD input form
- Gap analysis visualization
- Side-by-side comparison UI
- Tailored resume preview
- Download options

**Developer 3**:
- Skill taxonomy database
- Keyword optimization logic
- Testing gap analysis accuracy
- Performance optimization

---

### **Phase 4: WORK 3 - Learning Recommendations** (Week 6-7) 📚
**Developer 1**:
- Learning path generation
- Course recommendation algorithm
- Market trend data scraping
- Interest-based matching

**Developer 2**:
- Learning dashboard
- Course recommendation cards
- Skill progression tracker
- Career path visualizations

**Developer 3**:
- Course API integrations (Coursera, Udemy)
- Job market API (LinkedIn, Indeed)
- Trend analysis automation
- Data pipeline setup

---

### **Phase 5: Polish & Deployment** (Week 8) 🚀
**All Developers**:
- Bug fixes and testing
- UI/UX improvements
- Performance optimization
- Documentation
- Deployment to production
- User testing and feedback

---

## 🔧 Implementation Files Structure

```
airesume/
├── backend/
│   ├── app.py                      # Main FastAPI app
│   ├── config.py                   # Configuration
│   ├── requirements.txt            # Dependencies
│   │
│   ├── models/                     # Database models
│   │   ├── user.py
│   │   ├── resume.py
│   │   ├── job_description.py
│   │   ├── learning_path.py
│   │   └── course.py
│   │
│   ├── services/                   # Business logic
│   │   ├── resume_builder.py      # WORK 1: Resume creation
│   │   ├── resume_parser.py       # Parse PDF/DOCX
│   │   ├── jd_analyzer.py         # WORK 2: JD analysis
│   │   ├── skill_matcher.py       # Gap analysis
│   │   ├── resume_tailor.py       # Dynamic resume generation
│   │   ├── ats_scorer.py          # ATS scoring
│   │   ├── course_recommender.py  # WORK 3: Course suggestions
│   │   ├── trend_analyzer.py      # Market trends
│   │   └── llm_service.py         # Gemini integration
│   │
│   ├── api/                        # Route handlers
│   │   ├── auth.py
│   │   ├── resume.py              # WORK 1 endpoints
│   │   ├── jd.py                  # WORK 2 endpoints
│   │   ├── tailor.py              # WORK 2 endpoints
│   │   ├── learning.py            # WORK 3 endpoints
│   │   └── trends.py              # WORK 3 endpoints
│   │
│   ├── utils/
│   │   ├── security.py            # Password hashing, JWT
│   │   ├── file_handler.py        # File upload/download
│   │   └── validators.py          # Input validation
│   │
│   └── tests/                      # Unit & integration tests
│       ├── test_resume_builder.py
│       ├── test_jd_analyzer.py
│       └── test_recommender.py
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Auth/              # Login, Register
│   │   │   ├── Dashboard/         # Main dashboard
│   │   │   ├── ResumeBuilder/     # WORK 1: Drag-drop builder
│   │   │   ├── JobMatcher/        # WORK 2: JD input & matching
│   │   │   ├── LearningPath/      # WORK 3: Courses & skills
│   │   │   └── Profile/
│   │   │
│   │   ├── components/
│   │   │   ├── Resume/
│   │   │   │   ├── DragDropBuilder.jsx
│   │   │   │   ├── SectionEditor.jsx
│   │   │   │   ├── TemplateSelector.jsx
│   │   │   │   └── ResumePreview.jsx
│   │   │   ├── JobMatch/
│   │   │   │   ├── JDInput.jsx
│   │   │   │   ├── GapAnalysis.jsx
│   │   │   │   ├── SkillComparison.jsx
│   │   │   │   └── ATSScore.jsx
│   │   │   └── Learning/
│   │   │       ├── CourseCard.jsx
│   │   │       ├── LearningPathMap.jsx
│   │   │       └── TrendChart.jsx
│   │   │
│   │   ├── stores/
│   │   │   ├── authStore.js
│   │   │   ├── resumeStore.js
│   │   │   ├── jobStore.js
│   │   │   └── learningStore.js
│   │   │
│   │   └── utils/
│   │       ├── api.js
│   │       └── helpers.js
│   │
│   └── package.json
│
└── docs/
    ├── API_DOCUMENTATION.md
    ├── USER_GUIDE.md
    └── DEPLOYMENT.md
```

---

## 🎨 Key Features Detail

### **Drag-Drop Resume Builder** 🖱️
```javascript
// Features:
- Add/remove sections dynamically
- Reorder sections with drag-drop
- Edit inline with rich text editor
- Preview in real-time
- Save as master resume
- Multiple template styles
- ATS-friendly formatting
```

### **AI Content Generation** 🤖
```python
# Prompts for Gemini:
1. "Write a professional summary for a [role] with [X years] experience in [skills]"
2. "Improve this bullet point using STAR format: [bullet]"
3. "Rewrite this experience to include these keywords: [keywords]"
4. "Generate project descriptions for a [role] portfolio"
```

### **Skill Extraction** 🔍
```python
# Using spaCy + custom patterns:
- Technical skills: Python, React, AWS
- Tools: Git, Docker, Jenkins
- Soft skills: Leadership, Communication
- Certifications: AWS Certified, PMP
- Experience level indicators: "5+ years", "senior"
```

### **Gap Analysis Visualization** 📊
```javascript
// Dashboard showing:
✅ Matching (80%): Python, JavaScript, Git
⚠️ Partial (15%): AWS (you have EC2, need Lambda)
❌ Missing (5%): Kubernetes, Docker
```

---

## 🚀 Quick Start Commands

### **Backend Setup**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app:app --reload
```

### **Frontend Setup**
```bash
cd frontend
npm install
npm start
```

### **Full Stack with Docker**
```bash
docker-compose up --build
```

---

## 📊 Success Metrics

1. **Resume Quality**: ATS score improvement (avg 65 → 85+)
2. **Job Match**: 80%+ skill match for recommended jobs
3. **Learning Path**: 70%+ users complete first recommended course
4. **User Engagement**: 5+ tailored resumes per user
5. **Time Saved**: Create resume in <15 minutes vs 2+ hours

---

## 🎯 Next Steps

1. **Week 1**: Fix database, implement auth
2. **Week 2-3**: Build resume builder (WORK 1)
3. **Week 4-5**: Implement job matching (WORK 2)
4. **Week 6-7**: Add learning recommendations (WORK 3)
5. **Week 8**: Polish, test, deploy

---

**Questions? Need clarification on any component? Let's discuss in daily standups!**

**Happy Building! 🚀**

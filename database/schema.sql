-- Dynamic AI Resume Builder - Database Schema
-- PostgreSQL schema for the complete application

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for email lookups
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Function to automatically update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger to automatically update updated_at
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Master Resumes Table
CREATE TABLE IF NOT EXISTS master_resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    resume_data JSONB NOT NULL,
    pdf_path VARCHAR(500),
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for master_resumes
CREATE INDEX IF NOT EXISTS idx_master_resumes_user_id ON master_resumes(user_id);
CREATE INDEX IF NOT EXISTS idx_master_resumes_version ON master_resumes(user_id, version);

-- Trigger to automatically update updated_at for master_resumes
CREATE TRIGGER update_master_resumes_updated_at
    BEFORE UPDATE ON master_resumes
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Job Descriptions Table
CREATE TABLE IF NOT EXISTS job_descriptions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    location VARCHAR(255),
    jd_text TEXT NOT NULL,
    extracted_skills JSONB,
    experience_level VARCHAR(50),
    salary_range VARCHAR(100),
    job_type VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for job_descriptions
CREATE INDEX IF NOT EXISTS idx_job_descriptions_user_id ON job_descriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_job_descriptions_experience_level ON job_descriptions(experience_level);
CREATE INDEX IF NOT EXISTS idx_job_descriptions_created_at ON job_descriptions(created_at DESC);

-- GIN index for JSONB extracted_skills
CREATE INDEX IF NOT EXISTS idx_job_descriptions_skills_gin ON job_descriptions USING GIN(extracted_skills);

-- Tailored Resumes Table
CREATE TABLE IF NOT EXISTS tailored_resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    master_resume_id INTEGER REFERENCES master_resumes(id),
    jd_id INTEGER REFERENCES job_descriptions(id),
    tailored_data JSONB NOT NULL,
    pdf_path VARCHAR(500),
    ats_score DECIMAL(5,2),
    improvement_summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for tailored_resumes
CREATE INDEX IF NOT EXISTS idx_tailored_resumes_user_id ON tailored_resumes(user_id);
CREATE INDEX IF NOT EXISTS idx_tailored_resumes_master_id ON tailored_resumes(master_resume_id);
CREATE INDEX IF NOT EXISTS idx_tailored_resumes_jd_id ON tailored_resumes(jd_id);
CREATE INDEX IF NOT EXISTS idx_tailored_resumes_ats_score ON tailored_resumes(ats_score);

-- Courses Table
CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    skill VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    platform VARCHAR(100) NOT NULL,
    url VARCHAR(500) NOT NULL,
    rating DECIMAL(3,2),
    duration VARCHAR(100),
    level VARCHAR(50),
    price DECIMAL(10,2),
    description TEXT,
    instructor VARCHAR(255),
    language VARCHAR(50) DEFAULT 'English',
    last_verified TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for courses
CREATE INDEX IF NOT EXISTS idx_courses_skill ON courses(skill);
CREATE INDEX IF NOT EXISTS idx_courses_platform ON courses(platform);
CREATE INDEX IF NOT EXISTS idx_courses_rating ON courses(rating DESC);
CREATE INDEX IF NOT EXISTS idx_courses_level ON courses(level);

-- Learning Progress Table
CREATE TABLE IF NOT EXISTS learning_progress (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    skill VARCHAR(100) NOT NULL,
    course_id INTEGER REFERENCES courses(id),
    status VARCHAR(50) DEFAULT 'planned',
    progress_percentage INTEGER DEFAULT 0,
    notes TEXT,
    target_completion_date TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, skill)
);

-- Create indexes for learning_progress
CREATE INDEX IF NOT EXISTS idx_learning_progress_user_id ON learning_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_learning_progress_skill ON learning_progress(skill);
CREATE INDEX IF NOT EXISTS idx_learning_progress_status ON learning_progress(status);

-- Trigger to automatically update updated_at for learning_progress
CREATE TRIGGER update_learning_progress_updated_at
    BEFORE UPDATE ON learning_progress
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ATS Analysis Cache Table (optional for performance)
CREATE TABLE IF NOT EXISTS ats_analysis_cache (
    id SERIAL PRIMARY KEY,
    resume_type VARCHAR(20) NOT NULL, -- 'master' or 'tailored'
    resume_id INTEGER NOT NULL,
    jd_id INTEGER REFERENCES job_descriptions(id),
    ats_score DECIMAL(5,2),
    analysis_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    UNIQUE(resume_type, resume_id, jd_id)
);

-- Create indexes for ats_analysis_cache
CREATE INDEX IF NOT EXISTS idx_ats_cache_resume ON ats_analysis_cache(resume_type, resume_id);
CREATE INDEX IF NOT EXISTS idx_ats_cache_jd ON ats_analysis_cache(jd_id);
CREATE INDEX IF NOT EXISTS idx_ats_cache_expires ON ats_analysis_cache(expires_at);

-- User Sessions Table (for authentication management)
CREATE TABLE IF NOT EXISTS user_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    refresh_token VARCHAR(255) UNIQUE,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_used_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    ip_address INET,
    user_agent TEXT
);

-- Create indexes for user_sessions
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_token ON user_sessions(session_token);
CREATE INDEX IF NOT EXISTS idx_user_sessions_expires ON user_sessions(expires_at);

-- Audit Log Table (for tracking important actions)
CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id INTEGER,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for audit_log
CREATE INDEX IF NOT EXISTS idx_audit_log_user_id ON audit_log(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_action ON audit_log(action);
CREATE INDEX IF NOT EXISTS idx_audit_log_resource ON audit_log(resource_type, resource_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_created_at ON audit_log(created_at DESC);

-- Function to clean up expired sessions
CREATE OR REPLACE FUNCTION cleanup_expired_sessions()
RETURNS void AS $$
BEGIN
    DELETE FROM user_sessions WHERE expires_at < CURRENT_TIMESTAMP;
END;
$$ LANGUAGE plpgsql;

-- Function to clean up expired ATS cache
CREATE OR REPLACE FUNCTION cleanup_ats_cache()
RETURNS void AS $$
BEGIN
    DELETE FROM ats_analysis_cache WHERE expires_at < CURRENT_TIMESTAMP;
END;
$$ LANGUAGE plpgsql;

-- Create views for common queries

-- View for user's resume summary
CREATE OR REPLACE VIEW user_resume_summary AS
SELECT
    u.id as user_id,
    u.name,
    u.email,
    COUNT(DISTINCT mr.id) as master_resume_count,
    COUNT(DISTINCT tr.id) as tailored_resume_count,
    MAX(tr.created_at) as last_tailored_at,
    MAX(tr.ats_score) as best_ats_score
FROM users u
LEFT JOIN master_resumes mr ON u.id = mr.user_id
LEFT JOIN tailored_resumes tr ON u.id = tr.user_id
GROUP BY u.id, u.name, u.email;

-- View for skill gap analysis summary
CREATE OR REPLACE VIEW skill_gap_summary AS
SELECT
    u.id as user_id,
    u.name,
    COUNT(DISTINCT jd.id) as jobs_analyzed,
    AVG(tr.ats_score) as average_ats_score,
    COUNT(DISTINCT lp.skill) as skills_learning
FROM users u
LEFT JOIN job_descriptions jd ON u.id = jd.user_id
LEFT JOIN tailored_resumes tr ON u.id = tr.user_id AND tr.jd_id = jd.id
LEFT JOIN learning_progress lp ON u.id = lp.user_id AND lp.status IN ('in_progress', 'completed')
GROUP BY u.id, u.name;

COMMIT;
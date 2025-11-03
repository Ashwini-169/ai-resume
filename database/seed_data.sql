-- Dynamic AI Resume Builder - Seed Data
-- Initial data for development and testing

-- Insert sample users (passwords are hashed, these are examples)
INSERT INTO users (name, email, password_hash) VALUES
('John Doe', 'john.doe@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj8hsqG6sG9K'), -- password: password123
('Jane Smith', 'jane.smith@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj8hsqG6sG9K'), -- password: password123
('Alex Johnson', 'alex.johnson@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj8hsqG6sG9K')  -- password: password123
ON CONFLICT (email) DO NOTHING;

-- Insert sample courses (additional data beyond the CSV)
INSERT INTO courses (skill, title, platform, url, rating, duration, level, price, description, instructor, language) VALUES
('python', 'Advanced Python Programming', 'Coursera', 'https://www.coursera.org/learn/advanced-python', 4.7, '6 weeks', 'advanced', 0, 'Master advanced Python concepts including decorators, generators, and metaclasses', 'Dr. John Miller', 'English'),
('javascript', 'Modern JavaScript ES6+', 'Udemy', 'https://www.udemy.com/course/modern-javascript', 4.8, '15 hours', 'intermediate', 19.99, 'Learn modern JavaScript features including ES6+, async programming, and more', 'Sarah Wilson', 'English'),
('react', 'React Hooks Masterclass', 'YouTube', 'https://www.youtube.com/playlist?list=PLC3y8-rFHvwhe6H7gs6q_gE2YqFgTmF5q', 4.9, '8 hours', 'intermediate', 0, 'Complete guide to React Hooks with real-world projects', 'Web Dev Simplified', 'English'),
('node.js', 'Node.js Microservices', 'LinkedIn Learning', 'https://www.linkedin.com/learning/nodejs-microservices', 4.6, '4 hours', 'advanced', 29.99, 'Build scalable microservices with Node.js and Docker', 'Tracy Lee', 'English'),
('aws', 'AWS Certified Solutions Architect Professional', 'Udemy', 'https://www.udemy.com/course/aws-csa-professional', 4.7, '40 hours', 'advanced', 89.99, 'Prepare for AWS CSA Professional certification', 'Stephane Maarek', 'English'),
('docker', 'Docker Deep Dive', 'Pluralsight', 'https://www.pluralsight.com/courses/docker-deep-dive', 4.8, '6 hours', 'intermediate', 49.99, 'Comprehensive Docker coverage from basics to advanced', 'Nigel Poulton', 'English'),
('sql', 'SQL for Data Analysis', 'Mode Analytics', 'https://mode.com/sql-tutorial/', 4.7, '10 hours', 'beginner', 0, 'Learn SQL for data analysis with real-world examples', 'Mode Analytics', 'English'),
('mongodb', 'MongoDB University Courses', 'MongoDB University', 'https://university.mongodb.com/', 4.8, 'various', 'beginner', 0, 'Free MongoDB courses from basic to advanced', 'MongoDB Inc', 'English')
ON CONFLICT DO NOTHING;

-- Insert sample learning progress
INSERT INTO learning_progress (user_id, skill, course_id, status, progress_percentage, notes, target_completion_date, started_at) VALUES
-- John Doe's progress
(1, 'python', 1, 'completed', 100, 'Completed all modules and final project', '2024-01-15', '2024-01-01'),
(1, 'react', 3, 'in_progress', 65, 'Currently learning hooks and state management', '2024-02-15', '2024-01-20'),
(1, 'node.js', 4, 'planned', 0, 'Will start after completing React course', '2024-03-01', NULL),
-- Jane Smith's progress
(2, 'javascript', 2, 'completed', 100, 'Excellent course, learned a lot about ES6+', '2024-01-10', '2024-01-01'),
(2, 'react', 3, 'in_progress', 40, 'Just started with React basics', '2024-02-20', '2024-01-25'),
(2, 'docker', 6, 'planned', 0, 'Planning to learn Docker for deployment', '2024-02-15', NULL),
-- Alex Johnson's progress
(3, 'aws', 5, 'in_progress', 25, 'Working through AWS CSA Professional prep', '2024-03-01', '2024-01-15'),
(3, 'sql', 7, 'completed', 100, 'Great introduction to SQL for data analysis', '2024-01-05', '2023-12-15'),
(3, 'mongodb', 8, 'planned', 0, 'Next step after completing AWS studies', '2024-03-15', NULL)
ON CONFLICT (user_id, skill) DO NOTHING;

-- Insert sample job descriptions
INSERT INTO job_descriptions (user_id, title, company, location, jd_text, extracted_skills, experience_level, salary_range, job_type) VALUES
(1, 'Senior Frontend Developer', 'TechCorp Inc.', 'San Francisco, CA',
'We are looking for a Senior Frontend Developer with expertise in React, TypeScript, and modern web technologies. You will work on our flagship product serving millions of users...',
'{"technical_skills": ["React", "TypeScript", "JavaScript", "HTML", "CSS", "Git"], "tools": ["Webpack", "Jest", "Cypress", "Figma"], "soft_skills": ["Leadership", "Communication", "Problem-solving"], "certifications": ["React Certification"]}',
'senior', '$120k-$180k', 'full-time'),
(1, 'Full Stack Engineer', 'StartupXYZ', 'Remote',
'Join our growing team as a Full Stack Engineer. You will work with Node.js, React, and cloud technologies to build scalable applications...',
'{"technical_skills": ["Node.js", "React", "Python", "SQL", "NoSQL"], "tools": ["Docker", "AWS", "Git", "Jenkins"], "soft_skills": ["Teamwork", "Adaptability", "Time management"], "certifications": ["AWS Certified"]}',
'mid', '$80k-$120k', 'full-time'),
(2, 'Data Scientist', 'DataTech Solutions', 'New York, NY',
'Seeking experienced Data Scientist with strong Python, machine learning, and statistical analysis skills. You will work on cutting-edge ML projects...',
'{"technical_skills": ["Python", "Machine Learning", "SQL", "Statistics", "TensorFlow"], "tools": ["Jupyter", "Pandas", "NumPy", "Scikit-learn"], "soft_skills": ["Analytical thinking", "Communication", "Research"], "certifications": ["Data Science Certificate"]}',
'senior', '$130k-$190k', 'full-time'),
(2, 'Backend Developer', 'Enterprise Systems', 'Chicago, IL',
'Looking for Backend Developer with expertise in Java, Spring Boot, and microservices architecture. Experience with cloud platforms required...',
'{"technical_skills": ["Java", "Spring Boot", "Microservices", "REST APIs", "SQL"], "tools": ["Maven", "Docker", "Kubernetes", "Jenkins"], "soft_skills": ["System design", "Code review", "Documentation"], "certifications": ["Java Certification"]}',
'mid', '$90k-$130k', 'full-time')
ON CONFLICT DO NOTHING;

-- Insert sample master resumes
INSERT INTO master_resumes (user_id, resume_data, version) VALUES
(1, '{
  "personal_info": {
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1-555-0123",
    "location": "San Francisco, CA",
    "linkedin": "linkedin.com/in/johndoe",
    "github": "github.com/johndoe"
  },
  "summary": "Experienced software developer with 5+ years of expertise in full-stack development, cloud technologies, and team leadership.",
  "experience": [
    {
      "title": "Senior Software Engineer",
      "company": "TechCorp Inc.",
      "location": "San Francisco, CA",
      "start_date": "2020-01",
      "end_date": "Present",
      "description": "Led development of microservices architecture handling 1M+ requests daily. Mentored junior developers and improved system performance by 40%."
    },
    {
      "title": "Full Stack Developer",
      "company": "StartupXYZ",
      "location": "Remote",
      "start_date": "2018-06",
      "end_date": "2019-12",
      "description": "Built and maintained web applications using React, Node.js, and PostgreSQL. Implemented CI/CD pipelines and reduced deployment time by 60%."
    }
  ],
  "education": [
    {
      "degree": "Bachelor of Science in Computer Science",
      "institution": "University of California, Berkeley",
      "location": "Berkeley, CA",
      "start_date": "2014-09",
      "end_date": "2018-05",
      "gpa": "3.8"
    }
  ],
  "skills": {
    "technical": ["Python", "JavaScript", "React", "Node.js", "TypeScript", "SQL", "NoSQL", "Docker", "AWS", "Git"],
    "tools": ["Jenkins", "Kubernetes", "Webpack", "Jest", "MongoDB", "PostgreSQL"],
    "soft_skills": ["Leadership", "Communication", "Problem-solving", "Team collaboration", "Project management"]
  },
  "projects": [
    {
      "name": "E-commerce Platform",
      "description": "Built scalable e-commerce platform with React and Node.js, handling 10k+ daily active users",
      "technologies": ["React", "Node.js", "MongoDB", "Stripe API", "Docker"],
      "url": "https://github.com/johndoe/ecommerce"
    }
  ],
  "certifications": [
    {
      "name": "AWS Certified Solutions Architect",
      "issuer": "Amazon Web Services",
      "date": "2021-06",
      "credential_id": "AWS-ASA-123456"
    }
  ]
}', 1),
(2, '{
  "personal_info": {
    "name": "Jane Smith",
    "email": "jane.smith@example.com",
    "phone": "+1-555-0456",
    "location": "New York, NY",
    "linkedin": "linkedin.com/in/janesmith",
    "github": "github.com/janesmith"
  },
  "summary": "Data scientist with 4+ years of experience in machine learning, statistical analysis, and data visualization. Passionate about turning complex data into actionable insights.",
  "experience": [
    {
      "title": "Senior Data Scientist",
      "company": "DataTech Solutions",
      "location": "New York, NY",
      "start_date": "2020-03",
      "end_date": "Present",
      "description": "Developed ML models that improved customer retention by 25%. Led data analysis projects across multiple departments."
    }
  ],
  "education": [
    {
      "degree": "Master of Science in Data Science",
      "institution": "Columbia University",
      "location": "New York, NY",
      "start_date": "2018-09",
      "end_date": "2020-05",
      "gpa": "3.9"
    }
  ],
  "skills": {
    "technical": ["Python", "R", "SQL", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Pandas", "NumPy"],
    "tools": ["Jupyter", "Tableau", "Power BI", "Git", "Docker", "AWS"],
    "soft_skills": ["Analytical thinking", "Communication", "Problem-solving", "Research", "Presentation"]
  }
}', 1)
ON CONFLICT DO NOTHING;

-- Insert sample tailored resumes
INSERT INTO tailored_resumes (user_id, master_resume_id, jd_id, tailored_data, ats_score, improvement_summary) VALUES
(1, 1, 1, '{
  "personal_info": {
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1-555-0123",
    "location": "San Francisco, CA",
    "linkedin": "linkedin.com/in/johndoe",
    "github": "github.com/johndoe"
  },
  "summary": "Senior Frontend Developer with 5+ years of expertise in React, TypeScript, and modern web technologies. Proven track record of leading development teams and delivering scalable applications serving millions of users.",
  "experience": [
    {
      "title": "Senior Software Engineer",
      "company": "TechCorp Inc.",
      "location": "San Francisco, CA",
      "start_date": "2020-01",
      "end_date": "Present",
      "description": "Led frontend development of React-based applications serving 1M+ daily users. Implemented TypeScript across codebase, reducing runtime errors by 60%. Mentored 3 junior developers in React best practices and modern JavaScript."
    }
  ],
  "skills": {
    "technical": ["React", "TypeScript", "JavaScript", "HTML5", "CSS3", "Webpack", "Jest", "Git"],
    "tools": ["Figma", "Cypress", "ESLint", "Prettier", "Jenkins"],
    "soft_skills": ["Frontend Leadership", "Code Review", "Performance Optimization", "Team Collaboration"]
  }
}', 85.5, 'Optimized for Senior Frontend Developer position with enhanced React and TypeScript emphasis'),
(1, 1, 2, '{
  "personal_info": {
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1-555-0123",
    "location": "San Francisco, CA",
    "linkedin": "linkedin.com/in/johndoe",
    "github": "github.com/johndoe"
  },
  "summary": "Full Stack Engineer with 5+ years of experience building end-to-end web applications. Expert in React, Node.js, and cloud deployment with AWS. Passionate about creating scalable solutions and mentoring development teams.",
  "experience": [
    {
      "title": "Senior Software Engineer",
      "company": "TechCorp Inc.",
      "location": "San Francisco, CA",
      "start_date": "2020-01",
      "end_date": "Present",
      "description": "Built full-stack applications using React and Node.js, deployed on AWS. Implemented microservices architecture that improved system scalability by 40%."
    }
  ],
  "skills": {
    "technical": ["React", "Node.js", "Python", "JavaScript", "SQL", "NoSQL", "Docker", "AWS"],
    "tools": ["Git", "Jenkins", "Kubernetes", "MongoDB", "PostgreSQL", "REST APIs"],
    "soft_skills": ["System Architecture", "Team Leadership", "Cloud Deployment", "DevOps"]
  }
}', 78.2, 'Tailored for Full Stack Engineer role with balanced frontend and backend emphasis'),
(2, 2, 3, '{
  "personal_info": {
    "name": "Jane Smith",
    "email": "jane.smith@example.com",
    "phone": "+1-555-0456",
    "location": "New York, NY",
    "linkedin": "linkedin.com/in/janesmith",
    "github": "github.com/janesmith"
  },
  "summary": "Senior Data Scientist with 4+ years of experience in machine learning, statistical analysis, and Python development. Proven ability to develop ML models that drive business value and improve customer outcomes.",
  "experience": [
    {
      "title": "Senior Data Scientist",
      "company": "DataTech Solutions",
      "location": "New York, NY",
      "start_date": "2020-03",
      "end_date": "Present",
      "description": "Developed and deployed machine learning models using Python, TensorFlow, and scikit-learn. Created predictive models that improved customer retention by 25% and increased revenue by $2M annually."
    }
  ],
  "skills": {
    "technical": ["Python", "Machine Learning", "TensorFlow", "Scikit-learn", "SQL", "Statistics", "Data Analysis"],
    "tools": ["Jupyter", "Pandas", "NumPy", "Matplotlib", "Git", "Docker"],
    "soft_skills": ["Statistical Analysis", "Model Deployment", "Business Intelligence", "Communication"]
  }
}', 92.1, 'Optimized for Data Scientist position with strong ML and Python focus')
ON CONFLICT DO NOTHING;

-- Insert sample ATS analysis cache
INSERT INTO ats_analysis_cache (resume_type, resume_id, jd_id, ats_score, analysis_data, expires_at) VALUES
('master', 1, 1, 75.3, '{
  "overall_score": 75.3,
  "grade": "B",
  "assessment": "Good ATS optimization - may pass screening with some improvements",
  "score_breakdown": {
    "keyword_density": {"score": 68.5, "issues": ["Add more specific keywords from job description"]},
    "skills_coverage": {"score": 82.1, "issues": []},
    "experience_relevance": {"score": 78.9, "issues": ["Quantify achievements better"]},
    "format_compliance": {"score": 91.2, "issues": []}
  }
}', '2024-02-01 00:00:00'),
('tailored', 1, 1, 85.5, '{
  "overall_score": 85.5,
  "grade": "A",
  "assessment": "Very good ATS optimization - strong candidate",
  "score_breakdown": {
    "keyword_density": {"score": 88.2, "issues": []},
    "skills_coverage": {"score": 91.5, "issues": []},
    "experience_relevance": {"score": 84.3, "issues": ["Add more metrics"]},
    "format_compliance": {"score": 93.1, "issues": []}
  }
}', '2024-02-01 00:00:00'),
('master', 2, 3, 71.8, '{
  "overall_score": 71.8,
  "grade": "B",
  "assessment": "Good ATS optimization - may pass screening",
  "score_breakdown": {
    "keyword_density": {"score": 65.4, "issues": ["Add more ML-specific keywords"]},
    "skills_coverage": {"score": 78.2, "issues": []},
    "experience_relevance": {"score": 76.9, "issues": ["Add more quantified results"]},
    "format_compliance": {"score": 89.7, "issues": []}
  }
}', '2024-02-01 00:00:00'),
('tailored', 2, 3, 92.1, '{
  "overall_score": 92.1,
  "grade": "A+",
  "assessment": "Excellent ATS optimization - highly likely to pass screening",
  "score_breakdown": {
    "keyword_density": {"score": 94.2, "issues": []},
    "skills_coverage": {"score": 96.1, "issues": []},
    "experience_relevance": {"score": 90.3, "issues": []},
    "format_compliance": {"score": 92.8, "issues": []}
  }
}', '2024-02-01 00:00:00')
ON CONFLICT (resume_type, resume_id, jd_id) DO NOTHING;

COMMIT;
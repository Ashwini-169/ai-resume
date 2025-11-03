"""
Mini-Projects API for Dynamic AI Resume Builder Upskilling Engine
Handles project suggestions and skill demonstration ideas
"""

from flask import Blueprint, request, jsonify
import json

projects_bp = Blueprint('projects', __name__)

# Project templates database
PROJECT_TEMPLATES = {
    "python": [
        {
            "title": "REST API with Flask and PostgreSQL",
            "description": "Build a complete REST API using Flask framework with PostgreSQL database",
            "duration": "1 week",
            "difficulty": "intermediate",
            "skills_demonstrated": ["python", "flask", "sql", "api design"],
            "github_template": "https://github.com/example/flask-api-template",
            "features": ["User authentication", "CRUD operations", "Database migrations", "API documentation"],
            "learning_outcomes": "Understanding REST principles, database integration, and API security"
        },
        {
            "title": "Data Analysis Dashboard",
            "description": "Create an interactive data analysis dashboard using Python and web frameworks",
            "duration": "1 week",
            "difficulty": "intermediate",
            "skills_demonstrated": ["python", "data analysis", "visualization", "web development"],
            "github_template": "https://github.com/example/python-dashboard",
            "features": ["Data processing", "Interactive charts", "File upload", "Export functionality"],
            "learning_outcomes": "Data manipulation, visualization techniques, and web application deployment"
        }
    ],
    "javascript": [
        {
            "title": "Task Management App with React",
            "description": "Build a full-featured task management application with React and modern JavaScript",
            "duration": "1 week",
            "difficulty": "intermediate",
            "skills_demonstrated": ["javascript", "react", "state management", "component design"],
            "github_template": "https://github.com/example/react-task-manager",
            "features": ["Drag and drop", "Local storage", "Filtering", "Real-time updates"],
            "learning_outcomes": "React hooks, state management, and component lifecycle"
        },
        {
            "title": "Weather Widget Application",
            "description": "Create a responsive weather widget that fetches data from external APIs",
            "duration": "3 days",
            "difficulty": "beginner",
            "skills_demonstrated": ["javascript", "api integration", "async programming", "dom manipulation"],
            "github_template": "https://github.com/example/weather-widget",
            "features": ["API integration", "Geolocation", "Weather forecasting", "Responsive design"],
            "learning_outcomes": "Working with APIs, asynchronous JavaScript, and responsive design"
        }
    ],
    "react": [
        {
            "title": "E-commerce Product Catalog",
            "description": "Build a complete e-commerce product catalog with React and modern state management",
            "duration": "1 week",
            "difficulty": "intermediate",
            "skills_demonstrated": ["react", "state management", "routing", "component architecture"],
            "github_template": "https://github.com/example/react-ecommerce",
            "features": ["Product filtering", "Shopping cart", "Search functionality", "Product details"],
            "learning_outcomes": "Advanced React patterns, state management, and component design"
        },
        {
            "title": "Real-time Chat Application",
            "description": "Create a real-time chat application using React and WebSockets",
            "duration": "1 week",
            "difficulty": "advanced",
            "skills_demonstrated": ["react", "websockets", "real-time communication", "state synchronization"],
            "github_template": "https://github.com/example/react-chat-app",
            "features": ["Real-time messaging", "User authentication", "Chat rooms", "Message history"],
            "learning_outcomes": "Real-time web development, WebSocket integration, and complex state management"
        }
    ],
    "node.js": [
        {
            "title": "Microservices-based Blog Platform",
            "description": "Build a scalable blog platform using Node.js microservices architecture",
            "duration": "2 weeks",
            "difficulty": "advanced",
            "skills_demonstrated": ["node.js", "microservices", "docker", "api design"],
            "github_template": "https://github.com/example/node-microservices-blog",
            "features": ["User management", "Content management", "Comment system", "Search functionality"],
            "learning_outcomes": "Microservices design, containerization, and distributed systems"
        },
        {
            "title": "File Upload and Processing Service",
            "description": "Create a file upload service with image processing and cloud storage",
            "duration": "1 week",
            "difficulty": "intermediate",
            "skills_demonstrated": ["node.js", "file handling", "cloud integration", "image processing"],
            "github_template": "https://github.com/example/node-file-service",
            "features": ["File upload", "Image resizing", "Cloud storage", "Progress tracking"],
            "learning_outcomes": "File system operations, cloud services integration, and background processing"
        }
    ],
    "python": [
        {
            "title": "Machine Learning Classification Model",
            "description": "Build and deploy a machine learning classification model with Flask API",
            "duration": "2 weeks",
            "difficulty": "advanced",
            "skills_demonstrated": ["python", "machine learning", "flask", "data preprocessing"],
            "github_template": "https://github.com/example/ml-classification-api",
            "features": ["Model training", "API endpoints", "Data preprocessing", "Model evaluation"],
            "learning_outcomes": "Machine learning pipelines, model deployment, and API integration"
        }
    ],
    "docker": [
        {
            "title": "Multi-container Web Application",
            "description": "Containerize a full-stack web application with Docker and Docker Compose",
            "duration": "1 week",
            "difficulty": "intermediate",
            "skills_demonstrated": ["docker", "containerization", "docker compose", "devops"],
            "github_template": "https://github.com/example/docker-web-app",
            "features": ["Multi-service architecture", "Database container", "Load balancing", "Environment configuration"],
            "learning_outcomes": "Container orchestration, service communication, and deployment automation"
        }
    ],
    "aws": [
        {
            "title": "Serverless Photo Gallery",
            "description": "Build a serverless photo gallery using AWS S3, Lambda, and API Gateway",
            "duration": "2 weeks",
            "difficulty": "advanced",
            "skills_demonstrated": ["aws", "serverless", "lambda", "s3", "api gateway"],
            "github_template": "https://github.com/example/aws-serverless-gallery",
            "features": ["Image upload", "Thumbnail generation", "CDN delivery", "API backend"],
            "learning_outcomes": "Serverless architecture, AWS services integration, and cloud-native development"
        }
    ]
}

@projects_bp.route('/suggestions', methods=['GET'])
def get_project_suggestions():
    """
    Get project suggestions for specific skills

    Query Parameters:
    - skill: Skill to get project suggestions for
    - difficulty: Filter by difficulty (beginner, intermediate, advanced)
    - limit: Maximum number of projects (default: 3)

    Returns:
    JSON response with project suggestions
    """
    try:
        skill = request.args.get('skill', '').lower()
        difficulty = request.args.get('difficulty', '').lower()
        limit = int(request.args.get('limit', 3))

        if not skill:
            return jsonify({
                "error": "Bad request",
                "message": "Skill parameter is required"
            }), 400

        # Get projects for the skill
        projects = PROJECT_TEMPLATES.get(skill, [])

        # Filter by difficulty if specified
        if difficulty:
            projects = [p for p in projects if p.get('difficulty', '').lower() == difficulty]

        # Limit results
        limited_projects = projects[:limit]

        return jsonify({
            "success": True,
            "skill": skill,
            "total_projects": len(projects),
            "projects_returned": len(limited_projects),
            "projects": limited_projects
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get project suggestions: {str(e)}"
        }), 500

@projects_bp.route('/multi-skill', methods=['POST'])
def get_multi_skill_projects():
    """
    Get project suggestions that combine multiple skills

    Request Body:
    {
        "skills": ["react", "node.js", "mongodb"],
        "difficulty": "intermediate",
        "duration": "1-2 weeks"
    }

    Returns:
    JSON response with multi-skill project suggestions
    """
    try:
        data = request.get_json()

        if not data or 'skills' not in data:
            return jsonify({
                "error": "Bad request",
                "message": "skills field is required"
            }), 400

        skills = data.get('skills', [])
        difficulty = data.get('difficulty', '')
        duration = data.get('duration', '')

        if not skills:
            return jsonify({
                "error": "Bad request",
                "message": "At least one skill must be provided"
            }), 400

        # Generate multi-skill project suggestions
        multi_skill_projects = generate_multi_skill_projects(skills, difficulty, duration)

        return jsonify({
            "success": True,
            "skills_requested": skills,
            "difficulty_filter": difficulty,
            "duration_filter": duration,
            "projects": multi_skill_projects
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get multi-skill projects: {str(e)}"
        }), 500

@projects_bp.route('/learning-path', methods=['POST'])
def generate_learning_path_projects():
    """
    Generate a series of projects for a learning path

    Request Body:
    {
        "learning_path": ["python", "django", "postgresql", "docker"],
        "timeline": "8 weeks",
        "skill_level": "intermediate"
    }

    Returns:
    JSON response with learning path project series
    """
    try:
        data = request.get_json()

        if not data or 'learning_path' not in data:
            return jsonify({
                "error": "Bad request",
                "message": "learning_path field is required"
            }), 400

        learning_path = data.get('learning_path', [])
        timeline = data.get('timeline', '8 weeks')
        skill_level = data.get('skill_level', 'intermediate')

        if not learning_path:
            return jsonify({
                "error": "Bad request",
                "message": "Learning path cannot be empty"
            }), 400

        # Generate progressive projects
        path_projects = generate_progressive_projects(learning_path, timeline, skill_level)

        return jsonify({
            "success": True,
            "learning_path": learning_path,
            "timeline": timeline,
            "skill_level": skill_level,
            "project_series": path_projects
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to generate learning path projects: {str(e)}"
        }), 500

@projects_bp.route('/portfolio-builder', methods=['POST'])
def build_portfolio_projects():
    """
    Generate a portfolio of projects to showcase skills

    Request Body:
    {
        "target_role": "Full Stack Developer",
        "current_skills": ["javascript", "react", "node.js"],
        "skills_to_showcase": ["leadership", "problem-solving", "collaboration"],
        "project_count": 3
    }

    Returns:
    JSON response with portfolio project recommendations
    """
    try:
        data = request.get_json()

        if not data or 'target_role' not in data:
            return jsonify({
                "error": "Bad request",
                "message": "target_role field is required"
            }), 400

        target_role = data.get('target_role', '')
        current_skills = data.get('current_skills', [])
        skills_to_showcase = data.get('skills_to_showcase', [])
        project_count = int(data.get('project_count', 3))

        # Generate portfolio projects
        portfolio_projects = generate_portfolio_projects(
            target_role, current_skills, skills_to_showcase, project_count
        )

        return jsonify({
            "success": True,
            "target_role": target_role,
            "current_skills_count": len(current_skills),
            "showcase_skills_count": len(skills_to_showcase),
            "portfolio_projects": portfolio_projects
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to build portfolio projects: {str(e)}"
        }), 500

def generate_multi_skill_projects(skills: list, difficulty: str, duration: str) -> list:
    """
    Generate project ideas that combine multiple skills

    Args:
        skills: List of skills to combine
        difficulty: Difficulty level
        duration: Preferred duration

    Returns:
    List of multi-skill project ideas
    """
    projects = []

    # Predefined multi-skill project templates
    if "react" in skills and "node.js" in skills:
        projects.append({
            "title": "Full-Stack Social Media Dashboard",
            "description": "Build a complete social media dashboard with React frontend and Node.js backend",
            "duration": "2 weeks",
            "difficulty": "intermediate",
            "skills_combined": ["react", "node.js", "express", "rest api"],
            "features": ["User authentication", "Real-time updates", "Data visualization", "Responsive design"],
            "learning_outcomes": "Full-stack development, API integration, and modern web patterns"
        })

    if "python" in skills and "docker" in skills:
        projects.append({
            "title": "Containerized Data Processing Pipeline",
            "description": "Create a data processing pipeline using Python and Docker containers",
            "duration": "1 week",
            "difficulty": "intermediate",
            "skills_combined": ["python", "docker", "data processing", "containerization"],
            "features": ["Data ingestion", "Processing workflows", "Container orchestration", "Monitoring"],
            "learning_outcomes": "Container orchestration, data engineering, and DevOps practices"
        })

    if "aws" in skills and any(backend_skill in skills for backend_skill in ["node.js", "python", "java"]):
        projects.append({
            "title": "Cloud-Native API Service",
            "description": "Deploy a scalable API service on AWS with modern cloud architecture",
            "duration": "2 weeks",
            "difficulty": "advanced",
            "skills_combined": ["aws", "serverless", "api design", "cloud architecture"],
            "features": ["Auto-scaling", "Load balancing", "Monitoring", "CI/CD pipeline"],
            "learning_outcomes": "Cloud architecture, serverless computing, and DevOps automation"
        })

    # Filter by difficulty if specified
    if difficulty:
        projects = [p for p in projects if p.get('difficulty', '').lower() == difficulty]

    return projects[:3]

def generate_progressive_projects(learning_path: list, timeline: str, skill_level: str) -> list:
    """
    Generate a series of progressive projects for a learning path

    Args:
        learning_path: List of skills in learning order
        timeline: Total timeline for completion
        skill_level: Target skill level

    Returns:
    List of progressive projects
    """
    projects = []
    weeks_per_project = max(1, int(timeline.split()[0]) // len(learning_path))

    for i, skill in enumerate(learning_path):
        skill_projects = PROJECT_TEMPLATES.get(skill.lower(), [])
        if skill_projects:
            # Select appropriate project based on position in learning path
            project = skill_projects[0] if i == 0 else skill_projects[-1]

            projects.append({
                "week": (i * weeks_per_project) + 1,
                "project": project,
                "focus_skill": skill,
                "learning_objectives": f"Master {skill} through hands-on project development",
                "prerequisites": learning_path[:i] if i > 0 else []
            })

    return projects

def generate_portfolio_projects(
    target_role: str,
    current_skills: list,
    showcase_skills: list,
    project_count: int
) -> list:
    """
    Generate portfolio projects to showcase skills for a target role

    Args:
        target_role: Target job role
        current_skills: User's current skills
        showcase_skills: Skills to showcase
        project_count: Number of projects to generate

    Returns:
    List of portfolio project recommendations
    """
    portfolio_projects = []

    # Role-based project suggestions
    role_projects = {
        "Full Stack Developer": [
            {
                "title": "E-commerce Platform with MERN Stack",
                "description": "Complete e-commerce solution with payment integration",
                "complexity": "high",
                "showcase_value": "Demonstrates full-stack capabilities and business logic"
            },
            {
                "title": "Real-time Collaboration Tool",
                "description": "Team collaboration platform with real-time features",
                "complexity": "high",
                "showcase_value": "Shows advanced frontend and real-time communication skills"
            }
        ],
        "Data Scientist": [
            {
                "title": "Predictive Analytics Dashboard",
                "description": "Machine learning model with interactive visualization",
                "complexity": "high",
                "showcase_value": "Combines data science and web development skills"
            }
        ],
        "DevOps Engineer": [
            {
                "title": "Automated CI/CD Pipeline",
                "description": "Complete deployment pipeline with monitoring",
                "complexity": "high",
                "showcase_value": "Demonstrates infrastructure and automation expertise"
            }
        ]
    }

    # Get role-specific projects
    role_specific = role_projects.get(target_role, role_projects["Full Stack Developer"])

    # Add current skill-based projects
    for skill in current_skills[:2]:
        skill_projects = PROJECT_TEMPLATES.get(skill.lower(), [])
        if skill_projects:
            portfolio_projects.append({
                **skill_projects[0],
                "portfolio_focus": f"Showcases {skill} expertise",
                "interview_talking_points": [
                    f"Used {skill} to solve real-world problems",
                    "Demonstrated technical depth and problem-solving ability",
                    "Applied best practices and modern development patterns"
                ]
            })

    # Add role-specific projects
    portfolio_projects.extend(role_specific[:project_count - len(portfolio_projects)])

    return portfolio_projects[:project_count]
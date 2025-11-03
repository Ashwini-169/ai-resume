"""
Learning Path API for Dynamic AI Resume Builder Upskilling Engine
Handles learning path generation and progress tracking
"""

from flask import Blueprint, request, jsonify
from typing import List, Dict, Any
import json
import os

learning_path_bp = Blueprint('learning_path', __name__)

# Load course data for path generation
COURSES_DATA = []
COURSES_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'courses.csv')

def load_courses():
    """Load course data from CSV file"""
    global COURSES_DATA
    try:
        with open(COURSES_FILE, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            COURSES_DATA = list(reader)
    except FileNotFoundError:
        COURSES_DATA = []
        print(f"Warning: Courses file not found at {COURSES_FILE}")

# Import csv for loading courses
import csv
load_courses()

# Skill dependency graph (prerequisites)
SKILL_DEPENDENCIES = {
    "python": [],
    "javascript": [],
    "react": ["javascript"],
    "node.js": ["javascript"],
    "typescript": ["javascript"],
    "next.js": ["react", "typescript"],
    "django": ["python"],
    "flask": ["python"],
    "spring": ["java"],
    "react native": ["react", "javascript"],
    "angular": ["typescript"],
    "vue": ["javascript"],
    "aws": [],
    "docker": [],
    "kubernetes": ["docker"],
    "sql": [],
    "mongodb": [],
    "postgresql": ["sql"],
    "rest api": ["javascript", "python"],
    "graphql": ["javascript"],
    "tensorflow": ["python"],
    "machine learning": ["python", "sql"],
    "data science": ["python", "sql"],
    "devops": ["docker", "aws"],
    "testing": ["javascript", "python"],
    "git": []
}

# Skill difficulty levels (1-5)
SKILL_DIFFICULTY = {
    "git": 1, "html": 1, "css": 1, "sql": 1,
    "javascript": 2, "python": 2, "rest api": 2,
    "react": 3, "node.js": 3, "docker": 3, "aws": 3,
    "typescript": 3, "mongodb": 3, "postgresql": 3,
    "next.js": 4, "kubernetes": 4, "machine learning": 4,
    "tensorflow": 4, "data science": 4, "devops": 4,
    "spring": 4, "django": 4, "flask": 3,
    "testing": 3, "graphql": 4, "angular": 4, "vue": 3
}

@learning_path_bp.route('/generate', methods=['POST'])
def generate_learning_path():
    """
    Generate personalized learning path based on skill gaps

    Request Body:
    {
        "skill_gaps": ["react", "aws", "docker"],
        "current_skills": ["javascript", "python"],
        "target_role": "Full Stack Developer",
        "time_commitment": "10 hours/week",
        "learning_preference": "video",
        "deadline": "3 months"
    }

    Returns:
    JSON response with generated learning path
    """
    try:
        data = request.get_json()

        if not data or 'skill_gaps' not in data:
            return jsonify({
                "error": "Bad request",
                "message": "skill_gaps field is required"
            }), 400

        skill_gaps = data.get('skill_gaps', [])
        current_skills = data.get('current_skills', [])
        target_role = data.get('target_role', 'Software Developer')
        time_commitment = data.get('time_commitment', '5 hours/week')
        learning_preference = data.get('learning_preference', 'mixed')
        deadline = data.get('deadline', '6 months')

        if not skill_gaps:
            return jsonify({
                "success": True,
                "message": "No skill gaps provided",
                "learning_path": []
            })

        # Generate learning path
        learning_path = generate_path_for_skills(
            skill_gaps, current_skills, target_role, time_commitment
        )

        return jsonify({
            "success": True,
            "target_role": target_role,
            "skill_gaps_count": len(skill_gaps),
            "time_commitment": time_commitment,
            "learning_preference": learning_preference,
            "deadline": deadline,
            "learning_path": learning_path
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to generate learning path: {str(e)}"
        }), 500

@learning_path_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user_learning_path(user_id):
    """
    Get learning path for a specific user

    Query Parameters:
    - active_only: Return only active learning paths (default: true)

    Returns:
    JSON response with user's learning path
    """
    try:
        active_only = request.args.get('active_only', 'true').lower() == 'true'

        # In a real implementation, this would fetch from database
        # For now, return a mock learning path
        mock_learning_path = {
            "user_id": user_id,
            "target_role": "Full Stack Developer",
            "current_phase": 1,
            "total_phases": 3,
            "overall_progress": 35,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-15T00:00:00Z",
            "phases": [
                {
                    "phase_id": 1,
                    "title": "Frontend Fundamentals",
                    "description": "Master React and modern frontend development",
                    "duration_weeks": 4,
                    "skills": ["javascript", "react", "html", "css"],
                    "status": "in_progress",
                    "progress": 60,
                    "courses": [
                        {
                            "title": "Modern JavaScript From The Beginning",
                            "platform": "Udemy",
                            "status": "completed",
                            "completion_date": "2024-01-10"
                        },
                        {
                            "title": "React - The Complete Guide",
                            "platform": "Udemy",
                            "status": "in_progress",
                            "progress": 50
                        }
                    ]
                },
                {
                    "phase_id": 2,
                    "title": "Backend Development",
                    "description": "Build REST APIs and server-side applications",
                    "duration_weeks": 6,
                    "skills": ["node.js", "express", "mongodb"],
                    "status": "not_started",
                    "progress": 0,
                    "courses": [
                        {
                            "title": "Node.js - The Complete Guide",
                            "platform": "Udemy",
                            "status": "not_started",
                            "progress": 0
                        }
                    ]
                },
                {
                    "phase_id": 3,
                    "title": "DevOps & Deployment",
                    "description": "Learn cloud deployment and containerization",
                    "duration_weeks": 4,
                    "skills": ["docker", "aws", "ci/cd"],
                    "status": "not_started",
                    "progress": 0,
                    "courses": [
                        {
                            "title": "Docker & Kubernetes - Complete Guide",
                            "platform": "Udemy",
                            "status": "not_started",
                            "progress": 0
                        }
                    ]
                }
            ]
        }

        return jsonify({
            "success": True,
            "learning_path": mock_learning_path
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get user learning path: {str(e)}"
        }), 500

@learning_path_bp.route('/progress/<int:user_id>', methods=['PUT'])
def update_learning_progress(user_id):
    """
    Update learning progress for a user

    Request Body:
    {
        "skill": "react",
        "course_id": "react-complete-guide",
        "progress": 75,
        "status": "in_progress",
        "notes": "Completed hooks section, starting state management"
    }

    Returns:
    JSON response with updated progress
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "Bad request",
                "message": "Request body is required"
            }), 400

        skill = data.get('skill')
        course_id = data.get('course_id')
        progress = data.get('progress', 0)
        status = data.get('status', 'not_started')
        notes = data.get('notes', '')

        # In a real implementation, this would update the database
        # For now, return a mock response

        return jsonify({
            "success": True,
            "message": "Learning progress updated successfully",
            "updated_progress": {
                "user_id": user_id,
                "skill": skill,
                "course_id": course_id,
                "progress": progress,
                "status": status,
                "notes": notes,
                "updated_at": "2024-01-15T00:00:00Z"
            }
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to update learning progress: {str(e)}"
        }), 500

@learning_path_bp.route('/estimate', methods=['POST'])
def estimate_learning_time():
    """
    Estimate learning time for given skills

    Request Body:
    {
        "skills": ["react", "aws", "docker"],
        "current_skills": ["javascript", "python"],
        "time_commitment": "10 hours/week",
        "learning_pace": "moderate"
    }

    Returns:
    JSON response with time estimates
    """
    try:
        data = request.get_json()

        if not data or 'skills' not in data:
            return jsonify({
                "error": "Bad request",
                "message": "skills field is required"
            }), 400

        skills = data.get('skills', [])
        current_skills = data.get('current_skills', [])
        time_commitment = data.get('time_commitment', '5 hours/week')
        learning_pace = data.get('learning_pace', 'moderate')

        # Extract hours per week from time commitment
        try:
            hours_per_week = int(time_commitment.split()[0])
        except (ValueError, IndexError):
            hours_per_week = 5

        # Calculate learning time for each skill
        skill_estimates = []
        total_weeks = 0

        for skill in skills:
            skill_lower = skill.lower()
            difficulty = SKILL_DIFFICULTY.get(skill_lower, 3)

            # Base learning hours (difficulty * 20)
            base_hours = difficulty * 20

            # Adjust for prerequisites
            prerequisites = SKILL_DEPENDENCIES.get(skill_lower, [])
            missing_prereqs = [p for p in prerequisites if p not in current_skills]

            if missing_prereqs:
                # Add 50% time for missing prerequisites
                base_hours *= 1.5

            # Adjust for learning pace
            pace_multiplier = {
                "fast": 0.7,
                "moderate": 1.0,
                "slow": 1.3
            }.get(learning_pace.lower(), 1.0)

            adjusted_hours = base_hours * pace_multiplier
            weeks_needed = max(1, round(adjusted_hours / hours_per_week))

            skill_estimates.append({
                "skill": skill,
                "difficulty": difficulty,
                "estimated_hours": round(adjusted_hours),
                "estimated_weeks": weeks_needed,
                "prerequisites": missing_prereqs,
                "has_prerequisites": len(missing_prereqs) > 0
            })

            total_weeks += weeks_needed

        return jsonify({
            "success": True,
            "skills_analyzed": len(skills),
            "time_commitment": time_commitment,
            "learning_pace": learning_pace,
            "total_estimated_weeks": total_weeks,
            "total_estimated_months": round(total_weeks / 4.33, 1),
            "skill_estimates": skill_estimates
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to estimate learning time: {str(e)}"
        }), 500

def generate_path_for_skills(
    skill_gaps: List[str],
    current_skills: List[str],
    target_role: str,
    time_commitment: str
) -> List[Dict[str, Any]]:
    """
    Generate learning path for given skill gaps

    Args:
        skill_gaps: List of skills to learn
        current_skills: User's current skills
        target_role: Target job role
        time_commitment: Weekly time commitment

    Returns:
    Generated learning path
    """
    learning_path = []

    # Calculate skill order based on dependencies and difficulty
    ordered_skills = calculate_skill_order(skill_gaps, current_skills)

    # Group skills into logical phases
    phases = group_skills_into_phases(ordered_skills)

    for i, phase_skills in enumerate(phases):
        # Find courses for each skill in the phase
        phase_courses = []
        for skill in phase_skills:
            courses = find_courses_for_skill(skill)
            if courses:
                phase_courses.extend(courses[:2])  # Top 2 courses per skill

        # Calculate phase duration
        phase_duration = estimate_phase_duration(phase_skills, time_commitment)

        phase = {
            "phase_id": i + 1,
            "title": generate_phase_title(phase_skills, i),
            "description": generate_phase_description(phase_skills),
            "duration_weeks": phase_duration,
            "skills": phase_skills,
            "status": "not_started" if i > 0 else "ready_to_start",
            "progress": 0,
            "courses": phase_courses,
            "estimated_completion": estimate_completion_date(phase_duration, i)
        }

        learning_path.append(phase)

    return learning_path

def calculate_skill_order(skill_gaps: List[str], current_skills: List[str]) -> List[str]:
    """
    Calculate optimal order for learning skills based on dependencies

    Args:
        skill_gaps: Skills to learn
        current_skills: User's current skills

    Returns:
    Ordered list of skills
    """
    ordered_skills = []
    remaining_skills = skill_gaps.copy()

    # Add prerequisite skills first
    for skill in skill_gaps:
        skill_lower = skill.lower()
        prerequisites = SKILL_DEPENDENCIES.get(skill_lower, [])

        for prereq in prerequisites:
            if prereq not in current_skills and prereq not in ordered_skills:
                if prereq in remaining_skills:
                    ordered_skills.append(prereq)
                    remaining_skills.remove(prereq)

    # Add remaining skills sorted by difficulty
    remaining_skills.sort(key=lambda x: SKILL_DIFFICULTY.get(x.lower(), 3))
    ordered_skills.extend(remaining_skills)

    return ordered_skills

def group_skills_into_phases(ordered_skills: List[str]) -> List[List[str]]:
    """
    Group skills into logical learning phases

    Args:
        ordered_skills: Ordered list of skills

    Returns:
    List of skill phases
    """
    phases = []
    current_phase = []
    current_difficulty = 0

    for skill in ordered_skills:
        skill_difficulty = SKILL_DIFFICULTY.get(skill.lower(), 3)

        # Start new phase if difficulty jumps significantly
        if current_phase and skill_difficulty - current_difficulty > 1:
            phases.append(current_phase)
            current_phase = [skill]
            current_difficulty = skill_difficulty
        else:
            current_phase.append(skill)
            current_difficulty = max(current_difficulty, skill_difficulty)

        # Limit phase size
        if len(current_phase) >= 3:
            phases.append(current_phase)
            current_phase = []
            current_difficulty = 0

    if current_phase:
        phases.append(current_phase)

    return phases

def find_courses_for_skill(skill: str) -> List[Dict[str, Any]]:
    """
    Find courses for a specific skill

    Args:
        skill: Skill to find courses for

    Returns:
    List of recommended courses
    """
    skill_lower = skill.lower()
    matching_courses = []

    for course in COURSES_DATA:
        course_skill = course.get('skill', '').lower()
        if skill_lower in course_skill or course_skill in skill_lower:
            try:
                course_data = {
                    "title": course.get('title', ''),
                    "platform": course.get('platform', ''),
                    "url": course.get('url', ''),
                    "rating": float(course.get('rating', 0)),
                    "duration": course.get('duration', ''),
                    "level": course.get('level', ''),
                    "price": float(course.get('price', 0))
                }
                matching_courses.append(course_data)
            except (ValueError, TypeError):
                continue

    # Sort by rating
    matching_courses.sort(key=lambda x: x['rating'], reverse=True)
    return matching_courses

def estimate_phase_duration(skills: List[str], time_commitment: str) -> int:
    """
    Estimate duration of a learning phase in weeks

    Args:
        skills: Skills in the phase
        time_commitment: Weekly time commitment

    Returns:
    Estimated duration in weeks
    """
    try:
        hours_per_week = int(time_commitment.split()[0])
    except (ValueError, IndexError):
        hours_per_week = 5

    # Base hours per skill (difficulty * 15)
    total_hours = sum(SKILL_DIFFICULTY.get(skill.lower(), 3) * 15 for skill in skills)

    # Add some buffer time
    total_hours *= 1.2

    # Convert to weeks
    weeks = max(1, round(total_hours / hours_per_week))
    return weeks

def generate_phase_title(skills: List[str], phase_index: int) -> str:
    """
    Generate a title for a learning phase

    Args:
        skills: Skills in the phase
        phase_index: Phase index

    Returns:
    Phase title
    """
    if phase_index == 0:
        return "Foundation Skills"
    elif phase_index == 1:
        return "Core Development"
    else:
        return "Advanced Topics"

def generate_phase_description(skills: List[str]) -> str:
    """
    Generate a description for a learning phase

    Args:
        skills: Skills in the phase

    Returns:
    Phase description
    """
    skill_list = ", ".join(skills[:-1])
    if len(skills) > 1:
        skill_list += f" and {skills[-1]}"
    else:
        skill_list = skills[0]

    return f"Master {skill_list} to build a strong foundation"

def estimate_completion_date(weeks: int, phase_index: int) -> str:
    """
    Estimate completion date for a phase

    Args:
        weeks: Duration in weeks
        phase_index: Phase index

    Returns:
    Estimated completion date
    """
    from datetime import datetime, timedelta

    start_date = datetime.now() + timedelta(weeks=phase_index * 4)
    completion_date = start_date + timedelta(weeks=weeks)

    return completion_date.strftime("%Y-%m-%d")
"""
Course Mapper API for Dynamic AI Resume Builder Upskilling Engine
Handles skill-to-course mapping and course recommendations
"""

from flask import Blueprint, request, jsonify
import csv
import os
from typing import List, Dict, Any

course_bp = Blueprint('courses', __name__)

# Load course data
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

# Load courses on module import
load_courses()

@course_bp.route('/search', methods=['GET'])
def search_courses():
    """
    Search courses by skill or keywords

    Query Parameters:
    - skill: Specific skill to search for
    - limit: Maximum number of results (default: 5)
    - level: Filter by level (beginner, intermediate, advanced)
    - platform: Filter by platform
    - max_price: Maximum price filter

    Returns:
    JSON response with course recommendations
    """
    try:
        skill = request.args.get('skill', '').lower().strip()
        limit = int(request.args.get('limit', 5))
        level = request.args.get('level', '').lower()
        platform = request.args.get('platform', '').lower()
        max_price = request.args.get('max_price')

        if not skill:
            return jsonify({
                "error": "Skill parameter is required",
                "message": "Please provide a skill to search for courses"
            }), 400

        # Filter courses based on skill match
        matching_courses = []

        for course in COURSES_DATA:
            course_skill = course.get('skill', '').lower()

            # Check if course skill matches the requested skill
            if skill in course_skill or course_skill in skill:
                # Apply additional filters
                if level and course.get('level', '').lower() != level:
                    continue

                if platform and platform not in course.get('platform', '').lower():
                    continue

                if max_price:
                    try:
                        price = float(course.get('price', 0))
                        if price > float(max_price):
                            continue
                    except ValueError:
                        continue

                # Convert rating to float and add to course data
                try:
                    course['rating'] = float(course.get('rating', 0))
                except ValueError:
                    course['rating'] = 0

                # Convert price to float
                try:
                    course['price'] = float(course.get('price', 0))
                except ValueError:
                    course['price'] = 0

                matching_courses.append(course)

        # Sort by rating (highest first) and then by price (lowest first)
        matching_courses.sort(key=lambda x: (-x['rating'], x['price']))

        # Limit results
        limited_courses = matching_courses[:limit]

        # Format response
        formatted_courses = []
        for course in limited_courses:
            formatted_courses.append({
                "skill": course.get('skill', ''),
                "title": course.get('title', ''),
                "platform": course.get('platform', ''),
                "url": course.get('url', ''),
                "rating": course.get('rating', 0),
                "duration": course.get('duration', ''),
                "level": course.get('level', ''),
                "price": course.get('price', 0),
                "recommendation_score": calculate_recommendation_score(course, skill)
            })

        return jsonify({
            "success": True,
            "skill": skill,
            "total_courses_found": len(matching_courses),
            "courses_returned": len(formatted_courses),
            "courses": formatted_courses
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to search courses: {str(e)}"
        }), 500

@course_bp.route('/popular', methods=['GET'])
def get_popular_courses():
    """
    Get popular courses across all skills

    Query Parameters:
    - limit: Maximum number of results (default: 10)
    - platform: Filter by platform (optional)

    Returns:
    JSON response with popular courses
    """
    try:
        limit = int(request.args.get('limit', 10))
        platform = request.args.get('platform', '').lower()

        # Filter by platform if specified
        courses_to_consider = COURSES_DATA
        if platform:
            courses_to_consider = [
                course for course in COURSES_DATA
                if platform in course.get('platform', '').lower()
            ]

        # Sort by rating (highest first)
        sorted_courses = sorted(
            courses_to_consider,
            key=lambda x: float(x.get('rating', 0)),
            reverse=True
        )

        # Format response
        popular_courses = []
        for course in sorted_courses[:limit]:
            popular_courses.append({
                "skill": course.get('skill', ''),
                "title": course.get('title', ''),
                "platform": course.get('platform', ''),
                "url": course.get('url', ''),
                "rating": float(course.get('rating', 0)),
                "duration": course.get('duration', ''),
                "level": course.get('level', ''),
                "price": float(course.get('price', 0))
            })

        return jsonify({
            "success": True,
            "total_courses": len(popular_courses),
            "courses": popular_courses
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get popular courses: {str(e)}"
        }), 500

@course_bp.route('/skills', methods=['GET'])
def get_available_skills():
    """
    Get list of all available skills with course offerings

    Returns:
    JSON response with available skills
    """
    try:
        # Extract unique skills from courses
        skills = set()
        skill_counts = {}

        for course in COURSES_DATA:
            skill = course.get('skill', '').strip()
            if skill:
                skills.add(skill)
                skill_counts[skill] = skill_counts.get(skill, 0) + 1

        # Create sorted list with course counts
        skill_list = []
        for skill in sorted(skills):
            skill_list.append({
                "skill": skill,
                "course_count": skill_counts[skill]
            })

        # Sort by course count (descending)
        skill_list.sort(key=lambda x: x['course_count'], reverse=True)

        return jsonify({
            "success": True,
            "total_skills": len(skill_list),
            "skills": skill_list
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get available skills: {str(e)}"
        }), 500

@course_bp.route('/platforms', methods=['GET'])
def get_platforms():
    """
    Get list of all available platforms

    Returns:
    JSON response with available platforms
    """
    try:
        platforms = set()
        platform_counts = {}

        for course in COURSES_DATA:
            platform = course.get('platform', '').strip()
            if platform:
                platforms.add(platform)
                platform_counts[platform] = platform_counts.get(platform, 0) + 1

        # Create sorted list with course counts
        platform_list = []
        for platform in sorted(platforms):
            platform_list.append({
                "platform": platform,
                "course_count": platform_counts[platform]
            })

        # Sort by course count (descending)
        platform_list.sort(key=lambda x: x['course_count'], reverse=True)

        return jsonify({
            "success": True,
            "total_platforms": len(platform_list),
            "platforms": platform_list
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get platforms: {str(e)}"
        }), 500

@course_bp.route('/recommend', methods=['POST'])
def recommend_courses():
    """
    Recommend courses based on skill gaps and user preferences

    Request Body:
    {
        "skill_gaps": ["python", "aws", "react"],
        "current_skills": ["javascript", "html"],
        "preferences": {
            "max_price": 50,
            "preferred_platforms": ["Udemy", "Coursera"],
            "preferred_level": "beginner",
            "learning_style": "video"
        }
    }

    Returns:
    JSON response with personalized course recommendations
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
        preferences = data.get('preferences', {})

        if not skill_gaps:
            return jsonify({
                "success": True,
                "message": "No skill gaps provided",
                "recommendations": []
            })

        recommendations = []

        for skill in skill_gaps:
            skill_lower = skill.lower()

            # Find courses for this skill
            matching_courses = []
            for course in COURSES_DATA:
                course_skill = course.get('skill', '').lower()

                if skill_lower in course_skill or course_skill in skill_lower:
                    # Apply preference filters
                    if preferences.get('max_price'):
                        try:
                            price = float(course.get('price', 0))
                            if price > preferences['max_price']:
                                continue
                        except ValueError:
                            continue

                    if preferences.get('preferred_platforms'):
                        if course.get('platform', '') not in preferences['preferred_platforms']:
                            continue

                    if preferences.get('preferred_level'):
                        if course.get('level', '').lower() != preferences['preferred_level'].lower():
                            continue

                    matching_courses.append(course)

            # Sort and limit courses for this skill
            matching_courses.sort(
                key=lambda x: (-float(x.get('rating', 0)), float(x.get('price', 0)))
            )

            # Take top 3 courses for each skill
            top_courses = matching_courses[:3]

            for i, course in enumerate(top_courses):
                recommendations.append({
                    "skill": skill,
                    "title": course.get('title', ''),
                    "platform": course.get('platform', ''),
                    "url": course.get('url', ''),
                    "rating": float(course.get('rating', 0)),
                    "duration": course.get('duration', ''),
                    "level": course.get('level', ''),
                    "price": float(course.get('price', 0)),
                    "priority": "high" if i == 0 else "medium" if i == 1 else "low",
                    "recommendation_reason": f"Directly addresses your {skill} skill gap"
                })

        # Sort recommendations by priority and rating
        priority_order = {"high": 3, "medium": 2, "low": 1}
        recommendations.sort(
            key=lambda x: (priority_order.get(x['priority'], 0), -x['rating']),
            reverse=True
        )

        return jsonify({
            "success": True,
            "skill_gaps_analyzed": len(skill_gaps),
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to generate recommendations: {str(e)}"
        }), 500

def calculate_recommendation_score(course: Dict[str, Any], target_skill: str) -> float:
    """
    Calculate recommendation score for a course based on various factors

    Args:
        course: Course data
        target_skill: Target skill

    Returns:
    Recommendation score (0-100)
    """
    try:
        score = 0

        # Base score from rating (0-50 points)
        rating = float(course.get('rating', 0))
        score += (rating / 5.0) * 50

        # Skill match bonus (0-20 points)
        course_skill = course.get('skill', '').lower()
        if course_skill == target_skill.lower():
            score += 20
        elif target_skill.lower() in course_skill:
            score += 15

        # Price consideration (0-15 points) - lower is better
        try:
            price = float(course.get('price', 0))
            if price == 0:
                score += 15  # Free courses get bonus
            elif price <= 20:
                score += 10
            elif price <= 50:
                score += 5
        except ValueError:
            score += 5  # Default for missing price

        # Platform bonus (0-15 points)
        platform = course.get('platform', '').lower()
        if any(p in platform for p in ['coursera', 'edx', 'mit', 'stanford']):
            score += 15  # Academic platforms
        elif any(p in platform for p in ['udemy', 'linkedin learning']):
            score += 10  # Professional platforms
        else:
            score += 5   # Other platforms

        return min(score, 100)

    except Exception:
        return 50  # Default score
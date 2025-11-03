"""
Market Trends API for Dynamic AI Resume Builder Upskilling Engine
Handles trending skills analysis and market insights
"""

from flask import Blueprint, request, jsonify
import json
import os

trends_bp = Blueprint('trends', __name__)

# Static trending skills data (in production, would be dynamic from market analysis)
TRENDING_SKILLS = {
    "web-development": [
        {"skill": "Next.js", "trend_score": 92, "growth_rate": "+15%", "job_postings": 12000},
        {"skill": "TypeScript", "trend_score": 89, "growth_rate": "+12%", "job_postings": 18000},
        {"skill": "Tailwind CSS", "trend_score": 85, "growth_rate": "+18%", "job_postings": 8000},
        {"skill": "React", "trend_score": 88, "growth_rate": "+8%", "job_postings": 25000},
        {"skill": "GraphQL", "trend_score": 76, "growth_rate": "+10%", "job_postings": 6000}
    ],
    "backend": [
        {"skill": "Python", "trend_score": 91, "growth_rate": "+10%", "job_postings": 30000},
        {"skill": "Node.js", "trend_score": 87, "growth_rate": "+9%", "job_postings": 22000},
        {"skill": "Go", "trend_score": 78, "growth_rate": "+20%", "job_postings": 5000},
        {"skill": "Docker", "trend_score": 84, "growth_rate": "+14%", "job_postings": 15000},
        {"skill": "Kubernetes", "trend_score": 82, "growth_rate": "+16%", "job_postings": 12000}
    ],
    "cloud": [
        {"skill": "AWS", "trend_score": 93, "growth_rate": "+11%", "job_postings": 35000},
        {"skill": "Azure", "trend_score": 85, "growth_rate": "+13%", "job_postings": 20000},
        {"skill": "Google Cloud", "trend_score": 78, "growth_rate": "+15%", "job_postings": 10000},
        {"skill": "Terraform", "trend_score": 81, "growth_rate": "+18%", "job_postings": 8000},
        {"skill": "Serverless", "trend_score": 79, "growth_rate": "+12%", "job_postings": 9000}
    ],
    "data-science": [
        {"skill": "Machine Learning", "trend_score": 90, "growth_rate": "+14%", "job_postings": 18000},
        {"skill": "TensorFlow", "trend_score": 83, "growth_rate": "+9%", "job_postings": 7000},
        {"skill": "PyTorch", "trend_score": 80, "growth_rate": "+16%", "job_postings": 6000},
        {"skill": "Data Engineering", "trend_score": 86, "growth_rate": "+12%", "job_postings": 12000},
        {"skill": "MLOps", "trend_score": 77, "growth_rate": "+22%", "job_postings": 4000}
    ],
    "mobile": [
        {"skill": "React Native", "trend_score": 82, "growth_rate": "+8%", "job_postings": 9000},
        {"skill": "Flutter", "trend_score": 79, "growth_rate": "+17%", "job_postings": 7000},
        {"skill": "Swift", "trend_score": 75, "growth_rate": "+5%", "job_postings": 8000},
        {"skill": "Kotlin", "trend_score": 74, "growth_rate": "+7%", "job_postings": 6000}
    ]
}

# Adjacent skills mapping
ADJACENT_SKILLS = {
    "javascript": ["typescript", "react", "node.js", "vue"],
    "python": ["django", "flask", "machine learning", "data science"],
    "react": ["next.js", "react native", "redux", "typescript"],
    "aws": ["docker", "kubernetes", "terraform", "serverless"],
    "sql": ["postgresql", "mongodb", "data engineering", "bi tools"],
    "java": ["spring", "kotlin", "android development", "microservices"]
}

@trends_bp.route('/skills', methods=['GET'])
def get_trending_skills():
    """
    Get trending skills by domain

    Query Parameters:
    - domain: Domain to filter by (web-development, backend, cloud, data-science, mobile)
    - limit: Maximum number of results (default: 5)

    Returns:
    JSON response with trending skills
    """
    try:
        domain = request.args.get('domain', '').lower()
        limit = int(request.args.get('limit', 5))

        if domain and domain in TRENDING_SKILLS:
            trending_data = TRENDING_SKILLS[domain][:limit]
            return jsonify({
                "success": True,
                "domain": domain,
                "trending_skills": trending_data
            })
        elif domain:
            return jsonify({
                "error": "Not found",
                "message": f"Domain '{domain}' not found. Available domains: {list(TRENDING_SKILLS.keys())}"
            }), 404
        else:
            # Return all domains
            return jsonify({
                "success": True,
                "available_domains": list(TRENDING_SKILLS.keys()),
                "trending_skills": TRENDING_SKILLS
            })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get trending skills: {str(e)}"
        }), 500

@trends_bp.route('/adjacent', methods=['GET'])
def get_adjacent_skills():
    """
    Get adjacent/related skills for a given skill

    Query Parameters:
    - skill: Base skill to find adjacent skills for

    Returns:
    JSON response with adjacent skills
    """
    try:
        skill = request.args.get('skill', '').lower()

        if not skill:
            return jsonify({
                "error": "Bad request",
                "message": "Skill parameter is required"
            }), 400

        adjacent_skills = ADJACENT_SKILLS.get(skill, [])

        # Enhance with trending information
        enhanced_adjacent = []
        for adjacent_skill in adjacent_skills:
            # Find trending info for this skill
            trend_info = find_trend_info(adjacent_skill)
            enhanced_adjacent.append({
                "skill": adjacent_skill,
                "relationship": f"Complementary to {skill}",
                "trend_score": trend_info.get("trend_score", 70),
                "growth_rate": trend_info.get("growth_rate", "+5%"),
                "reason": f"Often used together with {skill} in modern development"
            })

        return jsonify({
            "success": True,
            "base_skill": skill,
            "adjacent_skills": enhanced_adjacent
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to get adjacent skills: {str(e)}"
        }), 500

@trends_bp.route('/compare', methods=['POST'])
def compare_skill_trends():
    """
    Compare trends between multiple skills

    Request Body:
    {
        "skills": ["react", "vue", "angular"],
        "domains": ["web-development", "mobile"]
    }

    Returns:
    JSON response with skill trend comparison
    """
    try:
        data = request.get_json()

        if not data or 'skills' not in data:
            return jsonify({
                "error": "Bad request",
                "message": "skills field is required"
            }), 400

        skills = data.get('skills', [])
        domains = data.get('domains', list(TRENDING_SKILLS.keys()))

        comparison = []
        for skill in skills:
            skill_lower = skill.lower()
            trend_data = find_trend_info(skill_lower)

            comparison.append({
                "skill": skill,
                "trend_score": trend_data.get("trend_score", 70),
                "growth_rate": trend_data.get("growth_rate", "+5%"),
                "job_postings": trend_data.get("job_postings", 5000),
                "domains_present": [domain for domain in domains
                                  if skill_lower in [s["skill"].lower() for s in TRENDING_SKILLS.get(domain, [])]]
            })

        # Sort by trend score
        comparison.sort(key=lambda x: x["trend_score"], reverse=True)

        return jsonify({
            "success": True,
            "skills_compared": len(skills),
            "comparison": comparison
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to compare skill trends: {str(e)}"
        }), 500

@trends_bp.route('/market-analysis', methods=['POST'])
def get_market_analysis():
    """
    Get comprehensive market analysis for user's skills

    Request Body:
    {
        "current_skills": ["javascript", "react", "node.js"],
        "target_skills": ["python", "aws"],
        "target_role": "Full Stack Developer"
    }

    Returns:
    JSON response with market analysis
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "Bad request",
                "message": "Request body is required"
            }), 400

        current_skills = data.get('current_skills', [])
        target_skills = data.get('target_skills', [])
        target_role = data.get('target_role', 'Software Developer')

        # Analyze current skills market position
        current_analysis = analyze_skills_market_position(current_skills)

        # Analyze target skills market position
        target_analysis = analyze_skills_market_position(target_skills)

        # Generate recommendations
        recommendations = generate_market_recommendations(
            current_skills, target_skills, current_analysis, target_analysis
        )

        return jsonify({
            "success": True,
            "target_role": target_role,
            "current_skills_analysis": current_analysis,
            "target_skills_analysis": target_analysis,
            "market_recommendations": recommendations
        })

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "message": f"Failed to generate market analysis: {str(e)}"
        }), 500

def find_trend_info(skill: str) -> Dict[str, Any]:
    """
    Find trend information for a skill across all domains

    Args:
        skill: Skill to search for

    Returns:
    Trend information dictionary
    """
    skill_lower = skill.lower()

    for domain, skills_list in TRENDING_SKILLS.items():
        for skill_data in skills_list:
            if skill_data["skill"].lower() == skill_lower:
                return skill_data

    # Return default trend info if not found
    return {
        "trend_score": 70,
        "growth_rate": "+5%",
        "job_postings": 5000
    }

def analyze_skills_market_position(skills: List[str]) -> Dict[str, Any]:
    """
    Analyze market position for a list of skills

    Args:
        skills: List of skills to analyze

    Returns:
    Market position analysis
    """
    if not skills:
        return {
            "overall_score": 0,
            "total_job_postings": 0,
            "average_growth_rate": "0%",
            "market_strength": "weak"
        }

    total_score = 0
    total_postings = 0
    growth_rates = []

    for skill in skills:
        trend_info = find_trend_info(skill.lower())
        total_score += trend_info["trend_score"]
        total_postings += trend_info["job_postings"]
        growth_rates.append(int(trend_info["growth_rate"].replace("+", "").replace("%", "")))

    average_score = total_score / len(skills)
    average_growth = sum(growth_rates) / len(growth_rates)

    # Determine market strength
    if average_score >= 85:
        market_strength = "excellent"
    elif average_score >= 75:
        market_strength = "strong"
    elif average_score >= 65:
        market_strength = "moderate"
    else:
        market_strength = "weak"

    return {
        "overall_score": round(average_score, 1),
        "total_job_postings": total_postings,
        "average_growth_rate": f"+{round(average_growth)}%",
        "market_strength": market_strength,
        "skills_analyzed": len(skills)
    }

def generate_market_recommendations(
    current_skills: List[str],
    target_skills: List[str],
    current_analysis: Dict[str, Any],
    target_analysis: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Generate market-based recommendations

    Args:
        current_skills: User's current skills
        target_skills: Target skills to learn
        current_analysis: Market analysis of current skills
        target_analysis: Market analysis of target skills

    Returns:
    List of recommendations
    """
    recommendations = []

    # Compare market positions
    score_improvement = target_analysis["overall_score"] - current_analysis["overall_score"]

    if score_improvement > 10:
        recommendations.append({
            "type": "market_opportunity",
            "priority": "high",
            "title": "Strong Market Opportunity",
            "description": f"Learning your target skills could improve your market position by {round(score_improvement)} points",
            "action": "Focus on completing your learning path to maximize market value"
        })

    # Identify highest growth skills
    if target_skills:
        highest_growth_skill = max(target_skills, key=lambda s: find_trend_info(s.lower())["trend_score"])
        trend_info = find_trend_info(highest_growth_skill.lower())

        recommendations.append({
            "type": "growth_focus",
            "priority": "medium",
            "title": f"Focus on {highest_growth_skill}",
            "description": f"{highest_growth_skill} has {trend_info['growth_rate']} growth with {trend_info['job_postings']} job postings",
            "action": f"Prioritize learning {highest_growth_skill} for maximum market impact"
        })

    # Adjacent skill suggestions
    for skill in current_skills:
        adjacent = ADJACENT_SKILLS.get(skill.lower(), [])
        if adjacent and len(adjacent) > 0:
            next_skill = adjacent[0]
            recommendations.append({
                "type": "skill_expansion",
                "priority": "low",
                "title": f"Expand with {next_skill}",
                "description": f"Build on your {skill} knowledge by learning {next_skill}",
                "action": f"Consider adding {next_skill} to your learning plan"
            })

    return recommendations
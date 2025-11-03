"""
Skill Gap Analyzer Service for Dynamic AI Resume Builder
Handles comparison between resume skills and job description requirements
"""

from typing import Dict, Any, List, Set, Tuple
from collections import Counter, defaultdict
import asyncio

class GapAnalyzerService:
    """
    Service for analyzing skill gaps between resumes and job descriptions
    """

    def __init__(self):
        # Skill importance weights
        self.importance_weights = {
            "must_have": 1.0,
            "nice_to_have": 0.6,
            "mentioned": 0.3
        }

        # Skill category weights
        self.category_weights = {
            "technical": 1.0,
            "tools": 0.8,
            "soft_skills": 0.6
        }

        # Experience level skill expectations
        self.experience_skill_expectations = {
            "entry": {"technical_skills_min": 3, "total_skills_min": 5},
            "mid": {"technical_skills_min": 5, "total_skills_min": 8},
            "senior": {"technical_skills_min": 8, "total_skills_min": 12},
            "executive": {"technical_skills_min": 5, "total_skills_min": 10}  # More focus on soft skills
        }

    async def analyze_skill_gap(
        self,
        resume_data: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform comprehensive skill gap analysis

        Args:
            resume_data: Master resume data
            job_description_data: Job description with extracted skills

        Returns:
            Comprehensive skill gap analysis
        """
        try:
            # Extract skills from resume
            resume_skills = self._extract_resume_skills(resume_data)

            # Extract requirements from job description
            jd_requirements = self._extract_jd_requirements(job_description_data)

            # Calculate skill matches and gaps
            skill_analysis = await self._analyze_skill_matches(resume_skills, jd_requirements)

            # Calculate gap severity and priority
            gap_analysis = await self._calculate_gap_severity(skill_analysis, job_description_data)

            # Generate improvement suggestions
            improvement_suggestions = await self._generate_improvement_suggestions(
                skill_analysis, gap_analysis, job_description_data
            )

            # Calculate overall compatibility score
            compatibility_score = await self._calculate_compatibility_score(skill_analysis, gap_analysis)

            return {
                "skill_matches": skill_analysis["matches"],
                "skill_gaps": skill_analysis["gaps"],
                "gap_analysis": gap_analysis,
                "improvement_suggestions": improvement_suggestions,
                "compatibility_score": compatibility_score,
                "summary": {
                    "total_resume_skills": len(resume_skills["all"]),
                    "total_required_skills": len(jd_requirements["all"]),
                    "matched_skills": len(skill_analysis["matches"]),
                    "missing_skills": len(skill_analysis["gaps"]),
                    "gap_percentage": (len(skill_analysis["gaps"]) / max(len(jd_requirements["all"]), 1)) * 100
                }
            }

        except Exception as e:
            raise Exception(f"Skill gap analysis failed: {str(e)}")

    async def get_gap_summary(
        self,
        resume_data: Dict[str, Any],
        jd_skills: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Get quick summary of skill gaps

        Args:
            resume_data: Resume data
            jd_skills: Job description skills

        Returns:
            Quick gap summary
        """
        try:
            resume_skills = self._extract_resume_skills(resume_data)
            jd_requirements = {
                "all": jd_skills.get("technical_skills", []),
                "must_have": jd_skills.get("skill_mentions", {}).get("must_have", []),
                "nice_to_have": jd_skills.get("skill_mentions", {}).get("nice_to_have", [])
            }

            skill_analysis = await self._analyze_skill_matches(resume_skills, jd_requirements)

            return {
                "total_required": len(jd_requirements["all"]),
                "matched": len(skill_analysis["matches"]),
                "missing": len(skill_analysis["gaps"]),
                "match_rate": (len(skill_analysis["matches"]) / max(len(jd_requirements["all"]), 1)) * 100,
                "critical_gaps": [gap for gap in skill_analysis["gaps"] if gap.get("priority") == "high"],
                "critical_gaps_count": len([gap for gap in skill_analysis["gaps"] if gap.get("priority") == "high"])
            }

        except Exception as e:
            raise Exception(f"Gap summary generation failed: {str(e)}")

    async def get_improvement_recommendations(
        self,
        resume_data: Dict[str, Any],
        job_description_data: Dict[str, Any],
        priority_only: bool = False
    ) -> Dict[str, Any]:
        """
        Get detailed improvement recommendations

        Args:
            resume_data: Resume data
            job_description_data: Job description data
            priority_only: Return only high-priority recommendations

        Returns:
            Improvement recommendations
        """
        try:
            resume_skills = self._extract_resume_skills(resume_data)
            jd_requirements = self._extract_jd_requirements(job_description_data)

            skill_analysis = await self._analyze_skill_matches(resume_skills, jd_requirements)
            gap_analysis = await self._calculate_gap_severity(skill_analysis, job_description_data)

            recommendations = await self._generate_improvement_suggestions(
                skill_analysis, gap_analysis, job_description_data
            )

            if priority_only:
                recommendations["high_priority"] = [
                    rec for rec in recommendations.get("all", [])
                    if rec.get("priority") == "high"
                ]
                recommendations["medium_priority"] = []
                recommendations["low_priority"] = []
            else:
                # Categorize by priority
                recommendations["high_priority"] = [
                    rec for rec in recommendations.get("all", [])
                    if rec.get("priority") == "high"
                ]
                recommendations["medium_priority"] = [
                    rec for rec in recommendations.get("all", [])
                    if rec.get("priority") == "medium"
                ]
                recommendations["low_priority"] = [
                    rec for rec in recommendations.get("all", [])
                    if rec.get("priority") == "low"
                ]

            return recommendations

        except Exception as e:
            raise Exception(f"Improvement recommendations failed: {str(e)}")

    async def compare_multiple_jds(
        self,
        resume_data: Dict[str, Any],
        job_descriptions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Compare resume against multiple job descriptions

        Args:
            resume_data: Resume data
            job_descriptions: List of job descriptions

        Returns:
            Comparative analysis
        """
        try:
            resume_skills = self._extract_resume_skills(resume_data)

            all_analyses = []
            skill_frequency = defaultdict(int)
            gap_frequency = defaultdict(int)

            for jd in job_descriptions:
                jd_requirements = self._extract_jd_requirements(jd)
                skill_analysis = await self._analyze_skill_matches(resume_skills, jd_requirements)

                # Track skill frequency across all JDs
                for skill in jd_requirements["all"]:
                    skill_frequency[skill] += 1

                # Track gap frequency
                for gap in skill_analysis["gaps"]:
                    gap_frequency[gap["skill"]] += 1

                all_analyses.append({
                    "jd_id": jd["id"],
                    "title": jd["title"],
                    "matched_skills": len(skill_analysis["matches"]),
                    "missing_skills": len(skill_analysis["gaps"]),
                    "match_rate": (len(skill_analysis["matches"]) / max(len(jd_requirements["all"]), 1)) * 100,
                    "critical_gaps": [gap["skill"] for gap in skill_analysis["gaps"] if gap.get("priority") == "high"]
                })

            # Find common skills and gaps
            total_jds = len(job_descriptions)
            common_required_skills = {skill: count for skill, count in skill_frequency.items() if count >= total_jds * 0.5}
            common_gaps = {skill: count for skill, count in gap_frequency.items() if count >= total_jds * 0.3}

            return {
                "individual_analyses": all_analyses,
                "summary": {
                    "total_jds_analyzed": total_jds,
                    "average_match_rate": sum(analysis["match_rate"] for analysis in all_analyses) / total_jds,
                    "best_match": max(all_analyses, key=lambda x: x["match_rate"]),
                    "worst_match": min(all_analyses, key=lambda x: x["match_rate"])
                },
                "insights": {
                    "common_required_skills": dict(sorted(common_required_skills.items(), key=lambda x: x[1], reverse=True)),
                    "common_skill_gaps": dict(sorted(common_gaps.items(), key=lambda x: x[1], reverse=True)),
                    "recommended_focus_skills": list(common_gaps.keys())[:5]  # Top 5 most common gaps
                }
            }

        except Exception as e:
            raise Exception(f"Multiple JD comparison failed: {str(e)}")

    def _extract_resume_skills(self, resume_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Extract skills from resume data

        Args:
            resume_data: Resume data

        Returns:
            Extracted skills by category
        """
        skills_section = resume_data.get("skills", {})

        return {
            "technical": skills_section.get("technical", []),
            "tools": skills_section.get("tools", []),
            "soft_skills": skills_section.get("soft_skills", []),
            "all": (
                skills_section.get("technical", []) +
                skills_section.get("tools", []) +
                skills_section.get("soft_skills", [])
            )
        }

    def _extract_jd_requirements(self, job_description_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Extract skill requirements from job description

        Args:
            job_description_data: Job description data

        Returns:
            Skill requirements by importance
        """
        extracted_skills = job_description_data.get("extracted_skills", {})

        all_skills = extracted_skills.get("technical_skills", [])
        must_have = extracted_skills.get("skill_mentions", {}).get("must_have_skills", [])
        nice_to_have = extracted_skills.get("skill_mentions", {}).get("nice_to_have_skills", [])

        return {
            "all": all_skills,
            "must_have": must_have,
            "nice_to_have": nice_to_have
        }

    async def _analyze_skill_matches(
        self,
        resume_skills: Dict[str, List[str]],
        jd_requirements: Dict[str, List[str]]
    ) -> Dict[str, Any]:
        """
        Analyze skill matches between resume and job description

        Args:
            resume_skills: Resume skills by category
            jd_requirements: Job description requirements

        Returns:
            Skill match analysis
        """
        resume_skill_set = set(skill.lower() for skill in resume_skills["all"])
        jd_skill_set = set(skill.lower() for skill in jd_requirements["all"])

        # Find matches and gaps
        matched_skills = resume_skill_set.intersection(jd_skill_set)
        missing_skills = jd_skill_set.difference(resume_skill_set)

        # Categorize matches and gaps
        matches = []
        for skill in matched_skills:
            # Find original skill name (preserve case)
            original_skill = next(
                (s for s in resume_skills["all"] if s.lower() == skill),
                skill
            )

            importance = "mentioned"
            if skill in [s.lower() for s in jd_requirements["must_have"]]:
                importance = "must_have"
            elif skill in [s.lower() for s in jd_requirements["nice_to_have"]]:
                importance = "nice_to_have"

            matches.append({
                "skill": original_skill,
                "importance": importance,
                "category": self._get_skill_category(original_skill, resume_skills)
            })

        gaps = []
        for skill in missing_skills:
            # Find original skill name (preserve case)
            original_skill = next(
                (s for s in jd_requirements["all"] if s.lower() == skill),
                skill
            )

            importance = "mentioned"
            if skill in [s.lower() for s in jd_requirements["must_have"]]:
                importance = "must_have"
            elif skill in [s.lower() for s in jd_requirements["nice_to_have"]]:
                importance = "nice_to_have"

            gaps.append({
                "skill": original_skill,
                "importance": importance,
                "category": self._get_skill_category(original_skill, jd_requirements),
                "priority": self._calculate_gap_priority(importance, original_skill)
            })

        return {
            "matches": sorted(matches, key=lambda x: (x["importance"], x["skill"])),
            "gaps": sorted(gaps, key=lambda x: (x["priority"], x["importance"]), reverse=True)
        }

    async def _calculate_gap_severity(
        self,
        skill_analysis: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate severity of skill gaps

        Args:
            skill_analysis: Skill match analysis
            job_description_data: Job description data

        Returns:
            Gap severity analysis
        """
        gaps = skill_analysis["gaps"]
        experience_level = job_description_data.get("experience_level", "mid")

        # Count gaps by importance and priority
        must_have_gaps = [gap for gap in gaps if gap["importance"] == "must_have"]
        nice_to_have_gaps = [gap for gap in gaps if gap["importance"] == "nice_to_have"]
        high_priority_gaps = [gap for gap in gaps if gap["priority"] == "high"]

        # Calculate gap severity score
        severity_score = 0
        for gap in gaps:
            weight = self.importance_weights.get(gap["importance"], 0.3)
            category_weight = self.category_weights.get(gap["category"], 0.8)
            severity_score += weight * category_weight

        # Normalize score
        max_possible_score = len(gaps) * 1.0  # Maximum weight is 1.0
        normalized_severity = (severity_score / max_possible_score) if max_possible_score > 0 else 0

        # Determine overall severity level
        if normalized_severity >= 0.7:
            severity_level = "high"
        elif normalized_severity >= 0.4:
            severity_level = "medium"
        else:
            severity_level = "low"

        return {
            "severity_score": round(normalized_severity, 2),
            "severity_level": severity_level,
            "gap_counts": {
                "total": len(gaps),
                "must_have": len(must_have_gaps),
                "nice_to_have": len(nice_to_have_gaps),
                "high_priority": len(high_priority_gaps)
            },
            "critical_gaps": high_priority_gaps[:5],  # Top 5 critical gaps
            "experience_level_match": self._check_experience_level_match(
                skill_analysis, experience_level
            )
        }

    async def _generate_improvement_suggestions(
        self,
        skill_analysis: Dict[str, Any],
        gap_analysis: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate improvement suggestions

        Args:
            skill_analysis: Skill match analysis
            gap_analysis: Gap severity analysis
            job_description_data: Job description data

        Returns:
            Improvement suggestions
        """
        suggestions = []

        # Address critical gaps first
        for gap in gap_analysis["critical_gaps"]:
            suggestions.append({
                "type": "skill_acquisition",
                "skill": gap["skill"],
                "priority": "high",
                "category": gap["category"],
                "suggestion": f"Learn {gap['skill']} - this is a critical requirement for the position",
                "estimated_effort": self._estimate_learning_effort(gap["skill"], gap["category"]),
                "resources": self._suggest_learning_resources(gap["skill"])
            })

        # Suggest experience improvements
        if gap_analysis["experience_level_match"]["needs_improvement"]:
            suggestions.append({
                "type": "experience_enhancement",
                "priority": "medium",
                "suggestion": gap_analysis["experience_level_match"]["suggestion"],
                "estimated_effort": "3-6 months"
            })

        # Suggest resume optimization
        matched_skills = [match["skill"] for match in skill_analysis["matches"]]
        if matched_skills:
            suggestions.append({
                "type": "resume_optimization",
                "priority": "medium",
                "suggestion": f"Highlight your existing skills: {', '.join(matched_skills[:5])}",
                "estimated_effort": "1-2 hours"
            })

        return {
            "all": suggestions,
            "total_suggestions": len(suggestions),
            "high_priority_count": len([s for s in suggestions if s["priority"] == "high"]),
            "medium_priority_count": len([s for s in suggestions if s["priority"] == "medium"]),
            "low_priority_count": len([s for s in suggestions if s["priority"] == "low"])
        }

    async def _calculate_compatibility_score(
        self,
        skill_analysis: Dict[str, Any],
        gap_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate overall compatibility score

        Args:
            skill_analysis: Skill match analysis
            gap_analysis: Gap severity analysis

        Returns:
            Compatibility score details
        """
        total_required = len(skill_analysis["matches"]) + len(skill_analysis["gaps"])
        if total_required == 0:
            return {"score": 0, "grade": "F", "assessment": "No clear requirements found"}

        # Calculate skill match percentage
        skill_match_percentage = (len(skill_analysis["matches"]) / total_required) * 100

        # Adjust for gap severity
        severity_penalty = gap_analysis["severity_score"] * 20  # Max 20 point penalty

        # Calculate final score
        final_score = max(0, skill_match_percentage - severity_penalty)

        # Determine grade
        if final_score >= 90:
            grade = "A+"
            assessment = "Excellent match - strong candidate"
        elif final_score >= 80:
            grade = "A"
            assessment = "Very good match - qualified candidate"
        elif final_score >= 70:
            grade = "B"
            assessment = "Good match - some skill gaps to address"
        elif final_score >= 60:
            grade = "C"
            assessment = "Fair match - significant skill development needed"
        else:
            grade = "D"
            assessment = "Poor match - major skill gaps to address"

        return {
            "score": round(final_score, 1),
            "grade": grade,
            "assessment": assessment,
            "breakdown": {
                "skill_match_percentage": round(skill_match_percentage, 1),
                "severity_penalty": round(severity_penalty, 1),
                "matched_skills_count": len(skill_analysis["matches"]),
                "missing_skills_count": len(skill_analysis["gaps"])
            }
        }

    def _get_skill_category(self, skill: str, skills_dict: Dict[str, List[str]]) -> str:
        """
        Determine category of a skill

        Args:
            skill: Skill name
            skills_dict: Skills dictionary by category

        Returns:
            Skill category
        """
        skill_lower = skill.lower()

        for category, skill_list in skills_dict.items():
            if category == "all":
                continue
            if any(skill_lower == s.lower() for s in skill_list):
                return category

        return "technical"  # Default category

    def _calculate_gap_priority(self, importance: str, skill: str) -> str:
        """
        Calculate priority level for a skill gap

        Args:
            importance: Importance level (must_have, nice_to_have, mentioned)
            skill: Skill name

        Returns:
            Priority level (high, medium, low)
        """
        if importance == "must_have":
            return "high"
        elif importance == "nice_to_have":
            return "medium"
        else:
            return "low"

    def _check_experience_level_match(
        self,
        skill_analysis: Dict[str, Any],
        required_level: str
    ) -> Dict[str, Any]:
        """
        Check if experience level matches requirements

        Args:
            skill_analysis: Skill analysis
            required_level: Required experience level

        Returns:
            Experience level match analysis
        """
        expectations = self.experience_skill_expectations.get(required_level, {})
        total_skills = len(skill_analysis["matches"]) + len(skill_analysis["gaps"])

        meets_technical_minimum = len(skill_analysis["matches"]) >= expectations.get("technical_skills_min", 0)
        meets_total_minimum = total_skills >= expectations.get("total_skills_min", 0)

        if meets_technical_minimum and meets_total_minimum:
            return {"needs_improvement": False, "match_level": "good"}
        elif meets_technical_minimum:
            return {
                "needs_improvement": True,
                "match_level": "partial",
                "suggestion": f"Consider gaining more diverse experience to meet {required_level} level expectations"
            }
        else:
            return {
                "needs_improvement": True,
                "match_level": "insufficient",
                "suggestion": f"Significant skill development needed for {required_level} level position"
            }

    def _estimate_learning_effort(self, skill: str, category: str) -> str:
        """
        Estimate learning effort for a skill

        Args:
            skill: Skill name
            category: Skill category

        Returns:
            Estimated effort
        """
        effort_estimates = {
            "technical": "2-8 weeks",
            "tools": "1-4 weeks",
            "soft_skills": "4-12 weeks"
        }
        return effort_estimates.get(category, "4-8 weeks")

    def _suggest_learning_resources(self, skill: str) -> List[str]:
        """
        Suggest learning resources for a skill

        Args:
            skill: Skill name

        Returns:
            List of learning resources
        """
        # This would integrate with the upskilling service
        # For now, provide generic suggestions
        return [
            f"Online courses for {skill}",
            f"{skill} documentation and tutorials",
            f"Practice projects using {skill}",
            f"Community forums and groups for {skill}"
        ]
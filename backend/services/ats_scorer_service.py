"""
ATS Scorer Service for Dynamic AI Resume Builder
Handles ATS (Applicant Tracking System) scoring and optimization analysis
"""

import re
from typing import Dict, Any, List, Tuple
from collections import Counter
import asyncio

class ATSScorerService:
    """
    Service for calculating ATS scores and providing optimization suggestions
    """

    def __init__(self):
        # ATS scoring weights
        self.scoring_weights = {
            "keyword_density": 0.35,    # Keyword match density
            "skills_coverage": 0.30,    # Skills requirement coverage
            "experience_relevance": 0.20,  # Experience relevance
            "format_compliance": 0.15   # Resume format compliance
        }

        # Format compliance rules
        self.format_rules = {
            "single_column": True,      # Prefer single column layout
            "no_tables": True,          # Avoid tables
            "standard_fonts": True,     # Use standard fonts
            "bullet_points": True,      # Use bullet points for experience
            "contact_info": True,       # Clear contact information
            "length_limits": True       # Appropriate length (1-2 pages)
        }

        # Keyword importance levels
        self.keyword_importance = {
            "must_have": 1.0,
            "nice_to_have": 0.7,
            "mentioned": 0.4
        }

    async def calculate_ats_score(
        self,
        resume_data: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive ATS score

        Args:
            resume_data: Resume data
            job_description_data: Job description data

        Returns:
            Detailed ATS score analysis
        """
        try:
            # Calculate individual scoring components
            keyword_score = await self._calculate_keyword_density(resume_data, job_description_data)
            skills_score = await self._calculate_skills_coverage(resume_data, job_description_data)
            experience_score = await self._calculate_experience_relevance(resume_data, job_description_data)
            format_score = await self._calculate_format_compliance(resume_data)

            # Calculate weighted overall score
            overall_score = (
                keyword_score["score"] * self.scoring_weights["keyword_density"] +
                skills_score["score"] * self.scoring_weights["skills_coverage"] +
                experience_score["score"] * self.scoring_weights["experience_relevance"] +
                format_score["score"] * self.scoring_weights["format_compliance"]
            )

            # Generate score breakdown
            score_breakdown = {
                "keyword_density": keyword_score,
                "skills_coverage": skills_score,
                "experience_relevance": experience_score,
                "format_compliance": format_score
            }

            # Determine grade and assessment
            grade_info = self._determine_grade(overall_score)

            return {
                "overall_score": round(overall_score, 2),
                "grade": grade_info["grade"],
                "assessment": grade_info["assessment"],
                "score_breakdown": score_breakdown,
                "scoring_weights": self.scoring_weights,
                "detailed_analysis": {
                    "total_keywords_found": keyword_score["keywords_found"],
                    "total_skills_matched": skills_score["skills_matched"],
                    "experience_relevance_level": experience_score["relevance_level"],
                    "format_issues": format_score["issues"]
                }
            }

        except Exception as e:
            raise Exception(f"ATS scoring failed: {str(e)}")

    async def get_optimization_suggestions(
        self,
        resume_data: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Get ATS optimization suggestions

        Args:
            resume_data: Resume data
            job_description_data: Job description data

        Returns:
            Optimization suggestions
        """
        try:
            # Calculate scores to identify improvement areas
            keyword_score = await self._calculate_keyword_density(resume_data, job_description_data)
            skills_score = await self._calculate_skills_coverage(resume_data, job_description_data)
            experience_score = await self._calculate_experience_relevance(resume_data, job_description_data)
            format_score = await self._calculate_format_compliance(resume_data)

            suggestions = []

            # Keyword optimization suggestions
            if keyword_score["score"] < 80:
                missing_keywords = keyword_score.get("missing_keywords", [])
                if missing_keywords:
                    suggestions.append({
                        "category": "keyword_optimization",
                        "priority": "high",
                        "suggestion": f"Add these important keywords: {', '.join(missing_keywords[:5])}",
                        "impact": "high",
                        "effort": "low"
                    })

            # Skills optimization suggestions
            if skills_score["score"] < 70:
                missing_skills = skills_score.get("missing_skills", [])
                if missing_skills:
                    suggestions.append({
                        "category": "skills_optimization",
                        "priority": "high",
                        "suggestion": f"Highlight these missing skills: {', '.join(missing_skills[:3])}",
                        "impact": "high",
                        "effort": "medium"
                    })

            # Experience optimization suggestions
            if experience_score["score"] < 75:
                suggestions.append({
                    "category": "experience_optimization",
                    "priority": "medium",
                    "suggestion": "Rephrase experience descriptions to include more job-relevant keywords",
                    "impact": "medium",
                    "effort": "medium"
                })

            # Format optimization suggestions
            if format_score["score"] < 90:
                format_issues = format_score.get("issues", [])
                for issue in format_issues:
                    suggestions.append({
                        "category": "format_optimization",
                        "priority": "medium",
                        "suggestion": issue["suggestion"],
                        "impact": "medium",
                        "effort": "low"
                    })

            # General optimization suggestions
            suggestions.extend([
                {
                    "category": "general_optimization",
                    "priority": "low",
                    "suggestion": "Use action verbs and quantify achievements with numbers",
                    "impact": "medium",
                    "effort": "low"
                },
                {
                    "category": "general_optimization",
                    "priority": "low",
                    "suggestion": "Ensure consistent formatting and professional language",
                    "impact": "low",
                    "effort": "low"
                }
            ])

            # Prioritize suggestions
            suggestions.sort(key=lambda x: (
                {"high": 3, "medium": 2, "low": 1}[x["priority"]],
                {"high": 3, "medium": 2, "low": 1}[x["impact"]]
            ), reverse=True)

            return {
                "suggestions": suggestions,
                "total_suggestions": len(suggestions),
                "high_priority_count": len([s for s in suggestions if s["priority"] == "high"]),
                "medium_priority_count": len([s for s in suggestions if s["priority"] == "medium"]),
                "low_priority_count": len([s for s in suggestions if s["priority"] == "low"]),
                "quick_wins": [s for s in suggestions if s["effort"] == "low" and s["impact"] in ["high", "medium"]]
            }

        except Exception as e:
            raise Exception(f"Optimization suggestions failed: {str(e)}")

    async def _calculate_keyword_density(
        self,
        resume_data: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate keyword density score

        Args:
            resume_data: Resume data
            job_description_data: Job description data

        Returns:
            Keyword density score analysis
        """
        # Extract text from resume
        resume_text = self._extract_resume_text(resume_data).lower()
        jd_text = job_description_data.get("jd_text", "").lower()

        # Extract important keywords from job description
        jd_keywords = self._extract_keywords(jd_text)

        # Count keyword occurrences
        keyword_matches = 0
        found_keywords = []
        missing_keywords = []

        for keyword, importance in jd_keywords:
            if keyword in resume_text:
                keyword_matches += 1
                found_keywords.append({"keyword": keyword, "importance": importance})
                # Count occurrences for density
                occurrences = resume_text.count(keyword)
            else:
                missing_keywords.append(keyword)

        # Calculate keyword density score
        total_keywords = len(jd_keywords)
        if total_keywords == 0:
            return {"score": 100.0, "keywords_found": 0, "total_keywords": 0}

        match_rate = (keyword_matches / total_keywords) * 100

        # Weight by importance
        weighted_score = 0
        for found in found_keywords:
            weight = self.keyword_importance.get(found["importance"], 0.5)
            weighted_score += weight

        max_weighted_score = sum(self.keyword_importance.get(kw_importance, 0.5) for _, kw_importance in jd_keywords)
        final_score = (weighted_score / max_weighted_score) * 100 if max_weighted_score > 0 else 0

        return {
            "score": round(final_score, 2),
            "keywords_found": keyword_matches,
            "total_keywords": total_keywords,
            "match_rate": round(match_rate, 2),
            "found_keywords": found_keywords,
            "missing_keywords": missing_keywords
        }

    async def _calculate_skills_coverage(
        self,
        resume_data: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate skills coverage score

        Args:
            resume_data: Resume data
            job_description_data: Job description data

        Returns:
            Skills coverage score analysis
        """
        # Extract skills from resume
        resume_skills = self._extract_resume_skills(resume_data)

        # Extract required skills from job description
        jd_skills = job_description_data.get("extracted_skills", {}).get("technical_skills", [])

        if not jd_skills:
            return {"score": 100.0, "skills_matched": 0, "total_required": 0}

        # Calculate skill matches
        resume_skill_set = set(skill.lower() for skill in resume_skills)
        jd_skill_set = set(skill.lower() for skill in jd_skills)

        matched_skills = resume_skill_set.intersection(jd_skill_set)
        missing_skills = jd_skill_set.difference(resume_skill_set)

        # Calculate coverage score
        total_required = len(jd_skill_set)
        skills_matched = len(matched_skills)
        coverage_percentage = (skills_matched / total_required) * 100 if total_required > 0 else 100

        # Adjust for skill importance (must-have vs nice-to-have)
        must_have_skills = set(skill.lower() for skill in
                             job_description_data.get("extracted_skills", {})
                             .get("skill_mentions", {})
                             .get("must_have_skills", []))

        if must_have_skills:
            must_have_matched = len(resume_skill_set.intersection(must_have_skills))
            must_have_coverage = (must_have_matched / len(must_have_skills)) * 100
            # Weight must-have skills more heavily
            final_score = (coverage_percentage * 0.7 + must_have_coverage * 0.3)
        else:
            final_score = coverage_percentage

        return {
            "score": round(final_score, 2),
            "skills_matched": skills_matched,
            "total_required": total_required,
            "coverage_percentage": round(coverage_percentage, 2),
            "matched_skills": list(matched_skills),
            "missing_skills": list(missing_skills)
        }

    async def _calculate_experience_relevance(
        self,
        resume_data: Dict[str, Any],
        job_description_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate experience relevance score

        Args:
            resume_data: Resume data
            job_description_data: Job description data

        Returns:
            Experience relevance score analysis
        """
        # Extract experience from resume
        experience = resume_data.get("experience", [])
        jd_text = job_description_data.get("jd_text", "").lower()
        jd_experience_level = job_description_data.get("experience_level", "mid")

        # Calculate relevance based on keyword overlap
        relevance_score = 0
        total_relevance_points = 0

        for exp in experience:
            exp_text = f"{exp.get('title', '')} {exp.get('description', '')}".lower()

            # Count relevant keywords in experience
            relevant_keywords = 0
            for keyword in self._extract_keywords(jd_text):
                if keyword[0] in exp_text:
                    relevant_keywords += 1

            # Weight by experience duration and relevance
            exp_relevance = min(relevant_keywords / 5, 1.0)  # Cap at 1.0
            relevance_score += exp_relevance
            total_relevance_points += 1.0

        # Calculate base relevance score
        base_score = (relevance_score / max(total_relevance_points, 1)) * 100

        # Adjust for experience level match
        level_bonus = self._get_experience_level_bonus(experience, jd_experience_level)
        final_score = min(base_score + level_bonus, 100)

        # Determine relevance level
        if final_score >= 80:
            relevance_level = "high"
        elif final_score >= 60:
            relevance_level = "medium"
        else:
            relevance_level = "low"

        return {
            "score": round(final_score, 2),
            "relevance_level": relevance_level,
            "total_experience_entries": len(experience),
            "level_bonus": level_bonus
        }

    async def _calculate_format_compliance(self, resume_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate format compliance score

        Args:
            resume_data: Resume data

        Returns:
            Format compliance score analysis
        """
        compliance_score = 100
        issues = []

        # Check for contact information
        personal_info = resume_data.get("personal_info", {})
        required_contact = ["name", "email", "phone"]
        missing_contact = [field for field in required_contact if not personal_info.get(field)]

        if missing_contact:
            compliance_score -= 20
            issues.append({
                "type": "missing_contact",
                "suggestion": f"Add missing contact information: {', '.join(missing_contact)}"
            })

        # Check experience formatting (should use bullet points)
        experience = resume_data.get("experience", [])
        if experience:
            for exp in experience:
                description = exp.get("description", "")
                if not description or len(description) < 20:
                    compliance_score -= 10
                    issues.append({
                        "type": "insufficient_description",
                        "suggestion": "Add detailed descriptions for experience entries"
                    })
                    break

        # Check skills section
        skills = resume_data.get("skills", {})
        if not skills or not any(skills.values()):
            compliance_score -= 15
            issues.append({
                "type": "missing_skills",
                "suggestion": "Add a comprehensive skills section"
            })

        # Check for appropriate length (simulated)
        resume_text_length = len(self._extract_resume_text(resume_data))
        if resume_text_length < 500:  # Too short
            compliance_score -= 10
            issues.append({
                "type": "too_short",
                "suggestion": "Expand resume content to provide more detail"
            })
        elif resume_text_length > 3000:  # Too long
            compliance_score -= 5
            issues.append({
                "type": "too_long",
                "suggestion": "Consider condensing resume to 1-2 pages"
            })

        return {
            "score": max(compliance_score, 0),
            "issues": issues,
            "compliance_checks": {
                "has_contact_info": len(missing_contact) == 0,
                "has_experience": len(experience) > 0,
                "has_skills": bool(skills),
                "appropriate_length": 500 <= resume_text_length <= 3000
            }
        }

    def _extract_resume_text(self, resume_data: Dict[str, Any]) -> str:
        """
        Extract all text from resume data

        Args:
            resume_data: Resume data

        Returns:
            Combined text from all resume sections
        """
        text_parts = []

        # Personal info
        personal_info = resume_data.get("personal_info", {})
        text_parts.extend(personal_info.values())

        # Summary
        summary = resume_data.get("summary", "")
        if summary:
            text_parts.append(summary)

        # Experience
        experience = resume_data.get("experience", [])
        for exp in experience:
            text_parts.extend([
                exp.get("title", ""),
                exp.get("company", ""),
                exp.get("description", "")
            ])

        # Education
        education = resume_data.get("education", [])
        for edu in education:
            text_parts.extend([
                edu.get("degree", ""),
                edu.get("institution", "")
            ])

        # Skills
        skills = resume_data.get("skills", {})
        for skill_list in skills.values():
            if isinstance(skill_list, list):
                text_parts.extend(skill_list)

        # Projects
        projects = resume_data.get("projects", [])
        for project in projects:
            text_parts.extend([
                project.get("name", ""),
                project.get("description", "")
            ])

        return " ".join(str(part) for part in text_parts if part)

    def _extract_keywords(self, text: str) -> List[Tuple[str, str]]:
        """
        Extract important keywords from text

        Args:
            text: Text to extract keywords from

        Returns:
            List of (keyword, importance) tuples
        """
        # Simple keyword extraction (in production, use more sophisticated NLP)
        important_keywords = []

        # Look for common tech keywords
        tech_keywords = [
            "python", "javascript", "java", "react", "node.js", "aws", "docker",
            "sql", "mongodb", "git", "agile", "rest api", "microservices"
        ]

        # Look for must-have indicators
        must_have_patterns = [
            r'required?\s*:?\s*([^.]+)',
            r'must\s+have\s*:?\s*([^.]+)',
            r'essential\s*:?\s*([^.]+)'
        ]

        must_have_skills = set()
        for pattern in must_have_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                for keyword in tech_keywords:
                    if keyword in match.lower():
                        must_have_skills.add(keyword)

        # Look for nice-to-have indicators
        nice_to_have_patterns = [
            r'preferred?\s*:?\s*([^.]+)',
            r'nice\s+to\s+have\s*:?\s*([^.]+)',
            r'bonus\s*:?\s*([^.]+)'
        ]

        nice_to_have_skills = set()
        for pattern in nice_to_have_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                for keyword in tech_keywords:
                    if keyword in match.lower():
                        nice_to_have_skills.add(keyword)

        # Add mentioned keywords
        mentioned_skills = set()
        for keyword in tech_keywords:
            if keyword in text:
                mentioned_skills.add(keyword)

        # Build keyword list with importance
        for keyword in must_have_skills:
            important_keywords.append((keyword, "must_have"))

        for keyword in nice_to_have_skills:
            if keyword not in must_have_skills:
                important_keywords.append((keyword, "nice_to_have"))

        for keyword in mentioned_skills:
            if keyword not in must_have_skills and keyword not in nice_to_have_skills:
                important_keywords.append((keyword, "mentioned"))

        return important_keywords

    def _extract_resume_skills(self, resume_data: Dict[str, Any]) -> List[str]:
        """
        Extract skills from resume data

        Args:
            resume_data: Resume data

        Returns:
            List of skills
        """
        skills_section = resume_data.get("skills", {})
        all_skills = []

        for category, skill_list in skills_section.items():
            if isinstance(skill_list, list):
                all_skills.extend(skill_list)

        return all_skills

    def _get_experience_level_bonus(self, experience: List[Dict], required_level: str) -> float:
        """
        Calculate experience level match bonus

        Args:
            experience: List of experience entries
            required_level: Required experience level

        Returns:
            Bonus points for experience level match
        """
        if not experience:
            return -10  # Penalty for no experience

        # Calculate total years of experience (simplified)
        total_years = 0
        for exp in experience:
            # This is simplified - in production, parse actual dates
            if "senior" in exp.get("title", "").lower() or "lead" in exp.get("title", "").lower():
                total_years += 5
            elif "junior" in exp.get("title", "").lower():
                total_years += 2
            else:
                total_years += 3

        # Calculate bonus based on required level
        level_requirements = {
            "entry": (0, 2),
            "mid": (2, 5),
            "senior": (5, 8),
            "executive": (8, 20)
        }

        min_years, max_years = level_requirements.get(required_level, (2, 5))

        if min_years <= total_years <= max_years:
            return 10  # Perfect match bonus
        elif total_years > max_years:
            return 5   # Overqualified bonus
        elif total_years < min_years:
            return -5  # Underqualified penalty
        else:
            return 0

    def _determine_grade(self, score: float) -> Dict[str, str]:
        """
        Determine grade and assessment based on score

        Args:
            score: ATS score

        Returns:
            Grade and assessment
        """
        if score >= 90:
            return {
                "grade": "A+",
                "assessment": "Excellent ATS optimization - highly likely to pass screening"
            }
        elif score >= 80:
            return {
                "grade": "A",
                "assessment": "Very good ATS optimization - strong candidate"
            }
        elif score >= 70:
            return {
                "grade": "B",
                "assessment": "Good ATS optimization - may pass screening"
            }
        elif score >= 60:
            return {
                "grade": "C",
                "assessment": "Fair ATS optimization - needs improvement"
            }
        else:
            return {
                "grade": "D",
                "assessment": "Poor ATS optimization - unlikely to pass screening"
            }
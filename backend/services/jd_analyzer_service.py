"""
Job Description Analyzer Service for Dynamic AI Resume Builder
Handles NLP-based skill extraction and job description analysis
"""

import re
from typing import Dict, Any, List, Set
from collections import Counter
import asyncio

class JDAnalyzerService:
    """
    Service for analyzing job descriptions and extracting skills using NLP
    """

    def __init__(self):
        # Skill categories and keywords
        self.skill_categories = {
            "programming_languages": [
                "python", "javascript", "java", "c++", "c#", "go", "rust", "typescript",
                "php", "ruby", "swift", "kotlin", "scala", "perl", "r", "matlab"
            ],
            "web_technologies": [
                "react", "angular", "vue", "node.js", "express", "django", "flask",
                "spring", "laravel", "rails", "next.js", "gatsby", "html", "css",
                "sass", "webpack", "babel", "rest", "graphql", "api"
            ],
            "databases": [
                "sql", "nosql", "mysql", "postgresql", "mongodb", "redis", "cassandra",
                "elasticsearch", "oracle", "sqlite", "dynamodb", "firestore"
            ],
            "cloud_platforms": [
                "aws", "azure", "google cloud", "gcp", "heroku", "digitalocean",
                "vercel", "netlify", "cloudflare", "kubernetes", "docker", "terraform"
            ],
            "tools_frameworks": [
                "git", "github", "gitlab", "jenkins", "circleci", "travis", "jira",
                "slack", "figma", "sketch", "vs code", "intellij", "eclipse"
            ],
            "soft_skills": [
                "communication", "leadership", "teamwork", "problem-solving", "critical thinking",
                "time management", "project management", "collaboration", "adaptability",
                "creativity", "attention to detail", "analytical skills"
            ]
        }

        # Experience level indicators
        self.experience_keywords = {
            "entry": ["entry level", "junior", "0-1", "0-2", "recent graduate", "intern"],
            "mid": ["mid-level", "intermediate", "3-5", "2-5", "associate"],
            "senior": ["senior", "lead", "principal", "5+", "7+", "expert", "staff"],
            "executive": ["manager", "director", "vp", "head", "cto", "c-level"]
        }

    async def analyze_job_description(
        self,
        title: str,
        company: str = None,
        location: str = None,
        jd_text: str = "",
        salary_range: str = None,
        job_type: str = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of job description

        Args:
            title: Job title
            company: Company name
            location: Job location
            jd_text: Full job description text
            salary_range: Salary range
            job_type: Job type (full-time, contract, etc.)

        Returns:
            Analysis results with extracted skills and insights
        """
        try:
            # Combine all text for analysis
            full_text = f"{title} {jd_text}".lower()

            # Extract skills
            extracted_skills = await self._extract_skills(full_text)

            # Categorize skills
            skill_categories = await self._categorize_skills(extracted_skills)

            # Determine experience level
            experience_level = await self._determine_experience_level(full_text)

            # Analyze requirements
            requirements_analysis = await self._analyze_requirements(full_text, extracted_skills)

            return {
                "extracted_skills": extracted_skills,
                "skill_categories": skill_categories,
                "experience_level": experience_level,
                "requirements_analysis": requirements_analysis,
                "analysis_metadata": {
                    "total_skills_found": len(extracted_skills),
                    "skill_density": len(extracted_skills) / len(full_text.split()) if full_text else 0,
                    "text_length": len(full_text)
                }
            }

        except Exception as e:
            raise Exception(f"Job description analysis failed: {str(e)}")

    async def _extract_skills(self, text: str) -> Dict[str, Any]:
        """
        Extract skills from job description text

        Args:
            text: Job description text

        Returns:
            Extracted skills with metadata
        """
        # Clean and prepare text
        text = text.lower()

        # Extract skills using keyword matching
        all_skills = set()
        skill_mentions = {}

        for category, keywords in self.skill_categories.items():
            category_skills = []
            for keyword in keywords:
                # Look for whole word matches
                pattern = r'\b' + re.escape(keyword) + r'\b'
                matches = re.findall(pattern, text)
                if matches:
                    all_skills.add(keyword)
                    category_skills.append(keyword)
                    skill_mentions[keyword] = len(matches)

            if category_skills:
                skill_mentions[f"category_{category}"] = category_skills

        # Extract years of experience requirements
        experience_requirements = self._extract_experience_requirements(text)

        # Extract education requirements
        education_requirements = self._extract_education_requirements(text)

        # Extract certifications
        certifications = self._extract_certifications(text)

        return {
            "technical_skills": list(all_skills),
            "skill_mentions": skill_mentions,
            "experience_requirements": experience_requirements,
            "education_requirements": education_requirements,
            "certifications": certifications
        }

    async def _categorize_skills(self, extracted_skills: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Categorize extracted skills into technical, tools, and soft skills

        Args:
            extracted_skills: Raw extracted skills

        Returns:
            Categorized skills
        """
        technical_skills = []
        tools_skills = []
        soft_skills = []

        all_skill_keywords = set()
        for category, keywords in self.skill_categories.items():
            all_skill_keywords.update(keywords)

        for skill in extracted_skills.get("technical_skills", []):
            if skill in self.skill_categories["soft_skills"]:
                soft_skills.append(skill)
            elif skill in self.skill_categories["tools_frameworks"]:
                tools_skills.append(skill)
            else:
                technical_skills.append(skill)

        return {
            "technical": technical_skills,
            "tools": tools_skills,
            "soft_skills": soft_skills,
            "total_count": len(technical_skills) + len(tools_skills) + len(soft_skills)
        }

    async def _determine_experience_level(self, text: str) -> str:
        """
        Determine required experience level from job description

        Args:
            text: Job description text

        Returns:
            Experience level (entry, mid, senior, executive)
        """
        text = text.lower()
        level_scores = {"entry": 0, "mid": 0, "senior": 0, "executive": 0}

        for level, keywords in self.experience_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    level_scores[level] += 1

        # Look for specific years mentioned
        year_patterns = [
            (r'(\d+)\+?\s*years?', lambda m: int(m.group(1))),
            (r'(\d+)\s*-\s*(\d+)\s*years?', lambda m: (int(m.group(1)) + int(m.group(2))) / 2)
        ]

        for pattern, extractor in year_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                years = extractor(match) if callable(extractor(match)) else match
                if isinstance(years, (int, float)):
                    if years <= 2:
                        level_scores["entry"] += 2
                    elif years <= 5:
                        level_scores["mid"] += 2
                    elif years <= 8:
                        level_scores["senior"] += 2
                    else:
                        level_scores["senior"] += 3
                        level_scores["executive"] += 1

        # Return level with highest score
        if level_scores["executive"] >= 2:
            return "executive"
        elif level_scores["senior"] >= 2:
            return "senior"
        elif level_scores["mid"] >= 2:
            return "mid"
        else:
            return "entry"

    async def _analyze_requirements(self, text: str, extracted_skills: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze requirements and preferences in job description

        Args:
            text: Job description text
            extracted_skills: Previously extracted skills

        Returns:
            Requirements analysis
        """
        # Identify must-have vs nice-to-have skills
        must_have_patterns = [
            r'required?\s*:?(.*?)(?:\.|\n|$)',
            r'must\s+have\s*:?(.*?)(?:\.|\n|$)',
            r'essential\s*:?(.*?)(?:\.|\n|$)'
        ]

        nice_to_have_patterns = [
            r'preferred?\s*:?(.*?)(?:\.|\n|$)',
            r'nice\s+to\s+have\s*:?(.*?)(?:\.|\n|$)',
            r'bonus\s*:?(.*?)(?:\.|\n|$)'
        ]

        must_have_skills = set()
        nice_to_have_skills = set()

        for pattern in must_have_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                skills = self._find_skills_in_text(match)
                must_have_skills.update(skills)

        for pattern in nice_to_have_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                skills = self._find_skills_in_text(match)
                nice_to_have_skills.update(skills)

        # Categorize all technical skills
        all_technical = extracted_skills.get("technical_skills", [])
        must_have_technical = [skill for skill in all_technical if skill in must_have_skills]
        nice_to_have_technical = [skill for skill in all_technical if skill in nice_to_have_skills]

        return {
            "must_have_skills": list(must_have_technical),
            "nice_to_have_skills": list(nice_to_have_technical),
            "total_requirements": len(must_have_technical) + len(nice_to_have_technical),
            "requirement_ratio": len(must_have_technical) / max(len(all_technical), 1)
        }

    def _find_skills_in_text(self, text: str) -> Set[str]:
        """
        Find skill keywords in a piece of text

        Args:
            text: Text to search for skills

        Returns:
            Set of found skills
        """
        found_skills = set()
        text = text.lower()

        for category, keywords in self.skill_categories.items():
            for keyword in keywords:
                if keyword in text:
                    found_skills.add(keyword)

        return found_skills

    def _extract_experience_requirements(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract specific experience requirements from text

        Args:
            text: Job description text

        Returns:
            List of experience requirements
        """
        experience_requirements = []

        # Pattern for X+ years of Y experience
        pattern = r'(\d+)\+?\s*years?\s*(?:of\s+)?(.+?)(?:\.|\n|$)'
        matches = re.findall(pattern, text, re.IGNORECASE)

        for match in matches:
            years = int(match[0])
            domain = match[1].strip()
            experience_requirements.append({
                "years": years,
                "domain": domain,
                "requirement": f"{years}+ years of {domain}"
            })

        return experience_requirements

    def _extract_education_requirements(self, text: str) -> List[str]:
        """
        Extract education requirements from text

        Args:
            text: Job description text

        Returns:
            List of education requirements
        """
        education_keywords = [
            "bachelor's degree", "master's degree", "phd", "doctorate",
            "bs", "ba", "ms", "ma", "computer science", "engineering",
            "mba", "diploma", "certification"
        ]

        found_education = []
        for keyword in education_keywords:
            if keyword in text.lower():
                found_education.append(keyword)

        return found_education

    def _extract_certifications(self, text: str) -> List[str]:
        """
        Extract certification requirements from text

        Args:
            text: Job description text

        Returns:
            List of certifications
        """
        certification_patterns = [
            r'(?:certified?\s+)([a-z\s]+?)(?:\.|\n|$)',
            r'([a-z\s]+?)(?:\s+certification?)(?:\.|\n|$)',
            r'(aws|azure|gcp|pmp|cisa|cism)\s*certified?'
        ]

        found_certifications = []
        for pattern in certification_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                cert = match.strip()
                if len(cert) > 2:  # Filter out short matches
                    found_certifications.append(cert)

        return list(set(found_certifications))  # Remove duplicates
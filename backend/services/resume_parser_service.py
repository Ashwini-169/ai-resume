"""
Resume Parser Service for Dynamic AI Resume Builder
Handles resume parsing from PDF/DOCX files and validation of resume structure
"""

import json
from typing import Dict, Any, Optional
import asyncio
from pathlib import Path

class ResumeParserService:
    """
    Service for parsing resume files and validating resume data structure
    """

    def __init__(self):
        self.required_sections = [
            "personal_info",
            "experience",
            "education",
            "skills"
        ]
        self.optional_sections = [
            "projects",
            "certifications",
            "languages",
            "summary"
        ]

    async def parse_resume_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse resume from PDF or DOCX file

        Args:
            file_path: Path to resume file

        Returns:
            Structured resume data
        """
        try:
            file_extension = Path(file_path).suffix.lower()

            if file_extension == ".pdf":
                return await self._parse_pdf(file_path)
            elif file_extension == ".docx":
                return await self._parse_docx(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")

        except Exception as e:
            raise Exception(f"Failed to parse resume file: {str(e)}")

    async def _parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Parse PDF resume file
        Placeholder implementation - in production would use pyresparser or similar
        """
        # For now, return a structured template
        # In production, integrate with pyresparser or similar library
        return {
            "personal_info": {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "phone": "+1-555-0123",
                "location": "San Francisco, CA",
                "linkedin": "linkedin.com/in/johndoe",
                "github": "github.com/johndoe"
            },
            "summary": "Experienced software developer with expertise in full-stack development and cloud technologies.",
            "experience": [
                {
                    "title": "Senior Software Engineer",
                    "company": "Tech Corp",
                    "location": "San Francisco, CA",
                    "start_date": "2020-01",
                    "end_date": "Present",
                    "description": "Led development of microservices architecture handling 1M+ requests daily."
                }
            ],
            "education": [
                {
                    "degree": "Bachelor of Science in Computer Science",
                    "institution": "University of California, Berkeley",
                    "location": "Berkeley, CA",
                    "start_date": "2016-09",
                    "end_date": "2020-05",
                    "gpa": "3.8"
                }
            ],
            "skills": {
                "technical": ["Python", "JavaScript", "React", "Node.js", "AWS", "Docker"],
                "tools": ["Git", "Jenkins", "Kubernetes", "PostgreSQL"],
                "soft_skills": ["Leadership", "Communication", "Problem-solving"]
            },
            "projects": [
                {
                    "name": "E-commerce Platform",
                    "description": "Built full-stack e-commerce platform with React and Node.js",
                    "technologies": ["React", "Node.js", "MongoDB", "Stripe API"],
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
        }

    async def _parse_docx(self, file_path: str) -> Dict[str, Any]:
        """
        Parse DOCX resume file
        Placeholder implementation - in production would use python-docx and NLP
        """
        # For now, delegate to PDF parsing (same template structure)
        # In production, implement DOCX-specific parsing
        return await self._parse_pdf(file_path)

    async def validate_resume_structure(self, resume_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and normalize resume data structure

        Args:
            resume_data: Raw resume data

        Returns:
            Validated and normalized resume data
        """
        validated_data = {
            "personal_info": self._validate_personal_info(resume_data.get("personal_info", {})),
            "summary": resume_data.get("summary", ""),
            "experience": self._validate_experience(resume_data.get("experience", [])),
            "education": self._validate_education(resume_data.get("education", [])),
            "skills": self._validate_skills(resume_data.get("skills", {})),
            "projects": self._validate_projects(resume_data.get("projects", [])),
            "certifications": self._validate_certifications(resume_data.get("certifications", [])),
            "languages": self._validate_languages(resume_data.get("languages", []))
        }

        # Check required sections
        missing_sections = []
        for section in self.required_sections:
            if not validated_data.get(section) or (
                isinstance(validated_data[section], list) and len(validated_data[section]) == 0
            ):
                missing_sections.append(section)

        if missing_sections:
            raise ValueError(f"Missing required sections: {', '.join(missing_sections)}")

        return validated_data

    def _validate_personal_info(self, personal_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate personal information section
        """
        required_fields = ["name", "email", "phone"]
        validated = personal_info.copy()

        for field in required_fields:
            if not validated.get(field):
                raise ValueError(f"Missing required personal info field: {field}")

        # Normalize email format
        email = validated["email"].lower().strip()
        if "@" not in email:
            raise ValueError("Invalid email format")
        validated["email"] = email

        return validated

    def _validate_experience(self, experience: list) -> list:
        """
        Validate experience section
        """
        validated_experience = []

        for exp in experience:
            if not isinstance(exp, dict):
                continue

            required_fields = ["title", "company", "start_date"]
            for field in required_fields:
                if not exp.get(field):
                    raise ValueError(f"Missing required experience field: {field}")

            validated_experience.append(exp)

        return validated_experience

    def _validate_education(self, education: list) -> list:
        """
        Validate education section
        """
        validated_education = []

        for edu in education:
            if not isinstance(edu, dict):
                continue

            required_fields = ["degree", "institution", "start_date"]
            for field in required_fields:
                if not edu.get(field):
                    raise ValueError(f"Missing required education field: {field}")

            validated_education.append(edu)

        return validated_education

    def _validate_skills(self, skills: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate skills section
        """
        if not isinstance(skills, dict):
            skills = {}

        # Normalize skill categories
        validated_skills = {
            "technical": skills.get("technical", []),
            "tools": skills.get("tools", []),
            "soft_skills": skills.get("soft_skills", []),
            "languages": skills.get("languages", [])
        }

        # Ensure all skills are lists
        for category, skill_list in validated_skills.items():
            if not isinstance(skill_list, list):
                validated_skills[category] = [str(skill_list)] if skill_list else []
            else:
                validated_skills[category] = [str(skill) for skill in skill_list if skill]

        return validated_skills

    def _validate_projects(self, projects: list) -> list:
        """
        Validate projects section
        """
        validated_projects = []

        for project in projects:
            if not isinstance(project, dict):
                continue

            if not project.get("name"):
                continue

            validated_projects.append(project)

        return validated_projects

    def _validate_certifications(self, certifications: list) -> list:
        """
        Validate certifications section
        """
        validated_certifications = []

        for cert in certifications:
            if not isinstance(cert, dict):
                continue

            if not cert.get("name"):
                continue

            validated_certifications.append(cert)

        return validated_certifications

    def _validate_languages(self, languages: list) -> list:
        """
        Validate languages section
        """
        validated_languages = []

        for lang in languages:
            if isinstance(lang, str):
                validated_languages.append({"name": lang, "proficiency": "Professional"})
            elif isinstance(lang, dict) and lang.get("name"):
                validated_languages.append(lang)

        return validated_languages
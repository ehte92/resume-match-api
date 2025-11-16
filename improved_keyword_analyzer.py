"""
Improved Keyword Analyzer - Domain-aware technical skill extraction.

This replaces the TF-IDF + spaCy approach with:
1. Predefined technical skill dictionary
2. Synonym/abbreviation mapping
3. Skill importance weighting
4. Better matching logic
"""

import re
from typing import Dict, List, Set, Tuple
import logging

logger = logging.getLogger(__name__)


class ImprovedKeywordAnalyzer:
    """
    Domain-aware keyword analyzer for resume matching.

    Focuses on extracting actual technical skills rather than generic terms.
    """

    def __init__(self):
        """Initialize with technical skill dictionaries."""

        # Technical skills organized by category
        self.TECH_SKILLS = {
            "languages": [
                "python", "java", "javascript", "typescript", "c++", "c#", "go",
                "rust", "ruby", "php", "swift", "kotlin", "scala", "r", "julia",
                "perl", "bash", "shell", "sql", "html", "css"
            ],
            "frameworks": [
                "django", "fastapi", "flask", "react", "vue", "angular", "spring",
                "express", "nextjs", "nuxt", "laravel", "rails", "asp.net", "dotnet",
                ".net", "pytorch", "tensorflow", "keras", "scikit-learn", "pandas"
            ],
            "databases": [
                "postgresql", "postgres", "mysql", "mongodb", "redis", "cassandra",
                "elasticsearch", "dynamodb", "mariadb", "sqlite", "oracle",
                "sqlserver", "couchdb", "neo4j"
            ],
            "cloud": [
                "aws", "azure", "gcp", "google cloud", "heroku", "digitalocean",
                "cloudflare", "vercel", "netlify", "ec2", "s3", "lambda", "rds"
            ],
            "devops": [
                "docker", "kubernetes", "k8s", "jenkins", "gitlab", "github actions",
                "circleci", "travis", "ansible", "terraform", "vagrant", "helm",
                "ci/cd", "cicd"
            ],
            "tools": [
                "git", "jira", "confluence", "slack", "vscode", "intellij",
                "postman", "swagger", "webpack", "babel", "npm", "yarn", "maven",
                "gradle"
            ],
            "concepts": [
                "microservices", "rest api", "restful", "graphql", "websocket",
                "oauth", "jwt", "authentication", "authorization", "machine learning",
                "deep learning", "data science", "agile", "scrum", "tdd", "bdd",
                "distributed systems", "scalability", "performance optimization"
            ]
        }

        # Synonym mappings (key = canonical, value = variations)
        self.SYNONYMS = {
            "javascript": ["javascript", "js", "ecmascript", "es6", "es2015"],
            "typescript": ["typescript", "ts"],
            "python": ["python", "py"],
            "postgresql": ["postgresql", "postgres", "psql"],
            "kubernetes": ["kubernetes", "k8s"],
            "ci/cd": ["ci/cd", "cicd", "ci cd", "continuous integration",
                      "continuous deployment", "continuous delivery"],
            "rest api": ["rest api", "restful api", "rest", "restful"],
            "machine learning": ["machine learning", "ml"],
            "artificial intelligence": ["artificial intelligence", "ai"],
            "react": ["react", "reactjs", "react.js"],
            "vue": ["vue", "vuejs", "vue.js"],
            "node": ["node", "nodejs", "node.js"],
        }

        # Importance weights by category
        self.CATEGORY_WEIGHTS = {
            "languages": 2.0,      # Programming languages are critical
            "frameworks": 1.8,     # Frameworks are very important
            "databases": 1.5,      # Databases are important
            "cloud": 1.4,          # Cloud platforms are important
            "devops": 1.3,         # DevOps tools are moderately important
            "concepts": 1.2,       # Concepts/methodologies are useful
            "tools": 0.8,          # Tools are less critical
        }

        # Build reverse mapping for quick lookup
        self._build_skill_lookup()

    def _build_skill_lookup(self):
        """Build reverse mapping from skill to category."""
        self.skill_to_category = {}
        for category, skills in self.TECH_SKILLS.items():
            for skill in skills:
                self.skill_to_category[skill.lower()] = category

    def extract_keywords(self, text: str, top_n: int = 20) -> List[str]:
        """
        Extract technical keywords from text.

        Args:
            text: Job description or resume text
            top_n: Maximum number of keywords to return

        Returns:
            List of technical keywords found, sorted by importance
        """
        if not text or not text.strip():
            return []

        text_lower = text.lower()
        found_skills = []

        # Extract all technical skills
        for category, skills in self.TECH_SKILLS.items():
            weight = self.CATEGORY_WEIGHTS.get(category, 1.0)

            for skill in skills:
                # Check for canonical term and all synonyms
                variations = self.SYNONYMS.get(skill, [skill])

                for variation in variations:
                    # Use word boundary matching
                    pattern = r'\b' + re.escape(variation) + r'\b'

                    if re.search(pattern, text_lower):
                        # Found! Add with weight
                        found_skills.append({
                            "skill": skill,  # Use canonical name
                            "category": category,
                            "weight": weight
                        })
                        break  # Don't add same skill multiple times

        # Sort by weight (most important first)
        found_skills.sort(key=lambda x: x["weight"], reverse=True)

        # Return just the skill names
        keywords = [s["skill"] for s in found_skills[:top_n]]

        logger.info(f"Extracted {len(keywords)} technical keywords")
        return keywords

    def calculate_match_score(
        self,
        resume_text: str,
        job_description: str
    ) -> Dict[str, any]:
        """
        Calculate match score between resume and job description.

        Args:
            resume_text: Full text of resume
            job_description: Full text of job posting

        Returns:
            Dictionary with:
                - score: Weighted percentage match (0-100)
                - matched_keywords: List of matched skills
                - missing_keywords: List of missing skills
                - keyword_details: Detailed breakdown by category
        """
        if not resume_text or not job_description:
            logger.warning("Empty text provided to calculate_match_score")
            return self._empty_result()

        # Extract keywords from job description
        job_keywords = self.extract_keywords(job_description, top_n=30)

        if not job_keywords:
            logger.warning("No technical keywords found in job description")
            return self._empty_result()

        # Get skill weights
        job_skill_weights = {}
        for skill in job_keywords:
            category = self.skill_to_category.get(skill, "tools")
            job_skill_weights[skill] = self.CATEGORY_WEIGHTS.get(category, 1.0)

        # Match against resume
        resume_lower = resume_text.lower()
        matched = []
        missing = []

        for skill in job_keywords:
            # Check canonical term and synonyms
            variations = self.SYNONYMS.get(skill, [skill])
            found = False

            for variation in variations:
                pattern = r'\b' + re.escape(variation) + r'\b'
                if re.search(pattern, resume_lower):
                    matched.append(skill)
                    found = True
                    break

            if not found:
                missing.append(skill)

        # Calculate weighted score
        total_weight = sum(job_skill_weights[skill] for skill in job_keywords)
        matched_weight = sum(job_skill_weights[skill] for skill in matched)

        score = int((matched_weight / total_weight) * 100) if total_weight > 0 else 0

        # Build detailed breakdown by category
        keyword_details = self._build_category_breakdown(
            matched, missing, job_skill_weights
        )

        logger.info(
            f"Match score: {score}% ({len(matched)}/{len(job_keywords)} skills, "
            f"weighted: {matched_weight:.1f}/{total_weight:.1f})"
        )

        return {
            "score": score,
            "matched_keywords": matched,
            "missing_keywords": missing,
            "total_keywords": len(job_keywords),
            "matched_count": len(matched),
            "missing_count": len(missing),
            "keyword_details": keyword_details,
        }

    def _build_category_breakdown(
        self,
        matched: List[str],
        missing: List[str],
        weights: Dict[str, float]
    ) -> Dict[str, Dict]:
        """Build breakdown of matched/missing skills by category."""
        breakdown = {}

        all_skills = matched + missing

        for skill in all_skills:
            category = self.skill_to_category.get(skill, "other")

            if category not in breakdown:
                breakdown[category] = {
                    "matched": [],
                    "missing": [],
                    "weight": self.CATEGORY_WEIGHTS.get(category, 1.0)
                }

            if skill in matched:
                breakdown[category]["matched"].append(skill)
            else:
                breakdown[category]["missing"].append(skill)

        return breakdown

    def _empty_result(self) -> Dict:
        """Return empty result structure."""
        return {
            "score": 0,
            "matched_keywords": [],
            "missing_keywords": [],
            "total_keywords": 0,
            "matched_count": 0,
            "missing_count": 0,
            "keyword_details": {},
        }


# Example usage
if __name__ == "__main__":
    analyzer = ImprovedKeywordAnalyzer()

    job = """
    Senior Python Developer needed.
    Must have Django and FastAPI experience.
    PostgreSQL database skills required.
    Docker and Kubernetes preferred.
    """

    resume = """
    Python developer with 7 years experience.
    Expert in Django, FastAPI, and PostgreSQL.
    Proficient with Docker containers.
    """

    result = analyzer.calculate_match_score(resume, job)

    print(f"Score: {result['score']}%")
    print(f"Matched: {result['matched_keywords']}")
    print(f"Missing: {result['missing_keywords']}")
    print(f"\nCategory Breakdown:")
    for category, details in result['keyword_details'].items():
        print(f"  {category}: {len(details['matched'])}/{len(details['matched']) + len(details['missing'])}")

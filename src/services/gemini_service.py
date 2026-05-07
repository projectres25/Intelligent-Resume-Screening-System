from typing import List
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def _score_label(score: float) -> str:
    if score >= 0.75:
        return "excellent"
    if score >= 0.55:
        return "strong"
    if score >= 0.35:
        return "moderate"
    return "partial"


class GeminiFeedbackGenerator:
    def __init__(self):
        pass

    def generate_feedback(
        self,
        job_description: str,
        resume_text: str,
        matched_terms: List[str],
        category: str,
        hybrid_score: float = 0.0
    ) -> str:
        label = _score_label(hybrid_score)
        terms = ", ".join(matched_terms) if matched_terms else "general domain knowledge"

        templates = {
            "excellent": (
                f"This candidate demonstrates an excellent match for the {category} role, "
                f"with a high alignment score across key competencies. "
                f"Their profile strongly reflects the required skills, particularly in {terms}. "
                f"They stand out as a top-tier applicant and are highly recommended for immediate consideration."
            ),
            "strong": (
                f"This candidate shows a strong fit for the {category} position, "
                f"with notable alignment in several critical areas. "
                f"Key matched skills include {terms}, which are directly relevant to the role. "
                f"They are a solid candidate and merit priority review."
            ),
            "moderate": (
                f"This candidate presents a moderate match for the {category} role. "
                f"Their background covers some relevant areas including {terms}. "
                f"While not a perfect fit, they show potential and may be worth considering "
                f"depending on the depth of the applicant pool."
            ),
            "partial": (
                f"This candidate shows a partial alignment with the {category} role requirements. "
                f"Some relevant experience was identified around {terms}, "
                f"but overall the profile does not closely match the job description. "
                f"Consider only if higher-ranked candidates are unavailable."
            ),
        }
        return templates[label]

    def generate_email(
        self,
        candidate_name: str,
        category: str,
        feedback: str,
        email: str = "",
        phone: str = "",
        hybrid_score: float = 0.0
    ) -> str:
        label = _score_label(hybrid_score)
        name = candidate_name if candidate_name and candidate_name != "Candidate" else "Candidate"

        if label in ("excellent", "strong"):
            return (
                f"Dear {name},\n\n"
                f"We have reviewed your resume and are pleased to inform you that your profile stands out "
                f"as a strong match for our {category} opening. "
                f"Your background and skills align closely with what we are looking for in this role.\n\n"
                f"We would love to move forward and invite you to the next stage of our hiring process. "
                f"Please reply to this email or reach out at your earliest convenience to schedule an interview.\n\n"
                f"We look forward to speaking with you.\n\n"
                f"Best regards,\nHR Team"
            )
        elif label == "moderate":
            return (
                f"Dear {name},\n\n"
                f"Thank you for your interest in the {category} position. "
                f"After reviewing your resume, we found that your profile shows relevant experience "
                f"in several areas we value.\n\n"
                f"We would like to learn more about your background and discuss how your skills "
                f"could contribute to our team. Please feel free to reply to arrange a conversation.\n\n"
                f"Best regards,\nHR Team"
            )
        else:
            return (
                f"Dear {name},\n\n"
                f"Thank you for applying for the {category} role. "
                f"We appreciate the time you took to submit your application.\n\n"
                f"After careful review, we will keep your profile on file and reach out "
                f"should a suitable opportunity arise in the future.\n\n"
                f"Best regards,\nHR Team"
            )

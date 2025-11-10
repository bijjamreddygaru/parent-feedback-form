from pydantic import BaseModel, Field
from typing import Literal, Optional

# --- API Models ---

class FeedbackIn(BaseModel):
    """
    The model for incoming feedback from the user.
    """
    text: str = Field(..., min_length=10, description="The feedback text submitted by the parent.")


class AnalyzedFeedback(BaseModel):
    """
    The full response model sent back to the client.
    """
    original_text: str
    status: Literal["success", "error"]
    sentiment: Optional[str] = None
    category: Optional[str] = None
    suggested_routing: Optional[str] = None
    summary: Optional[str] = None
    error_message: Optional[str] = None


# --- AI Agent Models ---
# These models are used to structure the output from the LLM.

# Define the allowed categories for the AI to choose from
FeedbackCategory = Literal[
    "Academics",
    "Admissions",
    "Faculty",
    "Facilities (Dining, Dorms, Library)",
    "Financial Aid & Billing",
    "Student Life",
    "Administration",
    "Career Services",
    "Other"
]

# Define the allowed sentiments
Sentiment = Literal["Positive", "Negative", "Neutral", "Mixed"]


class FeedbackAnalysis(BaseModel):
    """
    This is the Pydantic model we will force the LLM to output.
    This ensures we get clean, structured, and validated JSON.
    """
    sentiment: Sentiment = Field(..., description="The overall sentiment of the feedback.")
    category: FeedbackCategory = Field(..., description="The single best-fitting category for the feedback.")
    suggested_routing: str = Field(..., description="The specific university department this should be routed to (e.g., 'Office of the Registrar', 'Head of Dining Services', 'Dean of Engineering').")
    summary: str = Field(..., description="A concise, one-sentence summary of the main issue or compliment.")
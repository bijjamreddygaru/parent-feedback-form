from fastapi import APIRouter, HTTPException, Depends

from app.models.feedback import FeedbackIn, AnalyzedFeedback
from app.services.agent import process_feedback, get_agent_service, AgentService

# Create a new router
router = APIRouter()

@router.post("/feedback", response_model=AnalyzedFeedback)
async def submit_feedback(
    feedback: FeedbackIn,
    agent_service: AgentService = Depends(get_agent_service) # Use dependency injection
):
    """
    Receives parent feedback, analyzes it using the LangChain agent,
    and returns a structured analysis.
    """
    try:
        # Call the core agent logic
        analysis_result = agent_service.process(feedback.text)

        # Combine the original text with the analysis
        response = AnalyzedFeedback(
            original_text=feedback.text,
            status="success",
            **analysis_result.dict() # Unpack the Pydantic model
        )
        return response

    except Exception as e:
        # Log the error (in a real app)
        print(f"Error processing feedback: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing the feedback: {e}"
        )
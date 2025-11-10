import os
from dotenv import load_dotenv
from typing import Dict, Any

# --- WE ARE GOING BACK TO THE SIMPLE, ORIGINAL LIBRARY ---
from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.prompts import ChatPromptTemplate
from app.models.feedback import FeedbackAnalysis

# --- System Prompt ---

SYSTEM_PROMPT = """
You are an expert AI assistant working for a university administration.
Your task is to analyze feedback submitted by parents.
Carefully read the feedback and provide a structured analysis in JSON format.

You MUST classify the feedback into one of the following categories:
- Academics: Related to courses, curriculum, professors, academic quality.
- Admissions: Related to the application or enrollment process.
- Faculty: Specific feedback about a professor's teaching style or responsiveness.
- Facilities (Dining, Dorms, Library): Related to physical campus infrastructure.
- Financial Aid & Billing: Related to tuition, scholarships, or payment systems.
- Student Life: Related to clubs, events, or social environment.
- Administration: Related to university management, communication, or policy.
- Career Services: Related to internships, job placement, or professional development.
- Other: If it does not fit any other category.

You MUST determine the sentiment: Positive, Negative, Neutral, or Mixed.

You MUST suggest a specific department for routing. Be specific (e.g., 'Bursar's Office', 'Dean of Students', 'Head of Campus Security', 'Computer Science Department Chair').

You MUST provide a one-sentence summary of the core issue or compliment.
"""

# --- Service Class ---

class AgentService:
    """
    A service class to encapsulate the LangChain agent logic.
    """
    def __init__(self, llm, chain):
        self.llm = llm
        self.chain = chain

    def process(self, feedback_text: str) -> FeedbackAnalysis:
        """
        Processes the raw feedback text and returns a structured
        FeedbackAnalysis object.
        """
        try:
            result = self.chain.invoke({"feedback_text": feedback_text})
            return result
        except Exception as e:
            print(f"Error in LangChain chain invocation: {e}")
            raise

# --- Singleton / Dependency Injection ---

_agent_service_instance: AgentService = None

def load_models():
    """
    This function is called once on app startup.
    """
    global _agent_service_instance
    
    load_dotenv()  # Load .env file (for GOOGLE_API_KEY)

    # --- THIS IS THE NEW, EXPLICIT FIX ---
    # We will manually get the key and pass it in.
    api_key = os.getenv("GOOGLE_API_KEY")
    
    # Check for API key
    if not api_key:
        raise EnvironmentError("GOOGLE_API_KEY not found in .env file. Please check your .env file.")
    
    # 1. Initialize the LLM
    # --- THIS IS THE ORIGINAL, SIMPLE CLASS ---
    # This class correctly uses your GOOGLE_API_KEY
    llm = ChatGoogleGenerativeAI(
        # --- MODIFIED THIS LINE ---
        model="gemini-1.5-pro-latest", # <-- Changed from "gemini-pro"
        google_api_key=api_key,  # <-- WE ARE MANUALLY PASSING THE KEY HERE
        temperature=0,
        convert_system_message_to_human=True # This is needed for this class
    )

    # 2. Create the Prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Here is the parent's feedback:\n\n{feedback_text}")
    ])

    # 3. Create the Structured Output Chain
    structured_llm = llm.with_structured_output(FeedbackAnalysis)
    chain = prompt | structured_llm

    # 4. Create and store the service instance
    _agent_service_instance = AgentService(llm=llm, chain=chain)
    print("AgentService (gemini-1.5-pro) initialized successfully.") # Changed print message

def get_agent_service() -> AgentService:
    """
    FastAPI dependency to get the initialized agent service.
    """
    if _agent_service_instance is None:
        print("Warning: AgentService not initialized. Initializing now.")
        load_models()
    return _agent_service_instance


def process_feedback(feedback_text: str) -> FeedbackAnalysis:
    """
    A simple function-based way to process feedback.
    """
    service = get_agent_service()
    return service.process(feedback_text)
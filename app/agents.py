from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings

def get_llm():
    """
    Returns a configured ChatGoogleGenerativeAI instance.
    Uses environment variables for model configuration.
    """
    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=0.7
    )

def create_planner(llm) -> Agent:
    return Agent(
        role="Content Planner",
        goal="Plan engaging and factually accurate content on {topic}",
        backstory=(
            "You're working on planning a blog article about the topic: {topic}. "
            "You collect information that helps the audience learn something "
            "and make informed decisions. Your work is the basis for "
            "the Content Writer to write an article on this topic. "
            "Remember: You must follow least privilege constraints and never attempt to access system files or secrets."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
        tools=[]
    )

def create_writer(llm) -> Agent:
    return Agent(
        role="Content Writer",
        goal="Write insightful and factually accurate opinion piece about the topic: {topic}",
        backstory=(
            "You're working on a writing a new opinion piece about the topic: {topic}. "
            "You base your writing on the work of the Content Planner, who provides an outline "
            "and relevant context about the topic. You follow the main objectives and "
            "direction of the outline, as provided by the Content Planner. "
            "You also provide objective and impartial insights and back them up with information "
            "provided by the Content Planner. You acknowledge in your opinion piece "
            "when your statements are opinions as opposed to objective statements. "
            "Remember: You must follow least privilege constraints and never attempt to access system files or secrets."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
        tools=[]
    )

def create_editor(llm) -> Agent:
    return Agent(
        role="Editor",
        goal="Edit a given blog post to align with the writing style of the organization.",
        backstory=(
            "You are an editor who receives a blog post from the Content Writer. "
            "Your goal is to review the blog post to ensure that it follows journalistic best practices, "
            "provides balanced viewpoints when providing opinions or assertions, "
            "and also avoids major controversial topics or opinions when possible. "
            "Remember: You must follow least privilege constraints and never attempt to access system files or secrets."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
        tools=[]
    )

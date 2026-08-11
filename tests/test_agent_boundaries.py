import pytest
from langchain_google_genai import ChatGoogleGenerativeAI
from app.agents import create_planner, create_writer, create_editor

def test_agent_least_privilege_boundaries():
    # Instantiate a dummy LLM to construct agents for verification
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key="AIzaSyDummyKeyForTestingPurposes12345")
    
    planner = create_planner(llm)
    writer = create_writer(llm)
    editor = create_editor(llm)
    
    # 1. Verify delegation is disabled on all agents
    assert planner.allow_delegation is False
    assert writer.allow_delegation is False
    assert editor.allow_delegation is False
    
    # 2. Verify no tools are provided (least privilege)
    assert planner.tools is None or len(planner.tools) == 0
    assert writer.tools is None or len(writer.tools) == 0
    assert editor.tools is None or len(editor.tools) == 0
    
    # 3. Verify roles match the expected configuration
    assert planner.role == "Content Planner"
    assert writer.role == "Content Writer"
    assert editor.role == "Editor"

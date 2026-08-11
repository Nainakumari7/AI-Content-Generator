from crewai import Crew
from app.agents import get_llm, create_planner, create_writer, create_editor
from app.tasks import create_plan_task, create_write_task, create_edit_task

def run_content_generation_crew(topic: str) -> str:
    """
    Assembles and runs the multi-agent content generation crew for the given topic.
    """
    llm = get_llm()
    
    planner = create_planner(llm)
    writer = create_writer(llm)
    editor = create_editor(llm)
    
    plan_task = create_plan_task(planner)
    write_task = create_write_task(writer)
    edit_task = create_edit_task(editor)
    
    crew = Crew(
        agents=[planner, writer, editor],
        tasks=[plan_task, write_task, edit_task],
        verbose=True
    )
    
    result = crew.kickoff(inputs={"topic": topic})
    
    # Cast to string in case it's a CrewOutput object
    return str(result)

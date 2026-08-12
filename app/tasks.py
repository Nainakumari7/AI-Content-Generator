from crewai import Task, Agent

def create_plan_task(planner_agent: Agent) -> Task:
    return Task(
        description=(
            "1. Identify the target audience for {topic}.\n"
            "2. Define the main topic/angle and 3–5 key points.\n"
            "3. Create a concise outline with 3–5 sections.\n"
            "4. Suggest one suitable title.\n"
            "5. Identify important examples or ideas the writer should include.\n"
            "6. Provide a short call to action."
        ),
        expected_output="A concise content plan outline containing target audience, main angle/key points, outline, one title, key ideas, and a CTA.",
        agent=planner_agent
    )

def create_write_task(writer_agent: Agent) -> Task:
    return Task(
        description=(
            "1. Use the content plan to craft a compelling blog post on {topic}.\n"
            "2. Generate approximately 600–800 words.\n"
            "3. Use 3–5 sections.\n"
            "4. Include an introduction, main content, conclusion, and CTA.\n"
            "5. Avoid repetition and unnecessary explanations.\n"
            "6. Do not invent statistics or sources.\n"
            "7. Return only the article."
        ),
        expected_output="A concise blog post in markdown format (approx. 600-800 words) with intro, body, conclusion, and CTA. Return only the article.",
        agent=writer_agent
    )

def create_edit_task(editor_agent: Agent) -> Task:
    return Task(
        description=(
            "1. Improve grammar, clarity, structure, and readability of the given blog post.\n"
            "2. Remove unnecessary repetition and redundant sentences.\n"
            "3. Do not significantly expand the article.\n"
            "4. Preserve the original meaning.\n"
            "5. Keep paragraphs concise and avoid repeating the same idea.\n"
            "6. Keep the introduction and conclusion brief.\n"
            "7. Keep the CTA to one short sentence.\n"
            "8. Keep the final article approximately 550–700 words.\n"
            "9. Target a final result comfortably below 5000 characters.\n"
            "10. Return only the final edited article."
        ),
        expected_output="The final edited blog post in markdown format (approx. 550-700 words, comfortably below 5000 characters). Return only the final edited article.",
        agent=editor_agent
    )


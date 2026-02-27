from __future__ import annotations
import json
from langchain_core.prompts import PromptTemplate
from final_genai_project.neo4j_graphdb import KnowledgeGraph
from final_genai_project.tools import search_combined,exists
from lib.get_llm import get_llm
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from final_genai_project.build_states import AgentState

llm = get_llm(temp=0)

def deconstructor_node(state: AgentState) -> AgentState:
    """
    Deconstructor Agent: Splits the topic into a full course outline and persists it in Neo4j.
    Creates 2-4 modules, each with 2-5 lessons, for a comprehensive curriculum.
    """
    input_topic = state["input"]

    db = KnowledgeGraph()
    existing_courses = db.get_all_courses()
    does_exist, topic = exists.invoke({
        "topic": input_topic,
        "list_of_courses": existing_courses
    })
    print(f"[Deconstructor] Topic: {topic}, Exists: {does_exist}")
    state["topic"] = topic

    # ── CACHE HIT: course already exists in Neo4j ──
    if does_exist:
        existing_lessons = db.get_all_lessons(topic)
        state["is_cached"] = True
        db.close()
        return state

    # ── NEW COURSE: generate full curriculum ──
    prompt = PromptTemplate.from_template(
        """Act as a seasoned curriculum architect. Convert the topic below into a comprehensive course outline.

Requirements:
- Create between 2 and 4 modules that logically break down the subject.
- For each module, create between 2 and 5 lessons that progressively build knowledge.
- Modules should flow from foundational concepts to more advanced topics.
- Lesson descriptions should be concise but informative (1 sentence).
- Each lesson title must be unique across the entire course.

Return ONLY valid JSON. No markdown fences, no commentary, no extra keys.
Follow this structure precisely:
{{
    "topic": "{topic}",
    "modules": [
        {{
            "title": "Module Title",
            "order": 1,
            "lessons": [
                {{"title": "Lesson Title", "description": "Brief description of what this lesson covers.", "order": 1}},
                {{"title": "Another Lesson", "description": "Brief description.", "order": 2}}
            ]
        }},
        {{
            "title": "Second Module Title",
            "order": 2,
            "lessons": [
                {{"title": "Lesson Title Here", "description": "Brief description.", "order": 1}},
                {{"title": "Another Lesson Here", "description": "Brief description.", "order": 2}}
            ]
        }}
    ]
}}

Topic: {topic}
"""
    )
    chain = prompt | llm
    response = chain.invoke({"topic": topic})

    try:
        content = response.content.strip()
        # Strip markdown fences if the LLM added them
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]

        course_data = json.loads(content.strip())
        # Persist outline in Neo4j
        db.create_course(topic)

        total_lessons = 0
        for mod in course_data.get("modules", []):
            db.add_module(topic, mod["title"], mod["order"])
            for les in mod.get("lessons", []):
                db.add_lesson(mod["title"], les["title"], les["description"], les["order"])
                total_lessons += 1

        print(f"[Deconstructor] Created {len(course_data.get('modules', []))} modules, {total_lessons} lessons")
        db.close()
    except Exception as e:
        state["errors"].append(f"Deconstructor failed: {str(e)}")
        print(f"[Deconstructor] ERROR: {str(e)}")
        db.close()

    return state

def librarian_node(state: AgentState):
    """
    Librarian Agent: Collects raw material per lesson and stores it in Neo4j.
    Uses Wikipedia and DuckDuckGo to research each lesson topic.
    """
    if state.get("is_cached"):
        print("[Librarian] Research already cached. Skipping.")
        return state

    topic = state["topic"]
    db = KnowledgeGraph()
    lessons = db.get_all_lessons(topic)
    print(f"[Librarian] Researching {len(lessons)} lessons...")

    for i, lesson in enumerate(lessons):
        query = f"{lesson['title']} {lesson['description']}"
        print(f"[Librarian] ({i+1}/{len(lessons)}) Searching: {lesson['title']}")
        raw_info = search_combined(query)
        db.update_lesson_research(lesson["title"], raw_info)

    db.close()
    print("[Librarian] Research complete.")
    return state

def professor_node(state: AgentState):
    """
    Professor Agent: Produces educational content (explanation + interactive quiz) from raw notes.
    Generates two formats per lesson:
      1. A detailed explanation
      2. A 5-question multiple-choice quiz with correct answers clearly marked
    """
    topic = state["topic"]
    db = KnowledgeGraph()
    lessons = state.get("lessons", [])
    if not lessons:
        lessons = db.get_all_lessons(topic)

    # ── STRICT QUIZ FORMAT PROMPT ──
    # Designed so the app's parse_quiz() can reliably extract questions
    prompt = PromptTemplate.from_template(
        """You are an expert instructor creating educational content for the lesson "{lesson_title}".

Using the research notes below, write high-quality learning content.

Research Notes:
{raw_content}

You MUST produce exactly two sections with these EXACT markdown headers:

### Explanation

Write a clear, engaging, and detailed explanation of the topic. Use examples where helpful.
Aim for 3-5 paragraphs that are accessible to a learner encountering this for the first time.

### Quiz

Create exactly 5 multiple-choice questions. Each question MUST follow this EXACT format:

1. Question text goes here?
A) First option
B) Second option
C) Third option
D) Fourth option
E) Fifth option
Correct answer: A

2. Next question text goes here?
A) First option
B) Second option
C) Third option
D) Fourth option
E) Fifth option
Correct answer: C

QUIZ RULES:
- Number questions 1 through 5
- Each question has exactly 5 options labeled A) B) C) D) E)
- After each question's options, write "Correct answer: " followed by the letter (A, B, C, D, or E)
- Include a mix of conceptual and applied questions
- Do NOT add any extra text, explanations, or formatting between questions
"""
    )
    chain = prompt | llm

    print(f"[Professor] Generating content for {len(lessons)} lessons...")

    for i, lesson in enumerate(lessons):
        if lesson.get("generated_content"):
            print(f"[Professor] ({i+1}/{len(lessons)}) Skipping (cached): {lesson['title']}")
            continue

        print(f"[Professor] ({i+1}/{len(lessons)}) Writing: {lesson['title']}")

        response = chain.invoke({
            "lesson_title": lesson["title"],
            "raw_content": (lesson.get("raw_content") or "No notes available")[:3000]
        })

        db.update_lesson_generated_content(lesson["title"], response.content)
        lesson["generated_content"] = response.content

    db.close()
    print("[Professor] All content generated.")
    return state

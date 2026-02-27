import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

class KnowledgeGraph:
    def __init__(self):
        uri = os.getenv("NEO4J_URI")
        user = os.getenv("NEO4J_USERNAME")
        password = os.getenv("NEO4J_PASSWORD")
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def clear_database(self):
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    def create_course(self, topic: str):
        # Normalize incoming topic to avoid storing trailing/leading spaces
        norm_topic = topic.strip() if isinstance(topic, str) else topic
        with self.driver.session() as session:
            result = session.run(
                "MERGE (c:Course {topic: $topic}) RETURN elementId(c) AS id",
                topic=norm_topic
            )
            return result.single()["id"]

    def add_module(self, course_topic: str, module_title: str, order: int):
        # Normalize inputs to avoid storing titles with stray spaces
        norm_course = course_topic.strip() if isinstance(course_topic, str) else course_topic
        norm_module = module_title.strip() if isinstance(module_title, str) else module_title
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (c:Course {topic: $course_topic})
                MERGE (m:Module {title: $module_title})
                ON CREATE SET m.order = $order
                MERGE (c)-[:HAS_MODULE]->(m)
                RETURN elementId(m) AS id
                """,
                course_topic=norm_course, module_title=norm_module, order=order
            )
            return result.single()["id"]

    def add_lesson(self, module_title: str, lesson_title: str, description: str, order: int):
        # Normalize inputs
        norm_module = module_title.strip() if isinstance(module_title, str) else module_title
        norm_lesson = lesson_title.strip() if isinstance(lesson_title, str) else lesson_title
        norm_description = description.strip() if isinstance(description, str) else description
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (m:Module {title: $module_title})
                MERGE (l:Lesson {title: $lesson_title})
                ON CREATE SET l.description = $description, l.order = $order
                MERGE (m)-[:HAS_LESSON]->(l)
                RETURN elementId(l) AS id
                """,
                module_title=norm_module, lesson_title=norm_lesson, description=norm_description, order=order
            )
            return result.single()["id"]

    def update_lesson_research(self, lesson_title: str, raw_content: str):
        norm_lesson = lesson_title.strip() if isinstance(lesson_title, str) else lesson_title
        with self.driver.session() as session:
            session.run(
                """
                MATCH (l:Lesson {title: $lesson_title})
                SET l.raw_content = $raw_content
                """,
                lesson_title=norm_lesson, raw_content=raw_content
            )

    def update_lesson_generated_content(self, lesson_title: str, content: str):
        norm_lesson = lesson_title.strip() if isinstance(lesson_title, str) else lesson_title
        with self.driver.session() as session:
            session.run(
                """
                MATCH (l:Lesson {title: $lesson_title})
                SET l.generated_content = $content
                """,
                lesson_title=norm_lesson, content=content
            )

    def get_course_structure(self, topic: str):
        # Normalize topic used to match course nodes
        norm_topic = topic.strip() if isinstance(topic, str) else topic
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (c:Course {topic: $topic})-[:HAS_MODULE]->(m:Module)-[:HAS_LESSON]->(l:Lesson)
                RETURN m.title AS module, m.order AS m_order, 
                       l.title AS lesson, l.description AS description, l.order AS l_order,
                       l.raw_content AS raw_content, l.generated_content AS generated_content
                ORDER BY m_order, l_order
                """,
                topic=norm_topic
            )
            course = {}
            for record in result:
                mod = record["module"].strip() if isinstance(record["module"], str) else record["module"]
                if mod not in course:
                    course[mod] = []
                course[mod].append({
                    "title": record["lesson"].strip() if isinstance(record["lesson"], str) else record["lesson"],
                    "description": record["description"].strip() if isinstance(record["description"], str) and record["description"] is not None else record["description"],
                    "raw_content": record["raw_content"],
                    "generated_content": record["generated_content"]
                })
            return course

    def get_all_courses(self):
        """Return a list of all course topics stored in the database."""
        with self.driver.session() as session:
            result = session.run(
                "MATCH (c:Course) RETURN c.topic AS topic ORDER BY c.topic"
            )
            courses = [record["topic"].strip() if isinstance(record["topic"], str) else record["topic"] for record in result]
            return courses

    def get_all_lessons(self, topic: str):
        # Flattened lesson list for easy agent processing
        structure = self.get_course_structure(topic)
        lessons = []
        for module, module_lessons in structure.items():
            for lesson in module_lessons:
                lesson["module"] = module
                lessons.append(lesson)
        return lessons  


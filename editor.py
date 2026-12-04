import streamlit as st
import json
import uuid
import ast

if "course" in st.session_state:
  course = st.session_state["course"]

file = st.file_uploader("Upload your .json course file", type=".json")
if file:
  file = file.read()


elif st.button("New course"):
  file = """{
  "id": "fi-en",
  "title": "Finnish for English speakers",
  "from": "en",
  "to": "fi",
  "ui_language": "en",
  "description": "Learn Finnish step by step. Topics introduce useful words first, then build toward longer, more challenging phrases.",
  "units": [
    {
      "id": "greetings",
      "title": "Greetings & first words",
      "topic": "Difficulty 1 · Start with short greetings and essential words.",
      "notes": "Hola mean 'hello'",
      "lessons": [
        {
          "id": "hello",
          "title": "Say hello",
          "difficulty": "Easy",
          "description": "Greetings and polite words.",
          "questions": [
            {
              "type": "multiple_choice",
              "prompt": "How do you say ‘hello’ in Spanish?",
              "options": ["hola", "adiós", "gracias"],
              "answer": "hola"
            },
            {
              "type":"word_bank",
              "prompt":"Build the phrase for ‘good morning’. Use the word tiles in order.",
              "words":["üvvä","õõn","tere","omnikkoa"],
              "answer":"üvvä omnikkoa"
            },
            {
              "type": "write",
              "prompt": "Translate ‘thank you’ into Spanish.",
              "answer": "gracias",
              "accepted": ["gracias", "muchas gracias"]
            },
            {
              "type": "listen",
              "prompt": "Listen and choose the word you hear.",
              "audio": "hola.mp3",
              "options": ["hola", "perro", "agua"],
              "answer": "hola"
            },
            {
              "type": "match",
              "prompt": "Match each Spanish word with its meaning.",
              "pairs": [
                { "left": "hola", "right": "hello" },
                { "left": "gracias", "right": "thank you" },
                { "left": "adiós", "right": "goodbye" }
              ]
            }
          ]
        }
      ]
    }
  ]
}
"""

if file:
  course = json.loads(file)


@st.fragment()
def edit(file):
  if st.button("+ Add unit", type="primary", key="Add_unit"):
    course["units"].append({
    "id": f"unit_{uuid.uuid4().hex[:8]}",
    "title": "New unit",
    "topic": "New unit topic",
    "notes": "New unit notes",
    "lessons": []
    })
  title = st.text_input("Title", value=course["title"])
  course["title"] = title
  id = st.text_input("course ID", value=course["id"])
  course["id"] = id
  from_lang = st.text_input("From", value=course["from"])
  course["from"] = from_lang
  to_lang = st.text_input("To", value=course["to"])
  course["to"] = to_lang
  ui_lang = st.text_input("UI language", value=course["ui_language"])
  course["ui_language"] = ui_lang
  description = st.text_input("Description", value=course["description"])
  course["description"] = description

  unit_counter = 1

  for unit in course["units"]:
    with st.expander(f"Unit {unit_counter}", key=unit["id"]):
      unit_counter = unit_counter + 1
      unit_id = st.text_input("Unit ID", value=unit["id"], key=f"id_{unit['id']}")
      unit["id"] = unit_id
      unit_title = st.text_input("Unit title", value=unit["title"], key=f"title_{unit['id']}")
      unit["title"] = unit_title
      topic = st.text_input("Topic", value=unit["topic"], key=f"topic_{unit['id']}")
      unit["topic"] = topic
      notes = st.text_area("Notes", value=unit["notes"], key=f"notes_{unit['id']}")
      unit["notes"] = notes
      with st.container(border=True):
        st.markdown(notes)
        lesson_counter = 1
      if st.button("+ Add lesson", type="primary", key=uuid.uuid4().hex[:8]):
        unit["lessons"].append({
        "id": f"lesson_{uuid.uuid4().hex[:8]}",
        "title": "New lesson",
        "difficulty": "New lesson difficulty",
        "description": "New lesson description",
        "questions": []
          })
      st.session_state["course"] = course
      st.rerun()
      for lesson in unit["lessons"]:
        with st.expander(f"Lesson {lesson_counter}", key=lesson["id"]):
          lesson_title = st.text_input("Lesson title", value=lesson["title"], key=f"lesson_title_{lesson["id"]}")
          lesson["title"] = lesson_title
          lesson_id = st.text_input("Lesson ID", value=lesson["id"], key=f"lesson_id_{lesson["id"]}")
          lesson["id"] = lesson_id
          difficulty = st.text_input("Lesson difficulty", value=lesson["difficulty"], key=f"lesson_diffficulty_{lesson["id"]}")
          lesson["difficulty"] = difficulty
          lesson_description = st.text_input("Lesson description", value=lesson["description"], key=f"lesson_description_{lesson["id"]}")
          lesson["description"] = lesson_description
          question_counter = 0
          for question in lesson["questions"]:
            question_counter = question_counter + 1
            @st.fragment()
            def edit_questions(question : dict):
              st.write(question)
              with st.expander(f"Question {question_counter}"):
                st.header(question["type"])
                if question["type"] == "multiple_choice":
                
                  prompt = st.text_input("Prompt", value=question["prompt"], key=uuid.uuid4().hex[:8])
                  question["prompt"] = prompt
                  options = st.text_input("Options", value=question["options"], key=uuid.uuid4().hex[:8])
                  question["options"] = ast.literal_eval(options)
                  answer = st.text_input("Answer", value=question["answer"], key=uuid.uuid4().hex[:8])
                  question["answer"] = answer
                elif question["type"] == "write":
                
                  prompt = st.text_input("Prompt", value=question["prompt"], key=uuid.uuid4().hex[:8])
                  question["prompt"] = prompt
                  answer = st.text_input("Best answer", value=question["answer"], key=uuid.uuid4().hex[:8])
                  question["answer"] = answer
                  accepted = st.text_input("Other accepted answers", value=question["accepted"], key=uuid.uuid4().hex[:8])
                  question["accepted"] = ast.literal_eval(accepted)
                elif question["type"] == "listen":
                
                  prompt = st.text_input("Prompt", value=question["prompt"], key=uuid.uuid4().hex[:8])
                  question["prompt"] = prompt
                  audio = st.text_input("Audio", value=question["audio"], key=uuid.uuid4().hex[:8])
                  question["audio"] = audio
                  options = st.text_input("Options", value=question["options"], key=uuid.uuid4().hex[:8])
                  question["options"] = ast.literal_eval(options)
                  answer = st.text_input("Answer", value=question["answer"], key=uuid.uuid4().hex[:8])
                  question["answer"] = answer
                elif question["type"] == "word_bank":
                
                  prompt = st.text_input("Prompt", value=question["prompt"], key=uuid.uuid4().hex[:8])
                  question["prompt"] = prompt
                  words = st.text_input("Options", value=question["words"], key=uuid.uuid4().hex[:8])
                  question["words"] = ast.literal_eval(words)
                  answer = st.text_input("Answer", value=question["answer"], key=uuid.uuid4().hex[:8])
                  question["answer"] = answer
            edit_questions(question)
  st.write(course)
  file = json.dumps(course)
  st.download_button(
    label="Export file",
    data=file,
    file_name="course.json",
    icon=":material/download:",
)

    
edit(file)

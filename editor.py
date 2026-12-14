"""Streamlit editor for Igor course JSON files."""

from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any

import streamlit as st


QUESTION_TYPES = (
    "multiple_choice",
    "listen",
    "write",
    "word_bank",
    "gap",
    "match",
    "audio_match",
)
PROTECTED_FIELDS = {"id", "title", "from", "to", "ui_language", "description", "units", "lessons", "questions"}
STRUCTURAL_LISTS = {"units", "lessons", "questions"}


def new_id() -> str:
    """Return a full UUID for generated course and content IDs."""
    return str(uuid.uuid4())


def new_course() -> dict[str, Any]:
    return {
        "id": new_id(),
        "title": "New course",
        "from": "en",
        "to": "",
        "ui_language": "en",
        "description": "",
        "units": [],
    }


def question_template(question_type: str) -> dict[str, Any]:
    """Create an editable starter question for every type rendered by app.py."""
    common = {"type": question_type, "prompt": ""}
    if question_type in ("multiple_choice", "listen"):
        common.update({"options": ["Option 1", "Option 2", "Option 3"], "answer": "Option 1"})
        if question_type == "listen":
            common["audio_text"] = ""
            common["audio"] = ""
    elif question_type == "write":
        common.update({"answer": "", "accepted": [""]})
    elif question_type == "word_bank":
        common.update({"words": ["word 1", "word 2"], "answer": ""})
    elif question_type == "gap":
        common.update({"sentence": "___", "answer": ""})
    elif question_type in ("match", "audio_match"):
        common["pairs"] = [{"left": "", "right": ""}]
        if question_type == "audio_match":
            common["pairs"][0].update({"audio": "", "audio_text": ""})
    return common


def stable_key(path: tuple[Any, ...], suffix: str = "value") -> str:
    """Make widget keys stable across Streamlit reruns and safe for arbitrary JSON keys."""
    encoded = json.dumps([str(part) for part in path], ensure_ascii=False)
    digest = hashlib.sha1(encoded.encode("utf-8")).hexdigest()[:16]
    return f"{st.session_state.editor_token}_{digest}_{suffix}"


def default_list_item(items: list[Any], parent: Any = None, key: Any = None) -> Any:
    if (
        isinstance(parent, dict)
        and str(key).casefold() == "pairs"
        and str(parent.get("type", "")).casefold() == "match"
    ):
        return {"left": "", "right": ""}
    if items:
        first = items[0]
        if isinstance(first, dict):
            return {}
        if isinstance(first, list):
            return []
        if isinstance(first, bool):
            return False
        if isinstance(first, (int, float)):
            return 0
        if first is None:
            return None
        return ""
    return ""


def protected_field(key: Any) -> bool:
    return str(key).casefold() in PROTECTED_FIELDS


def render_value(parent: Any, key: Any, path: tuple[Any, ...], label: str) -> None:
    """Render and update editable JSON values; required fields and IDs cannot be removed."""
    if str(key).casefold() == "id":
        return
    value = parent[key]

    if isinstance(value, dict):
        with st.expander(label, expanded=False):
            for child_key in list(value):
                if str(child_key).casefold() == "id":
                    continue
                child_path = path + (child_key,)
                if protected_field(child_key):
                    render_value(value, child_key, child_path, str(child_key))
                    continue
                left, right = st.columns([8, 1])
                with left:
                    render_value(value, child_key, child_path, str(child_key))
                with right:
                    st.write("")
                    if st.button("✕", key=stable_key(child_path, "remove"), help=f"Remove {child_key}"):
                        del value[child_key]
                        st.rerun(scope="fragment")

            add_col, button_col = st.columns([4, 1])
            with add_col:
                new_key = st.text_input("New field name", key=stable_key(path, "new_field_name"), label_visibility="collapsed", placeholder="New field name")
            with button_col:
                if st.button("+ Field", key=stable_key(path, "add_field")):
                    clean_key = new_key.strip()
                    if not clean_key:
                        st.warning("Enter a field name first.")
                    elif clean_key.casefold() == "id":
                        st.warning("ID fields are generated automatically and cannot be edited.")
                    elif clean_key in value:
                        st.warning("That field already exists.")
                    else:
                        value[clean_key] = ""
                        st.rerun(scope="fragment")
        return

    if isinstance(value, list):
        if str(key).casefold() in STRUCTURAL_LISTS:
            # Keep required course structure visible without the generic expander or
            # per-item delete controls. Units, lessons, and questions have dedicated editors.
            st.markdown(f"**{label} ({len(value)})**")
            for index, item in enumerate(value):
                render_list_item(value, index, path + (index,))
            if st.button("+ Add item", key=stable_key(path, "add_item")):
                value.append(default_list_item(value, parent, key))
                st.rerun(scope="fragment")
        else:
            with st.expander(f"{label} ({len(value)} items)", expanded=False):
                for index in range(len(value)):
                    item_path = path + (index,)
                    item_col, remove_col = st.columns([8, 1])
                    with item_col:
                        render_list_item(value, index, item_path)
                    with remove_col:
                        st.write("")
                        if st.button("✕", key=stable_key(item_path, "remove"), help="Remove item"):
                            del value[index]
                            st.rerun(scope="fragment")
                if st.button("+ Add item", key=stable_key(path, "add_item")):
                    value.append(default_list_item(value, parent, key))
                    st.rerun(scope="fragment")
        return

    parent[key] = render_scalar(value, label, path)


def render_list_item(items: list[Any], index: int, path: tuple[Any, ...]) -> None:
    value = items[index]
    label = f"Item {index + 1}"
    if isinstance(value, dict):
        with st.expander(label, expanded=False):
            for child_key in list(value):
                if str(child_key).casefold() == "id":
                    continue
                child_path = path + (child_key,)
                if protected_field(child_key):
                    render_value(value, child_key, child_path, str(child_key))
                    continue
                left, right = st.columns([8, 1])
                with left:
                    render_value(value, child_key, child_path, str(child_key))
                with right:
                    if st.button("✕", key=stable_key(child_path, "remove"), help=f"Remove {child_key}"):
                        del value[child_key]
                        st.rerun(scope="fragment")
            add_col, button_col = st.columns([4, 1])
            with add_col:
                new_key = st.text_input("New field name", key=stable_key(path, "new_field_name"), label_visibility="collapsed", placeholder="New field name")
            with button_col:
                if st.button("+ Field", key=stable_key(path, "add_field")):
                    clean_key = new_key.strip()
                    if not clean_key:
                        st.warning("Enter a field name first.")
                    elif clean_key.casefold() == "id":
                        st.warning("ID fields are generated automatically and cannot be edited.")
                    elif clean_key in value:
                        st.warning("That field already exists.")
                    else:
                        value[clean_key] = ""
                        st.rerun(scope="fragment")
    elif isinstance(value, list):
        render_value(items, index, path, label)
    else:
        items[index] = render_scalar(value, label, path)


def render_scalar(value: Any, label: str, path: tuple[Any, ...]) -> Any:
    key = stable_key(path)
    if isinstance(value, bool):
        return st.checkbox(label, value=value, key=key)
    if isinstance(value, int) and not isinstance(value, bool):
        return st.number_input(label, value=value, step=1, key=key)
    if isinstance(value, float):
        return st.number_input(label, value=value, key=key)
    if value is None:
        kinds = ["null", "string", "number", "boolean"]
        selected = st.selectbox(label, kinds, key=stable_key(path, "null_type"))
        if selected == "null":
            return None
        if selected == "string":
            return st.text_input(f"{label} value", key=stable_key(path, "null_string"))
        if selected == "number":
            return st.number_input(f"{label} value", value=0.0, key=stable_key(path, "null_number"))
        return st.checkbox(f"{label} value", value=False, key=stable_key(path, "null_bool"))

    text = str(value)
    if str(path[-1]).casefold() == "notes":
        return st.text_area(label, value=text, key=key, height=200)
    if "\n" in text or len(text) > 120:
        return st.text_area(label, value=text, key=key, height=120)
    return st.text_input(label, value=text, key=key)


def add_unit(course: dict[str, Any]) -> None:
    course.setdefault("units", []).append({
        "id": new_id(),
        "title": "New unit",
        "topic": "",
        "notes": "",
        "lessons": [],
    })


@st.fragment
def render_course(course: dict[str, Any]) -> None:
    st.subheader("Course details")
    for key in list(course):
        if str(key).casefold() == "units":
            continue
        render_value(course, key, ("course", key), str(key))

    if not isinstance(course.get("units"), list):
        st.error("The course 'units' field must be a list to use the lesson editor. You can edit or replace it above.")
        return

    st.subheader("Course structure")
    for unit_index, unit in enumerate(course["units"]):
        if not isinstance(unit, dict):
            st.warning(f"Unit {unit_index + 1} is not an object. Edit it under Course details to make it editable as a unit.")
            continue
        with st.expander(f"Unit {unit_index + 1}: {unit.get('title', 'Untitled unit')}", expanded=False):
            for field in list(unit):
                if str(field).casefold() in ("id", "lessons"):
                    continue
                render_value(unit, field, ("unit", unit_index, field), str(field))

            if "notes" in unit:
                st.markdown("**Preview notes**")
                with st.container(border=True):
                    st.markdown(str(unit.get("notes") or ""))

            lessons = unit.setdefault("lessons", [])
            if not isinstance(lessons, list):
                st.error("The unit 'lessons' field must be a list.")
                continue
            for lesson_index, lesson in enumerate(lessons):
                if not isinstance(lesson, dict):
                    st.warning(f"Lesson {lesson_index + 1} is not an object.")
                    continue
                with st.expander(f"Lesson {lesson_index + 1}: {lesson.get('title', 'Untitled lesson')}", expanded=False):
                    for field in list(lesson):
                        if str(field).casefold() in ("id", "questions"):
                            continue
                        render_value(lesson, field, ("lesson", unit_index, lesson_index, field), str(field))
                    questions = lesson.setdefault("questions", [])
                    if not isinstance(questions, list):
                        st.error("The lesson 'questions' field must be a list.")
                        continue
                    for question_index, question in enumerate(questions):
                        if isinstance(question, dict):
                            qtype = question.get("type", "question")
                            with st.expander(f"Question {question_index + 1}: {qtype}", expanded=False):
                                for field in list(question):
                                    if str(field).casefold() == "id":
                                        continue
                                    render_value(question, field, ("question", unit_index, lesson_index, question_index, field), str(field))
                        else:
                            render_list_item(questions, question_index, ("question", unit_index, lesson_index, question_index))
                    container = st.container(border=True)
                    qtype = container.selectbox(
                        "Question type to add",
                        QUESTION_TYPES,
                        key=stable_key(("lesson", unit_index, lesson_index), "question_type"),
                    )
                    if container.button("+ Add question", key=stable_key(("lesson", unit_index, lesson_index), "add_question")):
                        questions.append(question_template(qtype))
                        st.rerun(scope="fragment")
            if st.button("+ Add lesson", key=stable_key(("unit", unit_index), "add_lesson")):
                lessons.append({
                    "id": new_id(),
                    "title": "New lesson",
                    "difficulty": "Easy",
                    "description": "",
                    "questions": [],
                })
                st.rerun(scope="fragment")
    if st.button("+ Add unit", type="primary", key=stable_key(("course",), "add_unit")):
        add_unit(course)
        st.rerun(scope="fragment")


def load_uploaded_course(uploaded_file: Any) -> None:
    try:
        raw = uploaded_file.getvalue()
        course = json.loads(raw.decode("utf-8-sig"))
        if not isinstance(course, dict):
            raise ValueError("The JSON top level must be an object.")
        # A course's public ID is always generated by the editor, not supplied by an upload.
        course["id"] = new_id()
        st.session_state.course = course
        st.session_state.editor_token = uuid.uuid4().hex
        st.session_state.load_error = None
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        st.session_state.load_error = f"Could not load course JSON: {exc}"


st.set_page_config(page_title="Igor · Course editor", page_icon="🐢", layout="wide")
st.title("🐢 Igor course editor")
st.caption("Create or upload a course, edit its JSON fields, then export a course.json file.")

if "editor_token" not in st.session_state:
    st.session_state.editor_token = uuid.uuid4().hex
if "course" not in st.session_state:
    st.session_state.course = None

uploaded = st.file_uploader("Upload an existing course", type=["json"], help="Choose a course JSON file to edit.")
load_col, new_col = st.columns(2)
with load_col:
    if st.button("Load uploaded course", disabled=uploaded is None, use_container_width=True):
        load_uploaded_course(uploaded)
with new_col:
    if st.button("Create a new course", type="primary", use_container_width=True):
        st.session_state.course = new_course()
        st.session_state.editor_token = uuid.uuid4().hex
        st.session_state.load_error = None

if st.session_state.get("load_error"):
    st.error(st.session_state.load_error)

course = st.session_state.course
if course is not None:
    st.info(f"Course ID: `{course['id']}` · This UUID is generated automatically and cannot be edited.")
    render_course(course)
    st.divider()
    export_name = st.text_input("Export filename", value="course.json", key="export_filename")
    if not export_name.strip():
        export_name = "course.json"
    if not export_name.lower().endswith(".json"):
        export_name += ".json"
    st.download_button(
        "Export course JSON",
        data=json.dumps(course, ensure_ascii=False, indent=2) + "\n",
        file_name=export_name,
        mime="application/json",
        type="primary",
    )

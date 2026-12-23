import os
import streamlit as st
from typing import TypedDict, Optional
from offline_review import review_python
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI

# Load credentials and model configuration from the environment.
st.set_page_config(page_title="AI-Assisted Code Review", page_icon="🔍")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")
AI_CONFIGURED = bool(GOOGLE_API_KEY and GEMINI_MODEL)
ai_model = None

def generate_response(prompt):
    response = ai_model.invoke(prompt).content
    if isinstance(response, str):
        return response
    return "\n".join(block.get("text", "") if isinstance(block, dict) else str(block) for block in response)

# Define State Structure
class ReviewState(TypedDict):
    feedback_notes: Optional[str] = None
    review_history: Optional[str] = None
    source_code: Optional[str] = None
    programming_language: Optional[str] = None
    skill_rating: Optional[str] = None
    iteration_count: Optional[int] = None
    comparison_result: Optional[str] = None
    original_code: Optional[str] = None
    improved_code: Optional[str] = None

# Create Workflow
graph = StateGraph(ReviewState)

# Define Prompts
review_prompt = "You are a code reviewer proficient in {}. Analyze the given code, adhere to best practices, and identify potential issues. Provide human-like feedback as bullet points.\nCode:\n {}"
rewrite_prompt = "You are a developer skilled in {}. Improve the given code by implementing the following recommendations:\n {} \n Code:\n {} \n Output only the modified code."
rating_prompt = "Evaluate the coder's proficiency on a scale of 1 to 10 based on the review cycle and provide a brief reason.\nCode review:\n {} \n"
comparison_prompt = "Examine and rate both the original and revised code snippets on a scale of 1 to 10. Provide separate ratings for original code and optimized code.\nRevised Code: \n {} \n Original Code: \n {}"
feedback_verification_prompt = "Have all the concerns raised in the feedback been addressed in the updated code? Reply with 'Yes' or 'No'.\nCode: \n {} \n Feedback: \n {} \n"
optimization_prompt = "Enhance the following code for better efficiency and readability while preserving functionality. Give the best available code in that functionality.\nCode:\n {}"

# Define Workflow Steps
def review_code(state):
    feedback_notes = generate_response(review_prompt.format(state['programming_language'], state['source_code']))
    return {'review_history': state['review_history'] + "\nREVIEWER:\n" + feedback_notes, 'feedback_notes': feedback_notes, 'iteration_count': state['iteration_count'] + 1}

def refine_code(state):
    updated_code = generate_response(rewrite_prompt.format(state['programming_language'], state['feedback_notes'], state['source_code']))
    return {'review_history': state['review_history'] + '\nDEVELOPER:\n' + updated_code, 'source_code': updated_code}

def optimize_code(state):
    improved_code = generate_response(optimization_prompt.format(state['source_code']))
    return {'improved_code': improved_code}

def finalize_review(state):
    skill_rating = generate_response(rating_prompt.format(state['review_history']))
    comparison_result = generate_response(comparison_prompt.format(state['source_code'], state['original_code']))
    return {'skill_rating': skill_rating, 'comparison_result': comparison_result}

# Add Nodes to Workflow
graph.add_node("review_code", review_code)
graph.add_node("refine_code", refine_code)
graph.add_node("optimize_code", optimize_code)
graph.add_node("finalize_review", finalize_review)

def check_review_completion(state):
    if state['iteration_count'] >= 5:
        return 'finalize_review'
    response = generate_response(feedback_verification_prompt.format(state['source_code'], state['feedback_notes']))
    return 'finalize_review' if response.strip().rstrip('.').casefold() == 'yes' else 'refine_code'

graph.add_conditional_edges("review_code", check_review_completion, {"finalize_review": "finalize_review", "refine_code": "refine_code"})
graph.set_entry_point("review_code")
graph.add_edge('refine_code', "review_code")
graph.add_edge('finalize_review', "optimize_code")
graph.add_edge('optimize_code', END)

# Streamlit UI
st.title("🔍 AI-Assisted Code Review")
st.caption("Review, refine and compare code with a Gemini-powered LangGraph workflow.")
st.sidebar.header("Project Settings")
options = ["Offline Python checks"] + (["Gemini AI review"] if AI_CONFIGURED else [])
mode = st.sidebar.radio("Review mode", options)
if mode == "Offline Python checks":
    st.info("Offline demo: deterministic Python syntax and pattern checks. No AI model, network call, code execution or quality score.")
    programming_language = "Python"
    sample = """def collect(value, items=[]):
    try:
        items.append(value)
    except:
        pass
    return items
"""
    source_code = st.text_area("Python snippet", value=sample, height=210)
else:
    st.warning("Only submit code authorized for the configured AI provider. Do not paste confidential code, credentials or personal data. Model scores and suggestions are illustrative and require testing.")
    programming_language = st.sidebar.selectbox("Language", ["Python", "C", "Java", "C++", "JavaScript", "C#", "Go", "Other"])
    source_code = st.text_area("Paste your code", height=250)

if not AI_CONFIGURED:
    st.sidebar.caption("AI mode is unavailable until GOOGLE_API_KEY and GEMINI_MODEL are configured securely.")

if st.button("Start Review Process", type="primary"):
    if not source_code.strip():
        st.warning("Paste a code snippet before starting the review.")
        st.stop()
    if mode == "Offline Python checks":
        findings = review_python(source_code)
        st.metric("Patterns identified", len(findings))
        if findings:
            for finding in findings:
                st.markdown(f"**Line {finding.line} · {finding.category}**")
                st.write(finding.message)
        else:
            st.success("No findings from these limited syntax and pattern checks. Other issues may still exist.")
        st.caption("These checks are a small educational demonstration, not a complete review.")
        st.code(source_code, language="python")
    else:
        try:
            ai_model = ChatGoogleGenerativeAI(model=GEMINI_MODEL, google_api_key=GOOGLE_API_KEY)
            with st.spinner("Reviewing code..."):
                workflow = graph.compile()
                process = workflow.invoke({"review_history": source_code, "source_code": source_code, "original_code": source_code, "programming_language": programming_language, "iteration_count": 0}, {"recursion_limit": 100})
        except Exception:
            st.error("The AI review could not complete. Check the model configuration, credentials or provider availability, then retry.")
            st.stop()
        st.subheader("Review History")
        st.text_area("Review Process", process["review_history"], height=250)
        st.subheader("Original Code")
        st.code(process["original_code"], language=programming_language.lower())
        st.subheader("Suggested Revision — not tested")
        st.code(process["improved_code"], language=programming_language.lower())
        st.subheader("Illustrative Model Rating")
        st.write(process["skill_rating"])
        st.metric("Iterations", process["iteration_count"])
        st.subheader("Code Comparison")
        st.text_area("Comparison", process["comparison_result"], height=150)

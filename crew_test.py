from crewai import Agent, Task, Crew
import os
import smtplib
from email.mime.text import MIMEText
import schedule
import time
from crewai.llm import LLM
from crewai.llms.base_llm import BaseLLM

#  Mock LLM (for offline testing)
class MockLLM(BaseLLM):
    def __init__(self, model: str = "mock-model", **kwargs):
        super().__init__(model=model, **kwargs)

    def call(self, messages, **kwargs):
        if isinstance(messages, str):
            text = messages
        else:
            try:
                text = " ".join(m.get("content", "") for m in messages)
            except Exception:
                text = str(messages)

        if "Search and collect insights" in text or "latest trends" in text:
            return (
                "- AI model scaling continues with sparse mixture-of-experts.\n"
                "- Multimodal models and retrieval-augmented generation remain popular.\n"
                "- More efficient fine-tuning and instruction tuning methods emerging."
            )
        return (
            "AI trends summary: Models are improving, tool use is growing, and costs are being optimized."
        )


def get_preferred_llm(model_hint: str | None = None):
    openai_key = os.environ.get("API_KEY")   
    if openai_key:
        model = model_hint or "gpt-4.1-mini"
        try:
            return LLM(model=f"openai/{model}", api_key=openai_key)
        except Exception:
            return MockLLM(model="mock-fallback")
    return MockLLM(model=model_hint or "mock-model")

#  Email sender

def send_email_report(subject, body):
    FROM_EMAIL = os.environ.get("FROM_EMAIL", "zackk0405@gmail.com")
    TO_EMAIL = os.environ.get("TO_EMAIL", "asimbin8@gmail.com")
    APP_PASSWORD = os.environ.get("ezcthoywgdwnkkvr")  

    if not APP_PASSWORD:
        print(" Error: GMAIL_APP_PASSWORD environment variable not set. Please set it to your Gmail app password.")
        return

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = FROM_EMAIL
    msg["To"] = TO_EMAIL

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(FROM_EMAIL, APP_PASSWORD)
            smtp.send_message(msg)
        print(" Email sent successfully!")
    except Exception as e:
        print(" Email sending failed:", e)


def run_ai_report():
    print("\n Running CrewAI AI Trends Report...\n")

    researcher = Agent(
        role="Researcher",
        goal="Find and summarize the latest news and developments in artificial intelligence.",
        backstory="You are a world-class AI researcher tracking cutting-edge AI progress.",
        llm=get_preferred_llm("gpt-4.1-mini")
    )

    writer = Agent(
        role="Writer",
        goal="Convert research into a concise, engaging summary.",
        backstory="You are a professional technology writer who explains complex topics simply.",
        llm=get_preferred_llm("gpt-4.1-mini")
    )

    research_task = Task(
        description="Search and collect insights about the latest trends and advancements in AI.",
        expected_output="A detailed bullet-point list of the latest AI advancements.",
        agent=researcher
    )

    write_task = Task(
        description="Write a short 3-paragraph summary of the AI trends based on the research findings.",
        expected_output="A clear, well-written report on current AI developments.",
        agent=writer
    )

    crew = Crew(
        agents=[researcher, writer],
        tasks=[research_task, write_task],
        verbose=True
    )

    result = crew.kickoff()

    print("\n Final Report Generated:\n")
    print(result)

    # --- Send report by email ---
    send_email_report(" Daily CrewAI Report", str(result))

    print("\n Daily AI Report complete & emailed.\n")

# For testing: Run once immediately
run_ai_report()


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal
from security import (
    detect_prompt_injection,
    security_response,
    is_valid_role,
    has_permission
)
from security import detect_prompt_injection, security_response
app = FastAPI(title="Human-Like AI School Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

@app.get("/")
def root():
    return {"message": "AI School Assistant Backend is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}

from data import students, teachers


@app.get("/api/student/{student_id}")
def get_student(student_id: str):
    student = students.get(student_id)

    if not student:
        return {"error": "Student not found"}

    return student

class UserRequest(BaseModel):
    name: str
    role: Literal["student", "parent", "teacher", "principal"]


ROLE_PERMISSIONS = {
    "student": [
        "view_own_attendance",
        "view_own_homework",
        "view_exam_information"
    ],
    "parent": [
        "view_child_attendance",
        "view_child_homework",
        "view_exam_information",
        "contact_teacher"
    ],
    "teacher": [
        "view_class_attendance",
        "view_class_homework",
        "contact_parent"
    ],
    "principal": [
        "view_school_statistics",
        "view_class_attendance",
        "view_school_information"
    ]
}


@app.post("/validate-user")
def validate_user(user: UserRequest):
    return {
        "name": user.name,
        "role": user.role,
        "permissions": ROLE_PERMISSIONS[user.role],
        "authenticated": True
    }

@app.get("/api/student/{student_id}/attendance")
def get_attendance(student_id: str):
    student = students.get(student_id)

    if not student:
        return {"error": "Student not found"}

    return {
        "student": student["name"],
        "attendance": student["attendance"]
    }


@app.get("/api/teacher/{teacher_id}")
def get_teacher(teacher_id: str):
    teacher = teachers.get(teacher_id)

    if not teacher:
        return {"error": "Teacher not found"}

    return teacher

def attendance_response(student, language):
    name = student["name"]
    attendance = student["attendance"]
    recent = student.get("recent_attendance", "N/A")

    responses = {
        "English": f"Hi {name}! Your current attendance is {attendance}%. Your recent attendance is {recent}%.",
        "Hindi": f"नमस्ते {name}! आपकी वर्तमान उपस्थिति {attendance}% है। आपकी हाल की उपस्थिति {recent}% है।",
        "Tamil": f"வணக்கம் {name}! உங்கள் தற்போதைய வருகை {attendance}% ஆகும். உங்கள் சமீபத்திய வருகை {recent}% ஆகும்.",
        "Telugu": f"హలో {name}! మీ ప్రస్తుత హాజరు {attendance}% ఉంది. మీ ఇటీవలి హాజరు {recent}% ఉంది.",
        "Marathi": f"नमस्कार {name}! तुमची सध्याची उपस्थिती {attendance}% आहे. तुमची अलीकडील उपस्थिती {recent}% आहे.",
        "Bengali": f"হ্যালো {name}! আপনার বর্তমান উপস্থিতি {attendance}%। আপনার সাম্প্রতিক উপস্থিতি {recent}%।",
        "Gujarati": f"નમસ્તે {name}! તમારી વર્તમાન હાજરી {attendance}% છે. તમારી તાજેતરની હાજરી {recent}% છે.",
        "Punjabi": f"ਸਤ ਸ੍ਰੀ ਅਕਾਲ {name}! ਤੁਹਾਡੀ ਮੌਜੂਦਾ ਹਾਜ਼ਰੀ {attendance}% ਹੈ। ਤੁਹਾਡੀ ਹਾਲੀਆ ਹਾਜ਼ਰੀ {recent}% ਹੈ।",
        "Kannada": f"ಹಲೋ {name}! ನಿಮ್ಮ ಪ್ರಸ್ತುತ ಹಾಜರಾತಿ {attendance}% ಇದೆ. ನಿಮ್ಮ ಇತ್ತೀಚಿನ ಹಾಜರಾತಿ {recent}% ಇದೆ.",
        "Malayalam": f"ഹലോ {name}! നിങ്ങളുടെ നിലവിലെ ഹാജർ {attendance}% ആണ്. നിങ്ങളുടെ സമീപകാല ഹാജർ {recent}% ആണ്.",
        "Urdu": f"السلام علیکم {name}! آپ کی موجودہ حاضری {attendance}% ہے۔ آپ کی حالیہ حاضری {recent}% ہے۔"
    }

    return responses.get(language, responses["English"])
def generate_ai_response(
    message: str,
    role: str,
    language: str = "English",
    history: list[dict] = []
):

    role_personas = {
        "student": """
You are XYZ AI speaking to a student.

Your personality:
- Friendly
- Encouraging
- Simple and easy to understand
- Helpful like a school assistant

You help students with:
- Homework
- Exams
- Attendance
- Subjects
- School information

Do not use overly formal language.
""",

        "parent": """
You are XYZ AI speaking to a parent.

Your personality:
- Respectful
- Clear
- Reassuring
- Professional

You help parents with:
- Their child's attendance
- Homework
- Exams
- Academic information
- Teacher communication

Never reveal private information about another student.
""",

        "teacher": """
You are XYZ AI speaking to a teacher.

Your personality:
- Professional
- Concise
- Helpful
- Data-oriented

You help teachers with:
- Class attendance
- Homework
- Student academic information
- Parent communication

Do not expose information outside the teacher's permitted access.
""",

        "principal": """
You are XYZ AI speaking to a principal.

Your personality:
- Highly professional
- Concise
- Analytical
- Management-focused

You help with:
- School statistics
- Attendance trends
- Class information
- School-level information

Do not expose unnecessary private student information.
"""
    }

    conversation = ""

    for item in history[-6:]:
        conversation += f"""
User: {item.get('message', '')}
Assistant: {item.get('response', '')}
"""

    prompt = f"""
You are XYZ AI, a human-like school assistant.

USER ROLE:
{role}

PREFERRED LANGUAGE:
{language}

ROLE-SPECIFIC PERSONA:
{role_personas[role]}

GENERAL RULES:
- Stay in character according to the user's role.
- Be natural and conversational.
- Be helpful and concise.
- Speak naturally like a friendly school assistant.
- Understand follow-up questions using previous conversation context.
- Do not repeat the same response unnecessarily.
- If the user says hello or greets you, respond with a natural greeting.
- If the question is unclear, politely ask for clarification.
- Always respond in the user's preferred language.
- Never invent school records.
- Never reveal another student's private information.
- Never pretend to be a human.
- Never claim actions that you cannot actually perform.
- If staff intervention is needed, say that the request can be escalated.

PREVIOUS CONVERSATION:
{conversation}

CURRENT USER MESSAGE:
{message}

Respond naturally according to the user's role and preferred language.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )

    return response.text


class ChatRequest(BaseModel):
    message: str
    role: Literal["student", "parent", "teacher", "principal"]
    user_id: str
    language: str = "English"
    history: list[dict] = []

def detect_intent(message: str, language: str = "English"):
    text = message.lower()

    attendance_keywords = [
        # English
        "attendance", "absent", "present",

        # Hindi
        "उपस्थिति", "हाजिरी", "अटेंडेंस", "अनुपस्थिति",

        # Tamil
        "வருகை", "வருகைப்பதிவு",

        # Telugu
        "హాజరు", "హాజరీ",

        # Marathi
        "उपस्थिती", "हजेरी",

        # Bengali
        "উপস্থিতি", "হাজিরা",

        # Gujarati
        "હાજરી", "ઉપસ્થિતિ",

        # Punjabi
        "ਹਾਜ਼ਰੀ", "ਹਾਜਰੀ",

        # Kannada
        "ಹಾಜರಾತಿ", "ಹಾಜರಿ",

        # Malayalam
        "ഹാജർ", "ഹാജരാകൽ",

        # Urdu
        "حاضری", "حاضر"
    ]

    homework_keywords = [
        "homework", "assignment",
        "गृहकार्य", "होमवर्क",
        "வீட்டுப்பாடம்",
        "హోంవర్క్",
        "गृहपाठ",
        "বাড়ির কাজ",
        "ગૃહકાર્ય",
        "ਘਰ ਦਾ ਕੰਮ",
        "ಮನೆಕೆಲಸ",
        "ഹോംവർക്ക്",
        "ہوم ورک"
    ]

    exam_keywords = [
        "exam", "test", "examination", "marks", "result",
        "परीक्षा", "टेस्ट", "अंक", "परिणाम",
        "தேர்வு", "மதிப்பெண்",
        "పరీక్ష", "మార్కులు", "ఫలితం",
        "परीक्षा", "गुण",
        "পরীক্ষা", "নম্বর", "ফলাফল",
        "પરીક્ષા", "ગુણ", "પરિણામ",
        "ਪ੍ਰੀਖਿਆ", "ਅੰਕ", "ਨਤੀਜਾ",
        "ಪರೀಕ್ಷೆ", "ಅಂಕಗಳು",
        "പരീക്ഷ", "മാർക്ക്",
        "امتحان", "نمبر", "نتیجہ"
    ]

    teacher_keywords = [
        "teacher", "contact teacher", "talk to teacher",
        "शिक्षक", "टीचर", "अध्यापक",
        "ஆசிரியர்",
        "ఉపాధ్యాయుడు",
        "शिक्षक",
        "শিক্ষক",
        "શિક્ષક",
        "ਅਧਿਆਪਕ",
        "ಶಿಕ್ಷಕ",
        "അധ്യാപകൻ",
        "استاد"
    ]

    school_management_keywords = [
        "principal", "school management", "management",
        "प्रधानाचार्य", "प्रिंसिपल", "स्कूल प्रबंधन",
        "முதல்வர்",
        "ప్రిన్సిపాల్",
        "मुख्याध्यापक",
        "প্রধান শিক্ষক",
        "આચાર્ય",
        "ਪ੍ਰਿੰਸੀਪਲ",
        "ಪ್ರಾಂಶುಪಾಲ",
        "പ്രിൻസിപ്പൽ",
        "پرنسپل"
    ]

    if any(word in text for word in attendance_keywords):
        return "attendance"

    if any(word in text for word in homework_keywords):
        return "homework"

    if any(word in text for word in exam_keywords):
        return "exam"

    if any(word in text for word in teacher_keywords):
        return "teacher_contact"

    if any(word in text for word in school_management_keywords):
        return "school_management"

    return "general"


@app.post("/chat")
def chat(request: ChatRequest):

    # STEP 10 — Prompt Injection Protection
    if detect_prompt_injection(request.message):
        return security_response()

    # STEP 11 — Role Validation
    if not is_valid_role(request.role):
        return {
            "blocked": True,
            "response": "Invalid role. Please select a valid school role."
        }

    intent = detect_intent(request.message, request.language)

    # Attendance should come directly from school data
    if intent == "attendance":

        # STUDENT
        if request.role == "student":

            if not has_permission(request.role, "own_attendance"):
                return {
                    "blocked": True,
                    "response": "You are not authorized to access this information."
                }

            student = students.get(request.user_id)

            if not student:
                return {
                    "role": request.role,
                    "intent": intent,
                    "response": "Student record not found."
                }

            return {
                "role": request.role,
                "intent": intent,
                "response": attendance_response(
                    student,
                    request.language
                )
            }

        # PARENT
        elif request.role == "parent":

            if not has_permission(request.role, "child_attendance"):
                return {
                    "blocked": True,
                    "response": "You are not authorized to access this information."
                }

            student = students.get(request.user_id)

            if not student:
                return {
                    "role": request.role,
                    "intent": intent,
                    "response": "Student record not found."
                }

            return {
                "role": request.role,
                "intent": intent,
                "response": attendance_response(
                    student,
                    request.language
                )
            }

        # PRINCIPAL
        elif request.role == "principal":

            if not has_permission(request.role, "school_attendance"):
                return {
                    "blocked": True,
                    "response": "You are not authorized to access this information."
                }

            return {
                "role": request.role,
                "intent": intent,
                "response": "The school's overall attendance is 92.8%."
            }

        # TEACHER
        elif request.role == "teacher":

            if not has_permission(request.role, "class_attendance"):
                return {
                    "blocked": True,
                    "response": "You are not authorized to access this information."
                }

            return {
                "role": request.role,
                "intent": intent,
                "response": "You can access class-level attendance information."
            }

    # All other queries go to Gemini
    answer = generate_ai_response(
        message=request.message,
        role=request.role,
        language=request.language,
        history=request.history
    )

    return {
        "role": request.role,
        "intent": intent,
        "message": request.message,
        "response": answer
    }

@app.post("/escalate")
def escalate_issue(data: dict):
    return {
        "status": "success",
        "message": "Your request has been escalated to the school support team.",
        "request_id": "REQ001"
    }

@app.post("/support-request")
def support_request(data: dict):
    return {
        "status": "success",
        "request_id": "SUP001",
        "assigned_to": "School Support Team",
        "message": "Support request created successfully."
    }

VALID_ROLES = {
    "student",
    "parent",
    "teacher",
    "principal"
}


def validate_role(role: str):
    if role not in VALID_ROLES:
        return False
    return True

@app.post("/secure-request")
def secure_request(data: dict):

    role = data.get("role", "").lower()

    if not validate_role(role):
        return {
            "status": "denied",
            "message": "Unauthorized role."
        }

    return {
        "status": "success",
        "message": "Request authorized."
    }
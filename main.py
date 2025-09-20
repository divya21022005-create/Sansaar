"""
AI-Powered Personalized LeetCode Backend
Minimal hackathon-ready FastAPI backend for LeetCode demo
"""

import json
import uuid
import hashlib
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="AI LeetCode Backend", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Database is now used instead of in-memory storage

# Import database modules
from database import UserDB, ProblemDB, SubmissionDB, AIInteractionDB, UserStatsDB, CommentsDB, RatingsDB, SolutionsDB
from code_executor import executor

# Pydantic models
class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    user: dict
    token: str

class SubmissionRequest(BaseModel):
    user_id: str
    problem_id: str
    code: str
    language: str = "python"

class AIHintRequest(BaseModel):
    user_id: str
    problem_id: str
    code: Optional[str] = None
    mode: str  # "hint", "debug", "explain", "optimize", "review", "security", "style"

class CommentRequest(BaseModel):
    user_id: str
    problem_id: str
    content: str
    parent_id: Optional[str] = None

class RatingRequest(BaseModel):
    user_id: str
    problem_id: str
    rating: int

class SolutionRequest(BaseModel):
    user_id: str
    problem_id: str
    code: str
    language: str
    explanation: Optional[str] = None

def execute_code(problem_id: str, code: str, language: str) -> dict:
    """Execute code with real test cases"""
    problem = ProblemDB.get_problem_by_id(problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    test_cases = problem["test_cases"]
    
    # Execute code with real test cases
    result = executor.execute_code(code, language, test_cases)
    
    return result

def get_canned_ai_response(mode: str, problem_title: str) -> str:
    """Return canned AI responses for demo when OpenAI is not available"""
    if mode == "hint":
        return f"Consider the problem constraints and think about the most efficient data structure for {problem_title.lower()}."
    elif mode == "debug":
        return "Common issues: 1) Off-by-one errors in loops, 2) Incorrect boundary conditions. Try adding print statements to trace variable values."
    elif mode == "explain":
        return "Approach: 1) Understand the problem requirements, 2) Identify the optimal algorithm, 3) Handle edge cases, 4) Implement with proper time/space complexity, 5) Test with examples, 6) Optimize if needed."
    elif mode == "optimize":
        return "Optimization suggestions: 1) Check for unnecessary nested loops, 2) Use appropriate data structures, 3) Consider memoization for repeated calculations, 4) Look for opportunities to reduce space complexity."
    elif mode == "review":
        return "Code review: 1) Variable naming could be more descriptive, 2) Add comments for complex logic, 3) Consider edge cases, 4) Check for potential null pointer exceptions, 5) Ensure consistent formatting."
    elif mode == "security":
        return "Security check: 1) Validate all inputs, 2) Avoid buffer overflows, 3) Check for SQL injection risks, 4) Ensure proper error handling, 5) Validate user permissions."
    elif mode == "style":
        return "Style recommendations: 1) Follow PEP8 guidelines, 2) Use meaningful variable names, 3) Keep functions small and focused, 4) Add docstrings, 5) Use consistent indentation."

def call_openai_api(mode: str, problem_title: str, code: str = None) -> str:
    """Call OpenAI API if available, otherwise return canned response"""
    try:
        import openai
        openai.api_key = os.getenv("OPENAI_API_KEY")
        
        if not openai.api_key:
            return get_canned_ai_response(mode, problem_title)
        
        prompt = f"Problem: {problem_title}\n"
        if code:
            prompt += f"Code: {code}\n"
        
        if mode == "hint":
            prompt += "Give a brief hint (1 sentence) to help solve this problem."
        elif mode == "debug":
            prompt += "Help debug this code. Identify 2 likely issues and suggest 1 concrete debug step."
        elif mode == "explain":
            prompt += "Explain the approach to solve this problem in 3-6 bullet points."
        elif mode == "optimize":
            prompt += "Analyze this code for optimization opportunities. Suggest specific improvements for time/space complexity and performance."
        elif mode == "review":
            prompt += "Review this code for quality, best practices, and potential issues. Provide constructive feedback."
        elif mode == "security":
            prompt += "Analyze this code for security vulnerabilities and suggest security improvements."
        elif mode == "style":
            prompt += "Review this code for style, readability, and coding standards. Suggest style improvements."
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception:
        return get_canned_ai_response(mode, problem_title)

@app.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Login endpoint - creates user if doesn't exist"""
    # Check if user exists
    user = UserDB.get_user_by_email(request.email)
    
    if not user:
        # Create new user
        user = UserDB.create_user(request.email, request.email.split("@")[0])
    
    token = str(uuid.uuid4())
    
    return LoginResponse(user=user, token=token)

@app.get("/problems")
async def get_problems():
    """Get list of all problems"""
    problems = ProblemDB.get_all_problems()
    return {"problems": problems}

@app.get("/problems/{problem_id}")
async def get_problem(problem_id: str):
    """Get specific problem with statement and test cases"""
    problem = ProblemDB.get_problem_by_id(problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    return problem

@app.post("/submissions")
async def submit_code(request: SubmissionRequest):
    """Submit code for real execution and judging"""
    # Verify problem exists
    problem = ProblemDB.get_problem_by_id(request.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    # Execute code with real test cases
    result = execute_code(request.problem_id, request.code, request.language)
    
    # Save to database
    submission_id = SubmissionDB.create_submission(
        request.user_id,
        request.problem_id,
        request.code,
        request.language,
        result["overall_status"],
        result
    )
    
    return {
        "submission_id": submission_id,
        "status": result["overall_status"],
        "result": result
    }

@app.get("/submissions/{submission_id}")
async def get_submission(submission_id: str):
    """Get submission details"""
    submission = SubmissionDB.get_submission_by_id(submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    return submission

@app.post("/ai/hint")
async def get_ai_hint(request: AIHintRequest):
    """Get AI-powered hint, debug help, or explanation"""
    problem = ProblemDB.get_problem_by_id(request.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    # Get AI response
    ai_response = call_openai_api(request.mode, problem["title"], request.code)
    
    # Save to database
    AIInteractionDB.create_interaction(
        request.user_id,
        request.problem_id,
        request.mode,
        ai_response
    )
    
    return {
        "mode": request.mode,
        "response": ai_response,
        "problem_title": problem["title"]
    }

@app.get("/user/{user_id}/stats")
async def get_user_stats(user_id: str):
    """Get user statistics"""
    stats = UserStatsDB.get_user_stats(user_id)
    mastery = UserStatsDB.get_mastery_data(user_id)
    recent_submissions = SubmissionDB.get_user_submissions(user_id, 5)
    
    return {
        "stats": stats,
        "mastery": mastery,
        "recent_submissions": recent_submissions
    }

@app.get("/user/{user_id}/submissions")
async def get_user_submissions(user_id: str, limit: int = 10):
    """Get user's submission history"""
    submissions = SubmissionDB.get_user_submissions(user_id, limit)
    return {"submissions": submissions}

# Community Features API Endpoints

@app.post("/comments")
async def create_comment(request: CommentRequest):
    """Create a new comment on a problem"""
    comment_id = CommentsDB.create_comment(
        request.user_id,
        request.problem_id,
        request.content,
        request.parent_id
    )
    return {"comment_id": comment_id, "message": "Comment created successfully"}

@app.get("/problems/{problem_id}/comments")
async def get_problem_comments(problem_id: str):
    """Get all comments for a problem"""
    comments = CommentsDB.get_problem_comments(problem_id)
    return {"comments": comments}

@app.post("/ratings")
async def rate_problem(request: RatingRequest):
    """Rate a problem (1-5 stars)"""
    if request.rating < 1 or request.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    rating_id = RatingsDB.rate_problem(
        request.user_id,
        request.problem_id,
        request.rating
    )
    return {"rating_id": rating_id, "message": "Rating submitted successfully"}

@app.get("/problems/{problem_id}/rating")
async def get_problem_rating(problem_id: str):
    """Get average rating for a problem"""
    rating = RatingsDB.get_problem_rating(problem_id)
    return rating

@app.post("/solutions")
async def share_solution(request: SolutionRequest):
    """Share a solution for a problem"""
    solution_id = SolutionsDB.share_solution(
        request.user_id,
        request.problem_id,
        request.code,
        request.language,
        request.explanation
    )
    return {"solution_id": solution_id, "message": "Solution shared successfully"}

@app.get("/problems/{problem_id}/solutions")
async def get_problem_solutions(problem_id: str):
    """Get all public solutions for a problem"""
    solutions = SolutionsDB.get_problem_solutions(problem_id)
    return {"solutions": solutions}

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "AI-Powered LeetCode Backend is running!", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

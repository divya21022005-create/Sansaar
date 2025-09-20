"""
SQLite Database Module for AI LeetCode Backend
Lightweight database setup and operations
"""

import sqlite3
import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional

DATABASE_FILE = "leetcode.db"

def init_database():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Problems table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS problems (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            statement TEXT NOT NULL,
            test_cases TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Submissions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            problem_id TEXT NOT NULL,
            code TEXT NOT NULL,
            language TEXT NOT NULL,
            status TEXT NOT NULL,
            result TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (problem_id) REFERENCES problems (id)
        )
    ''')
    
    # AI interactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ai_interactions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            problem_id TEXT NOT NULL,
            mode TEXT NOT NULL,
            response TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (problem_id) REFERENCES problems (id)
        )
    ''')
    
    # User stats table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_stats (
            user_id TEXT PRIMARY KEY,
            problems_solved INTEGER DEFAULT 0,
            success_rate REAL DEFAULT 0.0,
            streak_days INTEGER DEFAULT 0,
            total_submissions INTEGER DEFAULT 0,
            last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Comments table for problem discussions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS comments (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            problem_id TEXT NOT NULL,
            content TEXT NOT NULL,
            parent_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (problem_id) REFERENCES problems (id),
            FOREIGN KEY (parent_id) REFERENCES comments (id)
        )
    ''')
    
    # Problem ratings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS problem_ratings (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            problem_id TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (problem_id) REFERENCES problems (id),
            UNIQUE(user_id, problem_id)
        )
    ''')
    
    # Solutions table for sharing solutions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS solutions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            problem_id TEXT NOT NULL,
            code TEXT NOT NULL,
            language TEXT NOT NULL,
            explanation TEXT,
            is_public BOOLEAN DEFAULT TRUE,
            likes INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (problem_id) REFERENCES problems (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_connection():
    """Get database connection"""
    return sqlite3.connect(DATABASE_FILE)

def seed_problems():
    """Seed the database with initial problems"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if problems already exist
    cursor.execute("SELECT COUNT(*) FROM problems")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return
    
    # Load problems from JSON
    with open("problems.json", "r") as f:
        problems_data = json.load(f)
    
    for problem in problems_data["problems"]:
        cursor.execute('''
            INSERT INTO problems (id, title, difficulty, statement, test_cases)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            problem["id"],
            problem["title"],
            problem["difficulty"],
            problem["statement"],
            json.dumps(problem["test_cases"])
        ))
    
    conn.commit()
    conn.close()

# Database operations
class UserDB:
    @staticmethod
    def create_user(email: str, name: str) -> Dict:
        user_id = str(uuid.uuid4())
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO users (id, email, name)
            VALUES (?, ?, ?)
        ''', (user_id, email, name))
        
        # Initialize user stats
        cursor.execute('''
            INSERT INTO user_stats (user_id)
            VALUES (?)
        ''', (user_id,))
        
        conn.commit()
        conn.close()
        
        return {
            "id": user_id,
            "email": email,
            "name": name
        }
    
    @staticmethod
    def get_user_by_email(email: str) -> Optional[Dict]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, email, name FROM users WHERE email = ?
        ''', (email,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "id": result[0],
                "email": result[1],
                "name": result[2]
            }
        return None

class ProblemDB:
    @staticmethod
    def get_all_problems() -> List[Dict]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, difficulty FROM problems
            ORDER BY created_at
        ''')
        
        problems = []
        for row in cursor.fetchall():
            problems.append({
                "id": row[0],
                "title": row[1],
                "difficulty": row[2]
            })
        
        conn.close()
        return problems
    
    @staticmethod
    def get_problem_by_id(problem_id: str) -> Optional[Dict]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, difficulty, statement, test_cases
            FROM problems WHERE id = ?
        ''', (problem_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "id": result[0],
                "title": result[1],
                "difficulty": result[2],
                "statement": result[3],
                "test_cases": json.loads(result[4])
            }
        return None

class SubmissionDB:
    @staticmethod
    def create_submission(user_id: str, problem_id: str, code: str, 
                         language: str, status: str, result: Dict) -> str:
        submission_id = str(uuid.uuid4())
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO submissions (id, user_id, problem_id, code, language, status, result)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (submission_id, user_id, problem_id, code, language, status, json.dumps(result)))
        
        # Update user stats
        cursor.execute('''
            UPDATE user_stats 
            SET total_submissions = total_submissions + 1,
                last_activity = CURRENT_TIMESTAMP
            WHERE user_id = ?
        ''', (user_id,))
        
        if status == "ACCEPTED":
            cursor.execute('''
                UPDATE user_stats 
                SET problems_solved = problems_solved + 1
                WHERE user_id = ?
            ''', (user_id,))
        
        # Update success rate
        cursor.execute('''
            UPDATE user_stats 
            SET success_rate = (
                SELECT CAST(problems_solved AS REAL) / total_submissions * 100
                FROM user_stats WHERE user_id = ?
            )
            WHERE user_id = ?
        ''', (user_id, user_id))
        
        conn.commit()
        conn.close()
        
        return submission_id
    
    @staticmethod
    def get_submission_by_id(submission_id: str) -> Optional[Dict]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, user_id, problem_id, code, language, status, result, created_at
            FROM submissions WHERE id = ?
        ''', (submission_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "submission_id": result[0],
                "user_id": result[1],
                "problem_id": result[2],
                "code": result[3],
                "language": result[4],
                "status": result[5],
                "result": json.loads(result[6]),
                "timestamp": result[7]
            }
        return None
    
    @staticmethod
    def get_user_submissions(user_id: str, limit: int = 10) -> List[Dict]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.id, s.status, s.created_at, p.title, p.difficulty
            FROM submissions s
            JOIN problems p ON s.problem_id = p.id
            WHERE s.user_id = ?
            ORDER BY s.created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        
        submissions = []
        for row in cursor.fetchall():
            submissions.append({
                "id": row[0],
                "status": row[1],
                "created_at": row[2],
                "problem": row[3],
                "difficulty": row[4]
            })
        
        conn.close()
        return submissions

class AIInteractionDB:
    @staticmethod
    def create_interaction(user_id: str, problem_id: str, mode: str, response: str) -> str:
        interaction_id = str(uuid.uuid4())
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO ai_interactions (id, user_id, problem_id, mode, response)
            VALUES (?, ?, ?, ?, ?)
        ''', (interaction_id, user_id, problem_id, mode, response))
        
        conn.commit()
        conn.close()
        
        return interaction_id

class UserStatsDB:
    @staticmethod
    def get_user_stats(user_id: str) -> Dict:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT problems_solved, success_rate, streak_days, total_submissions
            FROM user_stats WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "problems_solved": result[0],
                "success_rate": result[1],
                "streak_days": result[2],
                "total_submissions": result[3]
            }
        return {
            "problems_solved": 0,
            "success_rate": 0.0,
            "streak_days": 0,
            "total_submissions": 0
        }
    
    @staticmethod
    def get_mastery_data(user_id: str) -> List[Dict]:
        # This would be more complex in a real app, but for demo we'll return mock data
        return [
            {"topic": "Arrays", "level": 85},
            {"topic": "Strings", "level": 70},
            {"topic": "Dynamic Programming", "level": 45},
            {"topic": "Graphs", "level": 30},
            {"topic": "Trees", "level": 60},
        ]

class CommentsDB:
    @staticmethod
    def create_comment(user_id: str, problem_id: str, content: str, parent_id: str = None) -> str:
        comment_id = str(uuid.uuid4())
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO comments (id, user_id, problem_id, content, parent_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (comment_id, user_id, problem_id, content, parent_id))
        
        conn.commit()
        conn.close()
        return comment_id
    
    @staticmethod
    def get_problem_comments(problem_id: str) -> List[Dict]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.id, c.content, c.created_at, u.name, c.parent_id
            FROM comments c
            JOIN users u ON c.user_id = u.id
            WHERE c.problem_id = ?
            ORDER BY c.created_at DESC
        ''', (problem_id,))
        
        comments = []
        for row in cursor.fetchall():
            comments.append({
                "id": row[0],
                "content": row[1],
                "created_at": row[2],
                "author": row[3],
                "parent_id": row[4]
            })
        
        conn.close()
        return comments

class RatingsDB:
    @staticmethod
    def rate_problem(user_id: str, problem_id: str, rating: int) -> str:
        rating_id = str(uuid.uuid4())
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO problem_ratings (id, user_id, problem_id, rating)
            VALUES (?, ?, ?, ?)
        ''', (rating_id, user_id, problem_id, rating))
        
        conn.commit()
        conn.close()
        return rating_id
    
    @staticmethod
    def get_problem_rating(problem_id: str) -> Dict:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT AVG(rating), COUNT(rating)
            FROM problem_ratings
            WHERE problem_id = ?
        ''', (problem_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0]:
            return {
                "average_rating": round(result[0], 1),
                "total_ratings": result[1]
            }
        return {"average_rating": 0, "total_ratings": 0}

class SolutionsDB:
    @staticmethod
    def share_solution(user_id: str, problem_id: str, code: str, language: str, explanation: str = None) -> str:
        solution_id = str(uuid.uuid4())
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO solutions (id, user_id, problem_id, code, language, explanation)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (solution_id, user_id, problem_id, code, language, explanation))
        
        conn.commit()
        conn.close()
        return solution_id
    
    @staticmethod
    def get_problem_solutions(problem_id: str) -> List[Dict]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.id, s.code, s.language, s.explanation, s.likes, s.created_at, u.name
            FROM solutions s
            JOIN users u ON s.user_id = u.id
            WHERE s.problem_id = ? AND s.is_public = TRUE
            ORDER BY s.likes DESC, s.created_at DESC
        ''', (problem_id,))
        
        solutions = []
        for row in cursor.fetchall():
            solutions.append({
                "id": row[0],
                "code": row[1],
                "language": row[2],
                "explanation": row[3],
                "likes": row[4],
                "created_at": row[5],
                "author": row[6]
            })
        
        conn.close()
        return solutions

# Initialize database on import
init_database()
seed_problems()

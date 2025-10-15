#!/usr/bin/env python3
"""
Database initialization script
Creates all tables and adds sample data
"""

from app import create_app
from models.models import db, User, Exam, Question, ExamAssignment
from datetime import datetime, timedelta

def init_database():
    """Initialize database with tables and sample data"""
    app = create_app('development')
    
    with app.app_context():
        # Drop all tables (careful in production!)
        print("Dropping existing tables...")
        db.drop_all()
        
        # Create all tables
        print("Creating tables...")
        db.create_all()
        
        # Create admin user
        print("Creating admin user...")
        admin = User(
            username='admin',
            email='admin@example.com',
            full_name='System Administrator',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Create instructor
        print("Creating instructor...")
        instructor = User(
            username='instructor1',
            email='instructor@example.com',
            full_name='John Doe',
            role='instructor'
        )
        instructor.set_password('instructor123')
        db.session.add(instructor)
        
        # Create students
        print("Creating students...")
        students = []
        for i in range(1, 6):
            student = User(
                username=f'student{i}',
                email=f'student{i}@example.com',
                full_name=f'Student {i}',
                role='student'
            )
            student.set_password('student123')
            students.append(student)
            db.session.add(student)
        
        db.session.commit()
        print(f"Created {len(students)} students")
        
        # Create sample exam
        print("Creating sample exam...")
        exam = Exam(
            title='Python Programming Basics',
            description='Test your knowledge of Python fundamentals',
            duration=30,
            total_marks=10,
            passing_marks=6,
            created_by=instructor.id,
            is_active=True,
            shuffle_questions=True,
            show_results=True,
            proctoring_enabled=True,
            max_attempts=2
        )
        db.session.add(exam)
        db.session.commit()
        
        # Add sample questions
        print("Adding sample questions...")
        questions_data = [
            {
                'question_text': 'What is the output of print(2 ** 3)?',
                'question_type': 'mcq',
                'option_a': '6',
                'option_b': '8',
                'option_c': '9',
                'option_d': '5',
                'correct_answer': 'B',
                'marks': 1
            },
            {
                'question_text': 'Which of the following is used to define a function in Python?',
                'question_type': 'mcq',
                'option_a': 'function',
                'option_b': 'def',
                'option_c': 'func',
                'option_d': 'define',
                'correct_answer': 'B',
                'marks': 1
            },
            {
                'question_text': 'Python is a case-sensitive language.',
                'question_type': 'true_false',
                'correct_answer': 'True',
                'marks': 1
            },
            {
                'question_text': 'What does the len() function do?',
                'question_type': 'mcq',
                'option_a': 'Returns the length of an object',
                'option_b': 'Returns the type of an object',
                'option_c': 'Converts to string',
                'option_d': 'None of the above',
                'correct_answer': 'A',
                'marks': 1
            },
            {
                'question_text': 'Which data type is mutable in Python?',
                'question_type': 'mcq',
                'option_a': 'tuple',
                'option_b': 'string',
                'option_c': 'list',
                'option_d': 'int',
                'correct_answer': 'C',
                'marks': 1
            },
            {
                'question_text': 'What is the correct way to create a dictionary in Python?',
                'question_type': 'mcq',
                'option_a': '[]',
                'option_b': '()',
                'option_c': '{}',
                'option_d': '<>',
                'correct_answer': 'C',
                'marks': 1
            },
            {
                'question_text': 'Python uses indentation to define code blocks.',
                'question_type': 'true_false',
                'correct_answer': 'True',
                'marks': 1
            },
            {
                'question_text': 'What is the output of print(type([]))?',
                'question_type': 'mcq',
                'option_a': '<class \'tuple\'>',
                'option_b': '<class \'list\'>',
                'option_c': '<class \'dict\'>',
                'option_d': '<class \'set\'>',
                'correct_answer': 'B',
                'marks': 1
            },
            {
                'question_text': 'Which keyword is used for exception handling in Python?',
                'question_type': 'mcq',
                'option_a': 'catch',
                'option_b': 'try',
                'option_c': 'handle',
                'option_d': 'error',
                'correct_answer': 'B',
                'marks': 1
            },
            {
                'question_text': 'The range() function returns a list.',
                'question_type': 'true_false',
                'correct_answer': 'False',
                'marks': 1
            }
        ]
        
        for i, q_data in enumerate(questions_data, 1):
            question = Question(
                exam_id=exam.id,
                question_text=q_data['question_text'],
                question_type=q_data['question_type'],
                option_a=q_data.get('option_a'),
                option_b=q_data.get('option_b'),
                option_c=q_data.get('option_c'),
                option_d=q_data.get('option_d'),
                correct_answer=q_data['correct_answer'],
                marks=q_data['marks'],
                order_num=i
            )
            db.session.add(question)
        
        db.session.commit()
        print(f"Added {len(questions_data)} questions")
        
        # Assign exam to all students
        print("Assigning exam to students...")
        for student in students:
            assignment = ExamAssignment(
                exam_id=exam.id,
                user_id=student.id,
                assigned_by=instructor.id
            )
            db.session.add(assignment)
        
        db.session.commit()
        
        print("\n" + "="*50)
        print("Database initialized successfully!")
        print("="*50)
        print("\nDefault credentials:")
        print("-" * 50)
        print("Admin:")
        print("  Username: admin")
        print("  Password: admin123")
        print("\nInstructor:")
        print("  Username: instructor1")
        print("  Password: instructor123")
        print("\nStudents:")
        print("  Username: student1-5")
        print("  Password: student123")
        print("="*50)


if __name__ == '__main__':
    init_database()
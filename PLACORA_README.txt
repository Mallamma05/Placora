PLACORA - PLACEMENT GUIDANCE AND TRACKING PORTAL
================================================

WHAT'S UPDATED
- Rebranded the student-facing application as Placora.
- Added five preparation tracks: Mock Test, Technical Practice, Aptitude Practice,
  Interview Preparation and Coding Practice.
- Each track has 10 sets with 25 questions/prompts per set (1,250 entries total).
- Mock tests contain 25 mixed MCQs and a 30-minute countdown. The server checks
  the elapsed time and scores submitted answers.
- Redesigned preparation, home, profile, resume and portfolio pages.
- Existing student, company and application tables are retained. The new
  placora_questions table is created automatically and seeded only when empty.

QUESTION BANK AND EXTERNAL LEARNING SOURCES
The questions in Placora are original practice material written for this project.
They are not copied from third-party question banks. The topics and practice
areas are aligned with the public learning resources below. These links take
students to the external websites for their own additional practice.

Mock Test:
  PrepInsta: https://prepinsta.com/
  PlacementPreparation.io: https://www.placementpreparation.io/mock-test/
Technical Practice:
  GeeksforGeeks: https://www.geeksforgeeks.org/explore
  HackerRank: https://www.hackerrank.com/domains/data-structures
Aptitude Practice:
  IndiaBIX: https://www.indiabix.com/aptitude/
  PrepInsta: https://prepinsta.com/learn-aptitude/
Interview Preparation:
  GeeksforGeeks: https://www.geeksforgeeks.org/interview-prep/
  IndiaBIX: https://www.indiabix.com/technical/interview-questions-and-answers/
  Freshersworld: https://placement.freshersworld.com/
Coding Practice:
  LeetCode: https://leetcode.com/problemset/
  HackerRank: https://www.hackerrank.com/domains/algorithms

HOW TO RUN
1. Extract the ZIP folder.
2. Open the extracted placement_portal-main folder in VS Code.
3. Start your MySQL server and ensure the database and tables from the existing
   database/placement.sql are imported into the database configured in database.py.
4. Check database.py. The included sample connection uses localhost, user
   placement_user, password PlacePortal@123 and database placement_portal.
   Change these values to match your own MySQL setup. Do not publish real passwords.
5. Open the VS Code terminal in the project folder.
6. Create and activate a virtual environment if desired:
     python -m venv venv
     venv\Scripts\activate       (Windows PowerShell)
7. Install dependencies:
     pip install -r requirements.txt
8. Start the application:
     python app.py
9. Open the local address printed by Flask (normally http://127.0.0.1:5000).
10. Register/login as a student, then open Preparation.

DATABASE NOTE
On startup, app.py creates placora_questions if it does not exist and inserts
its 1,250 question records only when that table is empty. Existing student,
company and application records are not deleted or replaced. Back up your
MySQL database before making schema changes.

IMPORTANT IMPLEMENTATION NOTE
Interview Preparation is a prompt-and-guidance practice area, not a multiple-
choice quiz. Technical and coding sets use multiple-choice concept questions;
Coding Practice is not an online code execution engine. The 30-minute mock timer
runs in the browser and the server independently enforces the 30-minute window.

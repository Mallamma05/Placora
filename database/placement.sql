CREATE DATABASE IF NOT EXISTS placement_portal;
USE placement_portal;

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    usn VARCHAR(30) UNIQUE NOT NULL,
    branch VARCHAR(50),
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);

CREATE TABLE companies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(100) NOT NULL,
    job_role VARCHAR(100),
    package VARCHAR(50),
    eligibility VARCHAR(100),
    required_skills TEXT,
    deadline DATE
);

CREATE TABLE applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    company_id INT NOT NULL,
    status VARCHAR(50) DEFAULT 'Applied',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, company_id),
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (company_id) REFERENCES companies(id)
);

CREATE TABLE questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question TEXT NOT NULL,
    option1 VARCHAR(255),
    option2 VARCHAR(255),
    option3 VARCHAR(255),
    option4 VARCHAR(255),
    correct_answer INT NOT NULL,
    topic VARCHAR(50)
);

CREATE TABLE test_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    score INT NOT NULL,
    total INT NOT NULL,
    test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE preparation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    skill VARCHAR(100),
    progress INT DEFAULT 0,
    UNIQUE(student_id, skill),
    FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample companies
INSERT INTO companies
(company_name, job_role, package, eligibility, required_skills, deadline)
VALUES
('TCS', 'Software Developer', '3.5 LPA', '60% aggregate', 'C, Python, SQL', '2027-01-15'),
('Infosys', 'System Engineer', '4 LPA', '65% aggregate', 'Java, Python, DSA', '2027-01-20'),
('Wipro', 'Project Engineer', '3.5 LPA', '60% aggregate', 'C, Java, Communication', '2027-01-25');

-- Sample aptitude questions
USE placement_portal;

CREATE TABLE IF NOT EXISTS placement_question_bank (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mode VARCHAR(20) NOT NULL,
    category VARCHAR(50) NOT NULL,
    question TEXT NOT NULL,
    option_a VARCHAR(255),
    option_b VARCHAR(255),
    option_c VARCHAR(255),
    option_d VARCHAR(255),
    correct_option CHAR(1),
    explanation TEXT,
    difficulty VARCHAR(20) DEFAULT 'Medium'
);

-- MOCK TEST: Mixed questions
INSERT INTO placement_question_bank
(mode, category, question, option_a, option_b, option_c, option_d, correct_option, explanation, difficulty)
VALUES
('mock','Aptitude','A sum becomes Rs. 1,200 after 2 years at 10% simple interest. Find the principal.',
'Rs. 900','Rs. 1,000','Rs. 1,100','Rs. 1,200','B','SI = PRT/100. Amount = 1.2P, so P = 1200/1.2 = Rs. 1,000.','Medium'),

('mock','Reasoning','Find the next number: 2, 6, 12, 20, 30, ?',
'36','40','42','44','C','The differences are 4, 6, 8, 10, so the next difference is 12. Answer = 42.','Medium'),

('mock','Programming','What is the output of the following Python code? x = [1,2,3]; print(x[-2])',
'1','2','3','Error','B','Index -2 refers to the second element from the end.','Easy'),

('mock','DBMS','Which SQL command permanently removes a table and its structure?',
'DELETE','REMOVE','DROP','TRUNCATE','C','DROP removes the complete table structure and its data.','Easy'),

('mock','DSA','Which data structure is generally used to implement recursion?',
'Queue','Stack','Graph','Heap','B','Function calls are managed using the call stack.','Easy'),

('mock','OS','Which scheduling algorithm gives each process a fixed time slice?',
'FCFS','SJF','Round Robin','Priority','C','Round Robin scheduling allocates a fixed time quantum to each process.','Medium');


-- APTITUDE PRACTICE: Different from mock test
INSERT INTO placement_question_bank
(mode, category, question, option_a, option_b, option_c, option_d, correct_option, explanation, difficulty)
VALUES
('aptitude','Percentage','A product price is increased by 20% and then decreased by 20%. What is the net change?',
'No change','4% decrease','4% increase','2% decrease','B','For an original price of 100: 120 × 0.8 = 96. Net decrease is 4%.','Medium'),

('aptitude','Time and Work','A can complete a job in 12 days and B in 18 days. How many days will they take together?',
'6 days','7.2 days','8 days','9 days','B','Combined work per day = 1/12 + 1/18 = 5/36. Time = 36/5 = 7.2 days.','Medium'),

('aptitude','Probability','A bag contains 5 red and 3 blue balls. What is the probability of selecting a blue ball?',
'3/5','5/8','3/8','1/2','C','There are 3 blue balls out of 8 total balls.','Easy'),

('aptitude','Profit and Loss','An article is bought for Rs. 800 and sold for Rs. 920. Find the profit percentage.',
'10%','12%','15%','20%','C','Profit = 920 - 800 = 120. Profit percentage = 120/800 × 100 = 15%.','Easy'),

('aptitude','Logical Reasoning','If BOOK is coded as CPPL, how is TREE coded using the same pattern?',
'USFF','UQFF','S QDD','USFG','A','Each letter is replaced by the next letter in the alphabet: T→U, R→S, E→F, E→F.','Easy'),

('aptitude','Averages','The average of 6 numbers is 24. If one number, 30, is removed, what is the average of the remaining numbers?',
'22.8','22','23','24','A','Total = 6 × 24 = 144. Remaining total = 114. Average = 114/5 = 22.8.','Medium'),

('aptitude','Speed and Distance','A car travels 180 km in 3 hours. What is its average speed?',
'50 km/h','55 km/h','60 km/h','65 km/h','C','Speed = Distance/Time = 180/3 = 60 km/h.','Easy'),

('aptitude','Number System','What is the smallest number divisible by both 12 and 18?',
'24','30','36','48','C','LCM of 12 and 18 is 36.','Medium');


-- TECHNICAL PRACTICE: Different from mock test
INSERT INTO placement_question_bank
(mode, category, question, option_a, option_b, option_c, option_d, correct_option, explanation, difficulty)
VALUES
('technical','C Programming','Which function is used to allocate memory dynamically in C?',
'alloc()','malloc()','memalloc()','new()','B','malloc() allocates a requested block of memory dynamically.','Easy'),

('technical','Python','What is the output of len({1, 2, 2, 3})?',
'4','3','2','Error','B','A set stores only unique elements, so its length is 3.','Easy'),

('technical','Java','Which concept allows a class to acquire properties of another class?',
'Encapsulation','Polymorphism','Inheritance','Abstraction','C','Inheritance allows a class to reuse properties and methods of another class.','Easy'),

('technical','DBMS','Which normal form removes partial dependency?',
'1NF','2NF','3NF','BCNF','B','Second Normal Form removes partial dependency on a candidate key.','Medium'),

('technical','SQL','Which clause is used to filter grouped records?',
'WHERE','ORDER BY','HAVING','DISTINCT','C','HAVING filters groups after GROUP BY is applied.','Medium'),

('technical','Operating Systems','Which of the following is a necessary condition for deadlock?',
'Preemption','Circular wait','Unlimited resources','Process termination','B','Circular wait is one of the four necessary deadlock conditions.','Medium'),

('technical','Computer Networks','Which layer of the OSI model is responsible for routing?',
'Transport','Session','Network','Data Link','C','The Network layer handles logical addressing and routing.','Easy'),

('technical','Data Structures','What is the time complexity of binary search on a sorted array?',
'O(n)','O(log n)','O(n²)','O(1) always','B','Binary search halves the search space at each step.','Medium');


-- INTERVIEW PREPARATION: Descriptive questions, not MCQs
INSERT INTO placement_question_bank
(mode, category, question, explanation, difficulty)
VALUES
('interview','HR','Tell me about yourself.','Prepare a 1–2 minute introduction covering education, skills, projects and career goals.','Easy'),

('interview','HR','Why do you want to join our company?','Connect your interests and skills with the company role, products and learning opportunities.','Medium'),

('interview','Project','Explain your mini project and your individual contribution.','Explain the problem, objective, technologies, modules, your contribution and outcome.','Medium'),

('interview','Technical','What is the difference between a process and a thread?','A process is an executing program with its own resources; threads are execution units within a process that share resources.','Medium'),

('interview','Technical','Explain the difference between a primary key and a foreign key.','A primary key uniquely identifies a row. A foreign key refers to a key in another or the same table to maintain relationships.','Medium'),

('interview','HR','What are your strengths and what is one area you are improving?','Give genuine strengths and explain a practical step you are taking to improve.','Easy'),

('interview','Technical','What happens when you enter a URL in a web browser?','Explain DNS lookup, connection establishment, HTTP request and response, and browser rendering.','Hard'),

('interview','HR','Describe a challenging situation in a team and how you handled it.','Use a real example and explain the situation, your action and the result.','Medium');
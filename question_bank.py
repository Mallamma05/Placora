"""Original Placora practice questions. Topics are aligned with public learning resources.
Questions are written for this project and are not copied from third-party question banks.
"""
import random

SOURCES = {
    'mock': [('PrepInsta', 'https://prepinsta.com/'), ('PlacementPreparation.io', 'https://www.placementpreparation.io/mock-test/')],
    'technical': [('GeeksforGeeks', 'https://www.geeksforgeeks.org/explore'), ('HackerRank', 'https://www.hackerrank.com/domains/data-structures')],
    'aptitude': [('IndiaBIX', 'https://www.indiabix.com/aptitude/'), ('PrepInsta', 'https://prepinsta.com/learn-aptitude/')],
    'interview': [('GeeksforGeeks', 'https://www.geeksforgeeks.org/interview-prep/'), ('IndiaBIX', 'https://www.indiabix.com/technical/interview-questions-and-answers/'), ('Freshersworld', 'https://placement.freshersworld.com/')],
    'coding': [('LeetCode', 'https://leetcode.com/problemset/'), ('HackerRank', 'https://www.hackerrank.com/domains/algorithms')]
}

APTITUDE = [
('What is {a}% of {b}?', lambda a,b: b*a/100, 'Percentage'),
('A value increases from {a} to {b}. What is the increase?', lambda a,b: b-a, 'Arithmetic'),
('Find the average of {a}, {b} and {c}.', lambda a,b,c: (a+b+c)/3, 'Average'),
('A vehicle covers {a} km in {b} hours. Find its average speed.', lambda a,b: a/b, 'Speed and Distance'),
('Find the simple interest on ₹{a} at {b}% per annum for {c} years.', lambda a,b,c: a*b*c/100, 'Simple Interest'),
('An item costing ₹{a} is sold for ₹{b}. Find the profit or loss amount.', lambda a,b: b-a, 'Profit and Loss'),
('If {a} workers finish a job in {b} days, how many worker-days are required?', lambda a,b: a*b, 'Time and Work'),
('Find the next number in the sequence: {a}, {b}, {c}, {d}, ?', lambda a,b,c,d: d+(d-c), 'Number Series'),
('What is the remainder when {a} is divided by {b}?', lambda a,b: a%b, 'Number System'),
('Find the LCM of {a} and {b}.', lambda a,b: __import__('math').lcm(a,b), 'LCM and HCF'),
]

def _mcq(question, answer, topic, idx):
    answer = round(float(answer), 2)
    vals = [answer]
    for delta in (3 + idx%4, -(2 + idx%3), 5 + idx%6, 11 + idx%7, -(9 + idx%5)):
        candidate = round(answer + delta, 2)
        if candidate not in vals:
            vals.append(candidate)
        if len(vals) == 4:
            break
    random.Random(idx * 7919).shuffle(vals)
    letter = 'ABCD'[vals.index(answer)]
    opts = [str(v).rstrip('0').rstrip('.') if isinstance(v,float) else str(v) for v in vals]
    return {'category': topic, 'question': question, 'option_a':opts[0], 'option_b':opts[1], 'option_c':opts[2], 'option_d':opts[3], 'correct_option':letter, 'explanation':f'The calculated answer is {answer:g}. Review the {topic.lower()} method and verify the units.', 'difficulty':'Medium'}

def aptitude_questions():
    out=[]
    for s in range(1,11):
        for j in range(25):
            idx=(s-1)*25+j; a=20+idx*3; b=5+(idx%17); c=1+(idx%5); d=2*(idx+3)
            tpl=APTITUDE[j%len(APTITUDE)]
            if j%len(APTITUDE)==0: vals=(b,a)
            elif j%len(APTITUDE)==1: vals=(a,a+b)
            elif j%len(APTITUDE)==2: vals=(a,b,a+ b)
            elif j%len(APTITUDE)==3: vals=(a*b,b)
            elif j%len(APTITUDE)==4: vals=(a,b,c)
            elif j%len(APTITUDE)==5: vals=(a,a+b)
            elif j%len(APTITUDE)==6: vals=(b,c)
            elif j%len(APTITUDE)==7: vals=(a,a+2,a+4,a+6)
            elif j%len(APTITUDE)==8: vals=(a,b)
            else: vals=(a,b)
            try: ans=tpl[1](*vals); q=tpl[0].format(a=vals[0],b=vals[1],c=vals[2] if len(vals)>2 else c,d=vals[3] if len(vals)>3 else d)
            except Exception: ans=a; q=f'For practice set {s}, calculate the value of {a} plus {b}.'
            out.append((s,_mcq(q,ans,tpl[2],idx+1)))
    return out

TECH = [
('Which data structure follows LIFO order?',['Queue','Stack','Tree','Graph'],'B','A stack removes the most recently inserted item first.','Data Structures'),
('Which traversal of a binary search tree returns keys in sorted order?',['Preorder','Postorder','Inorder','Level order'],'C','Inorder traversal visits left subtree, root, then right subtree.','Data Structures'),
('What is the average time complexity of hash-table lookup?',['O(1)','O(n)','O(log n)','O(n²)'],'A','Expected lookup is constant time with a suitable hash function.','Data Structures'),
('Which SQL clause filters rows before grouping?',['HAVING','WHERE','ORDER BY','GROUP BY'],'B','WHERE filters individual rows before GROUP BY.','DBMS'),
('Which SQL clause filters aggregated groups?',['WHERE','HAVING','LIMIT','DISTINCT'],'B','HAVING applies conditions to grouped/aggregated results.','DBMS'),
('Which normal form removes partial functional dependency?',['1NF','2NF','3NF','4NF'],'B','Second Normal Form removes partial dependency on a candidate key.','DBMS'),
('Which ACID property means a transaction is all-or-nothing?',['Consistency','Isolation','Atomicity','Durability'],'C','Atomicity ensures all transaction operations succeed or none do.','DBMS'),
('Which OS concept allows multiple processes to share CPU time?',['Paging','Scheduling','Spooling','Fragmentation'],'B','CPU scheduling selects which ready process executes next.','Operating Systems'),
('Which scheduling algorithm uses a time quantum?',['FCFS','SJF','Round Robin','Priority'],'C','Round Robin assigns each process a fixed time slice.','Operating Systems'),
('Which is a necessary deadlock condition?',['Circular wait','Cache hit','Compilation','Paging'],'A','Circular wait is one of the four Coffman conditions.','Operating Systems'),
('Which OSI layer is responsible for routing packets?',['Data Link','Network','Session','Presentation'],'B','The Network layer handles logical addressing and routing.','Computer Networks'),
('Which protocol provides reliable, connection-oriented transport?',['UDP','IP','TCP','ARP'],'C','TCP establishes a connection and provides ordered reliable delivery.','Computer Networks'),
('What does DNS primarily translate?',['MAC to port','Domain names to IP addresses','HTTP to HTML','Files to packets'],'B','DNS resolves human-readable domain names to IP addresses.','Computer Networks'),
('In Python, which type is immutable?',['list','dict','set','tuple'],'D','A tuple cannot be modified after creation.','Python'),
('What does Python list slicing a[1:4] include?',['Only index 4','Indexes 1, 2 and 3','Indexes 1 through 4','Only index 1'],'B','The start index is included and the stop index is excluded.','Python'),
('Which keyword defines a function in Python?',['func','define','def','lambda'],'C','The def keyword defines a named function.','Python'),
('Which OOP concept bundles data and methods?',['Inheritance','Encapsulation','Overloading','Compilation'],'B','Encapsulation combines state and behavior and controls access.','OOP'),
('Which Java keyword prevents a class from being subclassed?',['static','final','private','super'],'B','A final class cannot be extended.','Java'),
('Which C function allocates uninitialized memory dynamically?',['calloc','malloc','free','realloc'],'B','malloc allocates a block without initializing its bytes.','C Programming'),
('What is the purpose of a pointer in C?',['Store an address','Sort an array','Compile code','Create a class'],'A','A pointer stores the memory address of an object or function.','C Programming'),
('Which algorithm repeatedly selects the smallest remaining element?',['Merge sort','Selection sort','Quick sort','Heap search'],'B','Selection sort selects the minimum element for each position.','Algorithms'),
('What is the worst-case time complexity of merge sort?',['O(n)','O(log n)','O(n log n)','O(n²)'],'C','Merge sort divides and merges in O(n log n) time.','Algorithms'),
('Which data structure is commonly used for BFS?',['Stack','Queue','Heap','Hash set'],'B','Breadth-first search explores vertices level by level using a queue.','Graphs'),
('What does an index in a relational database primarily improve?',['Query lookup speed','Data encryption','Table normalization','Transaction rollback'],'A','Indexes can speed up retrieval by avoiding full table scans.','DBMS'),
('Which testing level checks interactions between modules?',['Unit','Integration','Acceptance','Smoke only'],'B','Integration testing verifies interfaces and interactions between components.','Software Engineering')]

def knowledge_questions(bank, sector, sets=10):
    out=[]
    for s in range(1,sets+1):
        for j,(q,opts,correct,exp,topic) in enumerate(bank):
            # Rotate through a curated pool; each set has a complete 25-question sequence.
            out.append((s, {'category':topic,'question':q,'option_a':opts[0],'option_b':opts[1],'option_c':opts[2],'option_d':opts[3],'correct_option':correct,'explanation':exp,'difficulty':'Medium'}))
    return out

CODING = [
('What is the output of Python expression 7 // 2?',['3','3.5','4','2'],'A','Floor division returns the integer quotient 3.','Python'),
('Which structure is best for checking balanced parentheses?',['Queue','Stack','Heap','Graph'],'B','A stack tracks the most recently opened bracket.','Stack'),
('Which technique is suitable for finding a pair in a sorted array with a target sum?',['Two pointers','DFS','BFS','Merge intervals'],'A','Move two pointers inward based on the current sum.','Arrays'),
('What is the time complexity of binary search?',['O(n)','O(log n)','O(n log n)','O(1)'],'B','The search interval is halved at each step.','Searching'),
('Which algorithm finds shortest paths in an unweighted graph?',['DFS','BFS','Heap sort','Binary search'],'B','BFS explores vertices in increasing number of edges from the source.','Graphs'),
('Which data structure supports efficient min extraction?',['Min heap','Stack','Queue','Trie'],'A','A min heap keeps the smallest key at its root.','Heap'),
('What is the purpose of a base case in recursion?',['Start a loop','Stop recursive calls','Sort input','Allocate a graph'],'B','A base case prevents infinite recursive calls.','Recursion'),
('Which approach solves problems by storing results of overlapping subproblems?',['Dynamic programming','Linear search','Selection sort','Hash collision'],'A','Dynamic programming reuses computed subproblem results.','Dynamic Programming'),
('Which sorting algorithm is stable by its standard implementation?',['Heap sort','Selection sort','Merge sort','Quick sort'],'C','Merge sort preserves the relative order of equal elements.','Sorting'),
('Which structure maps keys to values?',['Hash map','Stack','Queue','Linked list'],'A','A hash map stores key-value pairs for efficient lookup.','Hashing'),
('What does an in-place algorithm aim to minimize?',['Input size','Extra memory','Number of outputs','Compilation time'],'B','In-place algorithms use little auxiliary storage.','Algorithms'),
('Which traversal visits root before its children?',['Inorder','Postorder','Preorder','Level order only'],'C','Preorder processes the root before its subtrees.','Trees'),
('Which operation is typically O(1) for a linked list when the node is known?',['Access by index','Insert after node','Binary search','Random access'],'B','A pointer update inserts a node after a known node in constant time.','Linked Lists'),
('Which technique is useful for detecting a cycle in a linked list?',['Floyd slow-fast pointers','Binary search','Counting sort','Prim algorithm'],'A','Two pointers moving at different speeds detect a cycle.','Linked Lists'),
('What is the output of len(set([2,2,5,5,7])) in Python?',['5','4','3','2'],'C','A set stores unique values: 2, 5 and 7.','Python'),
('Which SQL command retrieves rows?',['INSERT','UPDATE','SELECT','DROP'],'C','SELECT reads data from one or more tables.','SQL'),
('Which method is commonly used to sort a list in Python in place?',['sorted()','sort()','order()','arrange()'],'B','list.sort() modifies the list in place.','Python'),
('Which pattern is used to visit every vertex in a graph?',['Traversal','Compilation','Normalization','Indexing'],'A','Graph traversal systematically visits reachable vertices.','Graphs'),
('What is the worst-case time complexity of linear search?',['O(1)','O(log n)','O(n)','O(n²)'],'C','It may inspect every element.','Searching'),
('Which technique is commonly used to find a maximum subarray sum in linear time?',['Kadane algorithm','Dijkstra algorithm','Kruskal algorithm','Euclid algorithm'],'A','Kadane maintains the best subarray ending at each position.','Arrays'),
('Which algorithm computes a minimum spanning tree by adding the cheapest safe edge?',['Kruskal','BFS','KMP','Binary search'],'A','Kruskal sorts edges and joins components without creating cycles.','Graphs'),
('Which data structure is used in function call management?',['Call stack','Priority queue','Trie','Disjoint set'],'A','Function calls and local execution state are managed on a call stack.','Stack'),
('What does Big-O notation describe?',['Exact runtime in seconds','Asymptotic growth','Source code length','CPU brand'],'B','Big-O describes an upper bound on growth as input size increases.','Complexity'),
('Which algorithm is commonly used for shortest paths with non-negative edge weights?',['Dijkstra','DFS only','KMP','Merge sort'],'A','Dijkstra repeatedly relaxes the closest unsettled vertex.','Graphs'),
('Which data structure is useful for prefix searching of words?',['Trie','Stack','Heap','Queue'],'A','A trie stores strings by shared prefixes.','Strings')]

INTERVIEW = [
('Tell me about yourself.','Give a concise introduction covering education, relevant skills, projects and career direction.','HR'),
('Why are you interested in this role?','Connect the role requirements with your skills, interests and evidence from projects or coursework.','HR'),
('What do you know about our company?','Research products, customers, values and recent developments; explain what interests you.','HR'),
('Describe a project you are proud of.','Explain the problem, users, your contribution, technology choices and measurable outcome.','Project'),
('What was the most difficult bug you solved?','Describe the symptom, investigation, root cause, fix and what you learned.','Project'),
('How do you prioritize tasks when deadlines conflict?','Explain how you assess urgency, impact, dependencies and communicate trade-offs.','Behavioural'),
('Describe a disagreement in a team.','Use a real example; show listening, evidence-based discussion and a constructive resolution.','Behavioural'),
('What are your strengths?','Choose role-relevant strengths and support each with a specific example.','HR'),
('What skill are you currently improving?','Name a genuine development area and describe the routine you use to improve it.','HR'),
('Where do you see yourself in three years?','Give a realistic answer focused on learning, responsibility and contribution.','HR'),
('Explain the difference between a process and a thread.','A process has its own address space; threads within a process share resources and execute independently.','Technical'),
('What is normalization in DBMS?','Normalization organizes relational data to reduce redundancy and update anomalies.','Technical'),
('What is the difference between a primary key and a foreign key?','A primary key uniquely identifies a row; a foreign key references a key in a related table.','Technical'),
('Explain polymorphism with an example.','Polymorphism allows a common interface to have different implementations, such as method overriding.','Technical'),
('What is the difference between stack and queue?','A stack follows LIFO; a queue follows FIFO.','Technical'),
('What happens when you enter a URL in a browser?','Cover DNS resolution, connection setup, HTTP request/response and rendering.','Technical'),
('How would you approach a problem you have never seen?','Clarify requirements, create examples, start with a simple solution, test edge cases and optimize.','Problem Solving'),
('How do you handle feedback?','Listen carefully, clarify expectations, identify an action and follow up on improvement.','Behavioural'),
('Why should we hire you as a fresher?','Show relevant fundamentals, learning ability, project evidence and a reliable work attitude.','HR'),
('Explain one technical concept to a non-technical person.','Use a familiar analogy, avoid jargon and check whether the listener followed the explanation.','Communication'),
('What would you do if you did not know an interview answer?','Be honest, explain what you do know and describe how you would find the answer.','HR'),
('How do you ensure your code is maintainable?','Use meaningful names, small functions, consistent style, tests and clear documentation.','Technical'),
('What is an API?','An API defines how software components communicate through agreed operations and data formats.','Technical'),
('How do you prepare before a technical interview?','Review fundamentals, practice problems aloud, revisit projects and prepare thoughtful questions.','Preparation'),
('Do you have any questions for us?','Ask about team goals, onboarding, success measures and the technologies used in the role.','HR')]

def interview_questions():
    return [(s, {'category':cat,'question':q,'option_a':None,'option_b':None,'option_c':None,'option_d':None,'correct_option':None,'explanation':guide,'difficulty':'Medium'}) for s in range(1,11) for q,guide,cat in INTERVIEW]

def build_all():
    apt=aptitude_questions(); tech=knowledge_questions(TECH,'technical'); code=knowledge_questions(CODING,'coding'); interview=interview_questions()
    # Each mock set is a mixed 25-question selection: aptitude + technical + coding fundamentals.
    mock=[]
    for s in range(1,11):
        pool=[x[1] for x in (apt+tech+code) if x[0]==s]
        rng=random.Random(2026+s); rng.shuffle(pool)
        mock.extend((s,q) for q in pool[:25])
    return {'aptitude':apt,'technical':tech,'coding':code,'interview':interview,'mock':mock}

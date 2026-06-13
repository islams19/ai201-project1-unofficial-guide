# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

<!-- What domain did you choose? Why is this knowledge valuable and hard to find through official channels? -->
My domain is an unofficial guide to Computer Science courses and professors at Montclair State University.I think this knowledge is valuable because as a student I want a honest information about class difficulty, workload, professor teaching style, registration choices from Previous students so I can prepare and I think most students want that too. It is hard to find through official channels because official Montclair pages explain the program but student usilly put their opinions across Reddit, Rate My Professors, etc..

---

## Documents

<!-- List your specific sources: URLs, subreddit names, forum threads, or file descriptions.
     Aim for at least 10 sources that together cover different subtopics or perspectives within your domain. -->

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Montclair BS Computer Science page | Official program overview for the CS major | https://www.montclair.edu/academics/programs/bs-computer-science/ |
| 2 | School of Computing page | Official School of Computing overview | https://www.montclair.edu/school-of-computing/ |
| 3 |  School of Computing directory | Faculty and staff information | https://www.montclair.edu/school-of-computing/directory/ |
| 4 | School of Computing contact page | Official contact and advising information | https://www.montclair.edu/school-of-computing/contact/ |
| 5 | Rate My Professors CS department | Student professor reviews for CS | https://www.ratemyprofessors.com/search/professors/630?did=11&q=%2A |

| 6 | Reddit: Computer Science at Montclair | Student discussion about the CS program | https://www.reddit.com/r/montclair/comments/oxxau1/computer_science_cs_at_montclair/ |

| 7 | Reddit: How’s the CS program? | Transfer student discussion about CS | https://www.reddit.com/r/montclair/comments/12zt4nw/hows_the_cs_program_coming_in_as_a_transfer/ |

| 8 |  Reddit: CS major | Student opinions about the CS major | https://www.reddit.com/r/montclair/comments/1500hxe/cs_major/ |

| 9 | Reddit: Computer Science department and classes | Student discussion about classes and professors | https://www.reddit.com/r/montclair/comments/102sms7/computer_science_how_is_the_computer_science/ |

| 10 |Montclair School of Computing director article | Background about School of Computing changes | https://www.montclair.edu/school-of-computing/2024/03/26/new-director-for-school-of-computing-arrives-on-campus/ |


---

## Chunking Strategy

<!-- How will you split documents into chunks?
     State your chunk size (in tokens or characters), overlap size, and explain why those
     numbers fit the structure of your documents.
     A review-heavy corpus warrants different chunking than a long FAQ. -->

**Chunk size:*800 characters*

**Overlap:*150 cheracters*

**Reasoning:** My documents are a mix of official webpages, short student reviews, and Reddit discussions. 800 characters is large enough to keep a full opinion or paragraph together, but small enough that retrieval can find specific details about professors, workload, advising, or course difficulty. The 150 character overlap helps prevent important information from being split between two chunks.*

---

## Retrieval Approach

<!-- Which embedding model are you using (e.g., all-MiniLM-L6-v2 via sentence-transformers)?
     How many chunks will you retrieve per query (top-k)?
     If you were deploying this for real users and cost wasn't a constraint, what tradeoffs
     would you weigh in choosing a different embedding model — context length, multilingual
     support, accuracy on domain-specific text, latency? -->

**Embedding model: all-MiniLM-L6-v2 using sentence-transformers**

**Top-k: 5**

**Production tradeoff reflection: For this project, all-MiniLM-L6-v2 is a good choice because it is fast and works well for short text like reviews and Reddit comments. If this were a real product, I would compare stronger embedding models for better accuracy, longer context support, and better understanding of student slang. I would also consider latency and cost because better models may be slower or more expensive.**

---

## Evaluation Plan

<!-- List your 5 test questions with their expected correct answers.
     Questions should be specific enough that you can judge whether the system's response
     is right or wrong. "What are good dining halls?" is too vague.
     "What do students say about wait times at [dining hall name] during lunch?" is testable. -->

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | What do students say about the Computer Science program at Montclair? | Students say the program can be useful, but opinions are mixed, with concerns about department quality, professors, and curriculum changes. |
| 2 | Where can students find official information about the CS major? | The official Montclair BS Computer Science page and the School of Computing page. |
| 3 | Where can students find professor reviews for Montclair CS professors? | Rate My Professors and Reddit discussions. |
| 4 | What type of information is missing from official Montclair pages? | Honest student opinions about professor teaching style, workload, difficulty, and class experience. |
| 5 | Why should the guide use both official and unofficial sources? | Official sources give accurate program information, while unofficial sources give student experiences and opinions. |


---

## Anticipated Challenges

<!-- What could go wrong? Name at least two specific risks with reasoning.
     Consider: noisy or inconsistent documents, missing source attribution, off-topic
     retrieval, chunks that split key information across boundaries. -->

1. Student reviews may be noisy or biased because some students only post when they had a very good or very bad experience.


2.Some information may become outdated because professors, courses, and curriculum requirements can change over time.

---

## Architecture

<!-- Draw a diagram of your pipeline showing the five stages:
     Document Ingestion → Chunking → Embedding + Vector Store → Retrieval → Generation
     Label each stage with the tool or library you're using.
     You can use ASCII art, a Mermaid diagram, or embed a sketch as an image.
     You'll use this diagram as context when prompting AI tools to implement each stage. -->
Document Ingestion
↓
Chunking
↓
Embedding + Vector Store
↓
Retrieval
↓
Generation
---

## AI Tool Plan

<!-- For each part of the pipeline below, describe:
     - Which AI tool you plan to use (Claude, Copilot, ChatGPT, etc.)
     - What you'll give it as input (which sections of this planning.md, which requirements)
     - What you expect it to produce
     - How you'll verify the output matches your spec

     "I'll use AI to help me code" is not a plan.
     "I'll give Claude my Chunking Strategy section and ask it to implement chunk_text()
     with my specified chunk size and overlap" is a plan. -->
I will use ChatGPT and GitHub Copilot to help implement the pipeline. I will give the AI tools my Domain, Documents, Chunking Strategy, Retrieval Approach, and Architecture sections from this planning.md file.

For document ingestion, I will ask AI to help write code that loads URLs or local text documents and cleans the text. For chunking, I will ask AI to implement a chunk_text() function using 800 characters with 150 characters of overlap. For embeddings and vector storage, I will ask AI to use sentence-transformers with all-MiniLM-L6-v2 and ChromaDB. For retrieval and generation, I will ask AI to retrieve the top 5 chunks and send them with the user question to the Groq API.

I will verify the output by running the 5 test questions from my Evaluation Plan and checking whether the system answers using the correct sources and does not make up unsupported information.

**Milestone 3 — Ingestion and chunking:**

**Milestone 4 — Embedding and retrieval:**

**Milestone 5 — Generation and interface:**

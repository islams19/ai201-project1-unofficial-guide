# The Unofficial Guide — Project 1

> **How to use this template:**
> Complete each section *after* you've built and tested the corresponding part of your system.
> Do not write placeholder text — if a section isn't done yet, leave it blank and come back.
> Every section below is required for submission. One-liners will not receive full credit.

---

## Domain
My domain is an unofficial guide to Computer Science courses and professors at Montclair State University. This knowledge is valuable because as a student I feel everyone want honest information about class difficulty, workload, professor teaching style, registration choices. It is hard to find through official channels because official Montclair pages explain the program, but student opinions are spread across Reddit, Rate My Professors, school pages, and personal conversations.

<!-- What topic or category of knowledge does your system cover?
     Why is this knowledge valuable, and why is it hard to find through official channels?
     Example: "Student reviews of CS professors at [university] — useful because official
     course descriptions don't reflect teaching style, exam difficulty, or workload." -->

---

## Document Sources

<!-- List every source you collected documents from.
     Be specific: include URLs, subreddit names, forum thread titles, or file names.
     Aim for variety — sources that together cover different subtopics or perspectives. -->

| # | Source | Type | URL or file path |
|---|--------|------|-----------------|
| 1 | Montclair BS Computer Science page | Official program overview for the CS major | https://www.montclair.edu/academics/programs/bs-computer-science/ |
| 2 | School of Computing page | Official School of Computing overview | https://www.montclair.edu/school-of-computing/ |
| 3 | School of Computing directory | Faculty and staff information | https://www.montclair.edu/school-of-computing/directory/ |
| 4 | School of Computing contact page | Official contact and advising information | https://www.montclair.edu/school-of-computing/contact/ |
| 5 | Rate My Professors CS department | Student professor reviews for CS | https://www.ratemyprofessors.com/search/professors/630?did=11&q=%2A |
| 6 | Reddit: Computer Science at Montclair | Student discussion about the CS program | https://www.reddit.com/r/montclair/comments/oxxau1/computer_science_cs_at_montclair/ |
| 7 | Reddit: How’s the CS program? | Transfer student discussion about CS | https://www.reddit.com/r/montclair/comments/12zt4nw/hows_the_cs_program_coming_in_as_a_transfer/ |
| 8 | Reddit: CS major | Student opinions about the CS major | https://www.reddit.com/r/montclair/comments/1500hxe/cs_major/ |
| 9 | Reddit: Computer Science department and classes | Student discussion about classes and professors | https://www.reddit.com/r/montclair/comments/102sms7/computer_science_how_is_the_computer_science/ |
| 10 | Montclair School of Computing director article | Background about School of Computing changes | https://www.montclair.edu/school-of-computing/2024/03/26/new-director-for-school-of-computing-arrives-on-campus/ |

---

## Chunking Strategy
Milestone 3: 
I inspected 5 representative chunks from data/chunks.jsonl. The chunks were readable and mostly complete. They did not contain obvious HTML tags but some chunks started in the middle of a word because of character-based chunking. Overall, I think the chunking strategy is acceptable for this project.

45 chunks were generated. This is slightly fewer than 50 because four Reddit sources were blocked with 403 errors. The chunks I inspected were readable so I will keep the chunk size at 800 characters and 150-character overlap for n.
<!-- Describe your chunking approach with enough specificity that someone else could reproduce it.
     Include:
     - Chunk size (characters or tokens) and why that size fits your documents
     - Overlap size and why (or why not) you used overlap
**Chunk size:** 800 characters

**Overlap:** 150 characters
**Final chunk count:**
 My documents are a mix of official webpages, short student reviews, and Reddit discussions. 800 characters is large enough to keep a full opinion or paragraph together, but small enough that retrieval can find specific details about professors, workload, advising, or course difficulty. The 150-character overlap helps prevent important information from being split between two chunks.

---

## Embedding Model
<!-- Name the embedding model you used and explain your choice.
     what tradeoffs would you weigh in choosing a different model?
     Consider: context length limits, multilingual support, accuracy on domain-specific text,
     latency, and local vs. API-hosted. -->
**Model used:**

**Production tradeoff reflection:**
---

## Grounded Generation

     beyond the retrieved documents?
     Describe both your system prompt (what instruction you gave the model) and any structural
     choices (e.g., how you formatted the context, whether you filtered low-relevance chunks).
     Do not just say "I told it to use the documents" — show the actual instruction or explain
     the mechanism. -->

**System prompt grounding instruction:**

**How source attribution is surfaced in the response:**

---

## Evaluation Report

<!-- Run your 5 test questions from planning.md through your system and record the results.
     Be honest — a partially accurate or inaccurate result that you explain well is more
     valuable than a suspiciously perfect result. -->

| # | Question | Expected answer | System response (summarized) | Retrieval quality | Response accuracy |
|---|----------|-----------------|------------------------------|-------------------|-------------------|
| 1 | What do students say about the Computer Science program at Montclair? | Students say the program can be useful, but opinions are mixed, with concerns about department quality, professors, and curriculum changes. |
| 2 | Where can students find official information about the CS major? | The official Montclair BS Computer Science page and the School of Computing page. |
| 3 | Where can students find professor reviews for Montclair CS professors? | Rate My Professors and Reddit discussions. |
| 4 | What type of information is missing from official Montclair pages? | Honest student opinions about professor teaching style, workload, difficulty, and class experience. |
| 5 | Why should the guide use both official and unofficial sources? | Official sources give accurate program information, while unofficial sources give student experiences and opinions. |


**Retrieval quality:** Relevant / Partially relevant / Off-target  
Retrieval Approach:
 I built a ChromaDB vector store using the all-MiniLM-L6-v2 embedding model from sentence-transformers. I stored each chunk with source metadata and chunk_index metadata. I tested retrieval with three evaluation questions and checked the returned chunks, sources, and distance scores.
**Response accuracy:** Accurate / Partially accurate / Inaccurate

---

## Failure Case Analysis

<!-- Identify at least one question where retrieval or generation did not work as expected.
     Write a specific explanation of *why* it failed, tied to a part of the pipeline.

     "The answer was wrong" is not an explanation.

     "The relevant information was split across a chunk boundary, so retrieval returned
     only half the context — the model didn't have enough to answer correctly" is an explanation.

     "The embedding model treated the professor's nickname as out-of-vocabulary and returned
     results from an unrelated review" is an explanation. -->

**Question that failed:**  
What do students say about the Computer Science program at Montclair?

**What the system returned:**  
The system mostly returned official Montclair program information instead of student opinions.

**Root cause (tied to a specific pipeline stage):**  
The failure happened during the document ingestion stage. Four Reddit sources were blocked with 403 errors, so the vector store had fewer unofficial student-opinion sources. Because of that, retrieval mostly found official Montclair webpages.

**What you would change to fix it:**  
I would replace the blocked Reddit sources with accessible local text files, screenshots, or other student review sources. I would also add more student-opinion documents so retrieval can return unofficial perspectives, not only official program pages.

---

## Spec Reflection

<!-- Reflect on how planning.md shaped your implementation.
     Answer both questions with at least 2–3 sentences each. -->

**One way the spec helped you during implementation:**
The planning.md file helped me organize the project before writing code. It clearly defined the domain, document sources, chunking strategy, retrieval approach, and evaluation plan. Having these requirements written down made it easier to build the ingestion and retrieval pipeline and verify that each component matched the project goals.
**One way your implementation diverged from the spec, and why:**
My implementation differed slightly from the original plan because several Reddit sources could not be ingested due to 403 access errors. As a result, the final document collection contained fewer unofficial student-review sources than expected. I continued with the accessible sources so that the pipeline could still be completed and tested successfully.
---

## AI Usage

<!-- Describe at least 2 specific instances where you used an AI tool during this project.
     For each: what did you give the AI as input, what did it produce, and what did you
     change, override, or direct differently?

     "I used Claude to help me code" is not sufficient.
     "I gave Claude my Chunking Strategy section from planning.md and asked it to implement
     chunk_text(). It returned a function using a fixed character split. I overrode the
     chunk size from 500 to 200 because my documents are short reviews, not long guides." -->

**Instance 1**

- *What I gave the AI:*
- *What it produced:*
- *What I changed or overrode:*

**Instance 2**

- *What I gave the AI:*
- *What it produced:*
- *What I changed or overrode:*

## Evaluation Plan
1. Question: What do students say about the Computer Science program at Montclair?
   Expected answer: Students have mixed opinions. Some find the program useful, but others mention concerns about professors, department quality, workload, or course structure.

2. Question: Where can students find official information about the CS major?
   Expected answer: Students can use the Montclair BS Computer Science page and School of Computing page.

3. Question: Where can students find professor reviews for Montclair CS professors?
   Expected answer: Students can use Rate My Professors and Reddit discussions.

4. Question: What information is missing from official Montclair pages?
   Expected answer: Official pages usually do not include honest student opinions about teaching style, workload, difficulty, or class experience.

5. Question: Why should the guide use both official and unofficial sources?
   Expected answer: Official sources provide accurate program information, while unofficial sources provide student experiences and opinions.

## Anticipated Challenges
1. Student reviews may be biased because students often post only when they had a very good or very bad experience.

2. Some information may become outdated because professors, courses, and degree requirements can change over time.

## AI Tool Plan
I  use ChatGPT and GitHub Copilot to help implement the project. I  give the AI tools my domain, document list, chunking strategy, retrieval approach, and evaluation plan from this planning.md file.

For document ingestion, I ask AI to help write Python code that loads URLs or local text documents and cleans the text. For chunking, I ask AI to implement a `chunk_text()` function using 800 characters with 150 characters of overlap. For embeddings and vector storage, I ask AI to use `sentence-transformers` with `all-MiniLM-L6-v2` and ChromaDB. For retrieval and generation, I ask AI to retrieve the top 5 chunks and send them with the user question to the Groq API.

I verify the output by running the 5 test questions from my Evaluation Plan and checking whether the system answers using the correct sources without making up unsupported information.
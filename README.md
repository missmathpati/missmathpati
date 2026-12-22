<h1>
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/map-dark-mobile.svg">
  <source media="(max-width: 640px)" srcset="assets/map-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/map-dark.svg">
  <img src="assets/map-light.svg" width="100%" alt="Akanksha Mathpati, AI Engineer and Data Scientist. Embark. Embrace. Empower. An animated map of twelve projects that answers three searches: hybrid retrieval in production, LLM evaluation with human review, and machine learning at scale.">
</picture>
</h1>

I build retrieval systems, multi-agent workflows and machine learning models, and I check that their answers hold up. I've done that for enterprise generative AI at the University of Chicago, sales coaching at Blue AI Labs, and mapping data with HERE Technologies.

This page follows the same rule as my systems: **claims come with sources.** The numbers link to the evidence, and where the code is private, the source says so.

**[Portfolio](https://missmathpati.vercel.app/)** &nbsp;·&nbsp; **[LinkedIn](https://www.linkedin.com/in/akanksha-a-mathpati/)** &nbsp;·&nbsp; **[Email](mailto:akankshamathpati8@gmail.com)** &nbsp;·&nbsp; **[Essays](https://theaesthetenextdoor.substack.com/)**

## More than code

<picture>
  <source media="(max-width: 640px)" srcset="assets/wall-mobile.svg">
  <img src="assets/wall.svg" width="100%" alt="Achievements. Gold Medalist, ranked first in the university with a 9.99 GPA. Best in Show at UChicago's data science capstone, with HERE Technologies. Founder and chair of the RAIT ACM Women Chapter. Top 1000 Speaker, Super Speaker Season 2, India. IEEE author. Copyright holder for MedsXplore.">
</picture>

I founded a women in tech community at my engineering college, and I speak, research[^ieee] and invent.[^meds] I also write [The Aesthete Next Door](https://theaesthetenextdoor.substack.com/), essays on human behavior, relationships and the art of paying attention.

## Ask this page

<details open>
<summary><b>Have you shipped generative AI to real users?</b></summary>
<br>

Yes. I worked on **Phoenix AI**, the University of Chicago's generative AI platform, which serves more than 50,000 users.[^phoenix] I contributed to its hybrid RAG pipelines, which combine BM25, semantic search and reranking over HR, compliance and policy documents.

`Azure OpenAI` `GPT-4o` `Cosmos DB` `Docker` `Nginx`

</details>

<details>
<summary><b>How do you know a model's output is any good?</b></summary>
<br>

I measure it against people who know the work. At Blue AI Labs I co-led **Nevara**, which turns sales calls into coaching reports. We compared its reports with ones written by expert coaches, and agreement rose **from 54% to 82%**.[^nevara]

**Clinical SOAP**, my clinical documentation prototype, applies the idea to each claim. Every statement in a note is traced to the transcript, unsupported ones get a limited number of retries, and a person reviews the result.[^soap]

</details>

<details>
<summary><b>Can you build agents that do more than chat?</b></summary>
<br>

At the Chicago Education Advocacy Cooperative I'm building a **multi-agent assistant for reviewing IEP and Section 504 plans**, the documents that set out a student's support at school. LangGraph coordinates agents that parse the plan, retrieve the relevant policy and review one against the other. A person stays in charge of the outcome.[^iep]

</details>

<details>
<summary><b>What about machine learning without an LLM?</b></summary>
<br>

With **HERE Technologies** I built models that score how fresh a map's places are and flag the ones that have probably changed. It won **Best in Show** at UChicago's Applied Data Science capstone showcase.[^here]

I've also trained 50 logistic regression models on **30 GB of Stack Overflow posts** with PySpark,[^stack] and detected malicious network traffic with Isolation Forest and supervised classifiers.[^network]

</details>

<details>
<summary><b>What's your academic background?</b></summary>
<br>

- **MS, Applied Data Science**, University of Chicago. GPA 4.0/4.0.
- **BTech, Computer Engineering**, D. Y. Patil University. GPA 9.99/10, Gold Medalist, ranked first in the university.

</details>

## How I build

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/pipeline-dark-mobile.svg">
  <source media="(max-width: 640px)" srcset="assets/pipeline-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-dark.svg">
  <img src="assets/pipeline-light.svg" width="100%" alt="Pipeline: documents feed BM25 and embeddings in parallel, then rerank, generate, verify and human review. Unsupported claims go back to generation, with a cap on retries.">
</picture>

Verification is the step I care about most. An answer that can't point to its evidence goes back, and after a fixed number of tries it goes to a person.

## Projects you can open

| Project | What it does | Built with |
|:--|:--|:--|
| [**AskADS**](https://github.com/missmathpati/MS-ADS-BOT) | Answers questions about UChicago's data science program, with numbered citations | E5 embeddings, TF-IDF, cross-encoder, ChromaDB |
| [**Ask-Lumi**](https://github.com/missmathpati/Ask-Lumi) | Finds products from a sentence or a photo | Fine-tuned CLIP, FAISS, GPT |
| [**LawGPT**](https://github.com/missmathpati/LawGPT) | Explains Indian legal documents in several languages | RAG, semantic search |
| [**MedsXplore**](https://github.com/missmathpati/MedsXplore) | Reads a photo of a medicine and returns what it is | Azure Computer Vision, NLP, about 11,000 medicines |
| [**Quill Nest**](https://quill-nest-editor.netlify.app/) | Lets several people edit one document live | React, WebSockets, operational transforms |

## Toolkit

| Area | Tools |
|:--|:--|
| **GenAI and agents** | LangGraph, LangChain, OpenAI, Azure OpenAI, Vertex AI, Hugging Face |
| **Retrieval** | BM25, FAISS, ChromaDB, hybrid search, reranking |
| **Evaluation** | RAGAS, nDCG, MRR, expert agreement, LLM-as-judge, MLflow |
| **ML and data** | Python, SQL, R, PyTorch, TensorFlow, scikit-learn, PySpark, BigQuery |
| **Shipping** | FastAPI, Docker, AWS, Azure, GCP, GitHub Actions |

<details>
<summary><b>Recently pushed</b> (updates daily)</summary>
<br>

<!-- REPOS:START -->
- <a href="https://github.com/missmathpati/portfolio-v2"><b>portfolio-v2</b></a> | TypeScript<br/>Explore repository
- <a href="https://github.com/missmathpati/missmathpati.github.io"><b>missmathpati.github.io</b></a> | HTML<br/>My Portfolio website.
- <a href="https://github.com/missmathpati/Here-Places-Capstone-Project"><b>Here-Places-Capstone-Project</b></a> | Project<br/>Best in Show — ML System for Map Freshness Detection at Scale (HERE Technologies × UChicago)
- <a href="https://github.com/missmathpati/LawGPT"><b>LawGPT</b></a> | Jupyter Notebook<br/>Explore repository
- <a href="https://github.com/missmathpati/MedsXplore"><b>MedsXplore</b></a> | Project<br/>My copyrighted project MedsXplore- Unlock Medicinal Insights.
<!-- REPOS:END -->

</details>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stripes-dark.svg">
  <img src="assets/stripes-light.svg" width="100%" alt="">
</picture>

<sub>The map at the top is a small retrieval system. It scores my project descriptions against each search with TF-IDF, and the numbers are the real similarity scores. <a href="assets/build.py">Read the code.</a></sub>

[^phoenix]: Private code. Role and user count are on my [portfolio](https://missmathpati.vercel.app/).
[^nevara]: Architecture and data flow: [AI-Sales-Coaching-Platform](https://github.com/missmathpati/AI-Sales-Coaching-Platform). Agreement figures: [portfolio](https://missmathpati.vercel.app/).
[^soap]: Prototype. The code is not public yet.
[^iep]: In progress. Private code.
[^here]: University of Chicago MS in Applied Data Science capstone, with HERE Technologies as industry partner. Summary on my [portfolio](https://missmathpati.vercel.app/).
[^stack]: [Stackoverflow-NLP-Analysis](https://github.com/missmathpati/Stackoverflow-NLP-Analysis), a group project.
[^network]: [Network-Traffic-Patterns](https://github.com/missmathpati/Network-Traffic-Patterns).
[^ieee]: On detecting cyberbullying: [Dynamics of Cyberbullying: ML Detection Models and the Role of Engagement Metrics](https://ieeexplore.ieee.org/document/10463218), IEEE Xplore.
[^meds]: [MedsXplore](https://github.com/missmathpati/MedsXplore), an app that reads medicine labels. Copyright registered February 2024.

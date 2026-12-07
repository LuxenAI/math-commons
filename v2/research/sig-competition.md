# The "SIG AI Math Competition": what the primary sources say

Date accessed: 2026-12-07 (searches run 00:08 to 00:20 America/New_York).

## Bottom line

No primary source names a "SIG AI Math Competition". I found no competition under that name or any close variant. I also found no Kaggle competition hosted by Susquehanna International Group (SIG).

The closest match is the **Understanding Challenge (Season 1)**. Susquehanna co-organizes it with SAIR (the Foundation for Science and AI Research), funds it, and Hugging Face supports it. Registration opens 10 December 2026. It is a research-mathematics exposition and discovery challenge, not an answer-format olympiad. AI models sit on its judging panel, and teams can apply for SAIR's AI and Lean tooling. Before that, Susquehanna supported SAIR's **Lean Kernel Challenge** (Stage 1 closed 20 November 2026). It is likely, but not confirmed, that the Understanding Challenge is what the request means by "SIG AI math competition". (Critic: "co-organized by Susquehanna and SAIR", Hugging Face as a supporting partner, the AI judging panel and the Open Math OS offer are now confirmed in the official rules repository [R1, R2]. "Funds it" is still supported only by the Tao-post excerpt.)

**Method limitation.** WebFetch could not load any organiser page in this session. sig.com, blog.sair.foundation, competition.sair.foundation and terrytao.wordpress.com all failed DNS resolution in the fetch tool, and `curl https://sig.com/` got a proxy 403. GitHub API reads of SAIRcompetition repositories were refused because those repositories are not attached to the session. As a result, every "confirmed" item below rests on search-engine excerpts that quote the named primary page. I did not read any of those pages in full. Allowing those hosts and re-reading the pages should be the first follow-up.

**Completeness-critic update (2026-12-07, about 01:08 America/New_York).** The obvious primary source this report missed is the official rules repository. `raw.githubusercontent.com` was reachable in this session even though the GitHub API was not, and `SAIRcompetition/understanding-challenge-season1` turned out to be the repository's name. The critic read three files from it, plus the Lean Kernel Challenge README and overview, verbatim with `curl`. They are summarised in the new subsection "Read in full by the critic [R]" below, and they settle several items that were under "Unconfirmed" or "Could not confirm". Those items are annotated in place, not deleted. Items 1 to 7 below are still **search-excerpt level** unless a critic note says otherwise. The heading has been relabelled so that it no longer implies the pages were read.

## Confirmed from primary sources, at search-excerpt level (pages not read in full; critic relabel)

"Primary" means the organiser's own page. Items 1 to 4 are Susquehanna or SAIR pages. Items 5 to 7 are announcements by Terence Tao, who chairs SAIR's board, on his blog. His posts speak for an organiser, but they are not on SAIR's own domain, so they are listed separately. **Critic note:** each item below has a primary-source URL, but its content was seen only as a search-engine excerpt. None of these pages was opened.

### Read in full by the critic [R] (raw.githubusercontent.com, fetched 2026-12-07 01:08 ET, branch `main`, commit not pinned)

These are the organisers' own rules files. They were read verbatim, not through a summariser. The sha256 of the fetched bytes is given so that later readers can detect any change.

- R1. `SAIRcompetition/understanding-challenge-season1/README.md` (sha256 `7e668905c687641e042b5111d73dbd1faf9da4ae4b15d5c1c765aff072749b95`). It states that the challenge is "co-organized by Susquehanna and the Foundation for Science and AI Research (SAIR), with Hugging Face as a supporting partner". Theme: "Why It's True, What Comes Next". Competition page: `competition.sair.foundation/competitions/understanding-challenge-s1`. The documents are under Apache-2.0. It is "inspired by the Caltech x SAIR Mathathon".
- R2. `rules/overview.md` (sha256 `ed756aaf18443b3995beee8523c04b91954a2e4f0d596d9833ace659dc050c25`):
  - **Format.** Teams of one to four people. Each team makes a video of at most 15 minutes "in their own voices, for a mathematician from another field", plus a written report of at most 10 pages **in LaTeX**. Supplementary materials and a **Lean 4 formalization are optional**.
  - **Judging.** Judges score each entry. "a panel of AI models scores it with the same rubric and flags errors and known results". The challenge is entirely online.
  - **Key dates.**
    - Dec 10 2026: registration (participants and judges) and problem proposals open.
    - Jan 10 2027: registration and proposals close, and the problem list is published.
    - Jan 20 2027: team formation and problem selection close, and submission opens.
    - Mar 5 2027: submission deadline.
    - Mar 5 to Mar 26 2027: judging.
    - Mar 31 2027: results, and every team receives its reviews.
  - **Eligibility.** "Anyone, alone or in a team of up to four. Judges cannot take part as participants."
  - **AI policy, verbatim.** "Use any tools, and say how you used them. The narration must be in your own voices."
  - **Lean.** Optional. "A Lean proof is evidence that the claims it verifies are correct."
  - **Other rules.** An open follow-up question counts if it comes with evidence. A new proof of the chosen result is allowed "if it shows better why the result is true".
  - **Open Math OS.** A team edition can be applied for at openmathmodel.org.
- R3. `problems/README.md` (sha256 `891c25fbd8a4ece715e049d78ff95cfff69c7fa46137dee949188907c0404ac7`). The problem list is published on January 10, 2027, "with the Lean and Mathlib versions to use". Anyone can propose problems from Dec 10 2026 to Jan 10 2027, and the organisers choose the list. Each problem page has the fields Area, Description ("why its known proofs are hard to understand"), Known questions ("They count as known"), References ("Everything listed counts as known") and an optional official Lean statement.
- R4. `SAIRcompetition/lean-kernel-challenge` `README.md` (sha256 `4a5561015fb2b7ee80cdc5cf8879a14b6f419eaf58e307c79cbb3314d0967a8f`) and `rules/overview.md` (sha256 `5676e44fcaff39636304227c34c8a88048d4fab8e64e9b87c61a0831b771c584`). Stage 1 co-organisers: Joachim Breitner, Leonardo de Moura, Kim Morrison and Terence Tao. Institutions: Lean FRO and SAIR. Dates: registration Aug 26 2026, launch Sep 15 2026, submission deadline Nov 20 2026 23:59 AoE, and Stage 2 begins "December 2026". Susquehanna is not named in either file.

**Still not in any file the critic read:** prizes or awards; the evidence-label list (proved, Lean-verified, computed, cited, heuristic, conjectured); the "at most five teams per result" cap; and the 16 April 2027 ceremony. All four remain at Tao-post excerpt level (item 5). The rules give "Mar 31, 2027 · Results", which does not conflict with a later ceremony.

### Search-excerpt items (original list)

### Organiser pages (sig.com, sair.foundation)

1. Susquehanna's page "Susquehanna at NeurIPS 2026" describes the Understanding Challenge as "co-organized by Susquehanna and SAIR". It "invites teams to take a known result with a hard proof, find the key idea that makes it work, and use it to discover something new". It says every team gets expert reviews and that shortlisted entries are published and credited. It gives 10 December as the registration opening. https://sig.com/neurips/
2. A SAIR blog post, "An Open Commitment to Mathematics and Science", names Susquehanna and XTX Markets as the first supporters of SAIR's open research program. Quoted text: "Susquehanna is supporting the Lean Kernel Challenge and will work with SAIR to co-create a future competition, with a broader commitment to supporting the program as it develops." The same post says working scientists and mathematicians design SAIR competitions at research level, that they can include open problems with no known answer, and that results are published openly. https://blog.sair.foundation/an-open-commitment-to-mathematics-and-science/
3. The SAIR competition platform lists "Understanding Challenge Season 1". https://competition.sair.foundation/competitions
4. The Lean Kernel Challenge, Stage 1, is a SAIR competition co-organized with the Lean FRO. Entrants write a Lean 4 implementation and prove that it matches a fixed specification on every input. Each problem has its own leaderboard: each case is scored by its median instruction count over three kernel replays, and complete passes are ranked by the sum, lowest first. https://competition.sair.foundation/competitions/lean-kernel-challenge/overview

### Announcements by the SAIR board chair (terrytao.wordpress.com)

5. Tao's post "New SAIR competition: the Understanding challenge" (4 December 2026) makes these points:
   - It is a new online mathematics challenge, co-organized and funded by Susquehanna and supported by Hugging Face. Tao states that he chairs SAIR's board.
   - Registration opens 10 December, on the SAIR competition platform. The rules are in a GitHub repository linked from the post.
   - Season 1 starts on 10 January, when SAIR publishes a list of results "whose proofs are currently not well understood".
   - Teams have one to four people. Each team picks one result, and at most five teams may take the same result.
   - Each team must identify the result's key idea and explain why its hardest step works. It must then pick a question arising from that idea and push it as far as it can. Either the question or the progress must be new.
   - Deliverables are a video of at most 15 minutes, aimed at mathematicians from other fields, and a written companion of at most 10 pages. Each main claim in the companion is labelled proved, Lean-verified, computed, cited, heuristic or conjectured.
   - Human judges (domain experts and mathematicians from other fields) and a panel of AI models score entries with a rubric covering correctness, insight and discovery.
   - The challenge is virtual, and anyone can enter.
   - Every team can apply for a team edition of SAIR's Open Math OS, which provides open models, scientific computing tools, and Lean with Mathlib.
   - The final results ceremony is on 16 April 2027.

   https://terrytao.wordpress.com/2026/12/04/new-sair-competition-the-understanding-challenge/
6. A September 2026 Tao post says support from XTX Markets and Susquehanna will "fund our next round of SAIR competitions". https://terrytao.wordpress.com/tag/sair/ **Critic note:** this URL is a tag page, not the post, and fetching it failed. The specific post was not identified, so this item has no post-level URL.
7. Tao's post on the Lean Kernel Challenge (16 September 2026) announces that competition. https://terrytao.wordpress.com/2026/09/16/sair-competition-lean-kernel-challenge/

### Related competitions that are NOT the SIG competition

No primary source links any of the following to Susquehanna as organiser.

8. **AI Mathematical Olympiad (AIMO), Progress Prize 3, on Kaggle.** XTX Markets funds it. No source found names Susquehanna as a funder. (Critic: the original wording, "Susquehanna does not", asserted an absence that no primary source states.) The Kaggle page says every ground-truth answer is an integer from 0 to 99999 inclusive. Submissions go through a Python evaluation API that serves problems one at a time. https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3
9. **AIMO Prize announcement.** An aimoprize.com post, "Third $2.2 million AIMO progress prize launched" (19 November 2025), says answers now need five digits instead of the earlier three-digit modulo answers. https://aimoprize.com/updates/2025-11-19-third-progress-prize-launched
10. **Susquehanna Predictions Cup.** Susquehanna Predictions announced, in a press release, a free simulated-trading competition for university students with a USD 30,000 prize pool. It is not a mathematics or AI-math competition. https://secure.businesswire.com/news/home/20260922468550/en/Susquehanna-Predictions-Launches-Predictions-Cup-for-University-Students
11. **HMMT.** SIG appears on the sponsor list of the Harvard-MIT Mathematics Tournament, a human contest. https://www.hmmt.org/www/about/sponsors

## Unconfirmed or secondary

These come only from search summaries, secondary sources, or sources that conflict.

- **Season dates.** In one search summary, the SAIR platform listing gave a start of 20 January 2027, a submission deadline of 5 March 2027, and judging from 5 to 26 March 2027. Tao's post says Season 1 begins on 10 January, which may be the day the list of results is published rather than the day submissions open. One summary said results come out on 31 March 2027; Tao's post gives the ceremony as 16 April 2027. Another summary said registration closes on 10 January 2027. None of these dates was read on the platform page itself. **Critic update: now confirmed [R2].** The official rules overview gives Jan 20 2027 for submission opening, Mar 5 2027 for the deadline, Mar 5 to 26 2027 for judging and Mar 31 2027 for results. Registration closes Jan 10 2027. The 16 April 2027 ceremony is still Tao-excerpt only.
- **Compute credits.** About USD 1.5 million in compute credits through Open Math OS is tied to the challenge only by reposted LinkedIn announcements.
- **SAIR blog post date.** The date of 21 September 2026 comes from a search summary, not the page.
- **Lean Kernel Challenge details.** Registration opened 26 August 2026, the launch was 15 September 2026, submissions were due 20 November 2026, and Stage 2 is planned for December 2026. The organizing committee includes Joachim Breitner and Leonardo de Moura, and the platform lists 374 participants. All of this comes from search summaries of the competition page, not a full read. **Critic update [R4].** The dates and the organisers are confirmed by the challenge's own repository. That repository lists Kim Morrison and Terence Tao as co-organisers as well. The participant count of 374 is still unconfirmed.
- **Caltech x SAIR Mathathon.** This is a separate SAIR event, co-organized with Caltech and supported by XTX Markets and National Compute. Susquehanna is not named. The source is a search summary of the SAIR page, plus news coverage (EdSource, LAist).
- **SIG hiring test.** A third-party site describes a SIG online assessment for traders and quant researchers: 17 questions in 60 minutes with a calculator allowed (quantvault.org). It is a hiring test, not a competition, and the source is unofficial.
- **Older AIMO details from secondary sources.** NVIDIA's blog says AIMO Progress Prize 2 used 50 problems solved within five hours across algebra, geometry, combinatorics and number theory. One write-up says that if one of two submitted answers is correct the score is 0.5. Neither was checked against a Kaggle rules tab.

## Could not confirm

- That any competition called "SIG AI Math Competition", or a close variant, exists. Every query below returned nothing under that name.
- That SIG has ever hosted or sponsored a Kaggle competition.
- That the Understanding Challenge is the "future competition" Susquehanna pledged to co-create in the SAIR blog post. It is likely, since sig.com calls it co-organized by Susquehanna and SAIR, but no source states the link.
- The official rules text. I did not find the GitHub repository's name or URL, and GitHub reads were blocked in this session. **Critic: resolved.** The repository is `SAIRcompetition/understanding-challenge-season1`, read through raw.githubusercontent.com; see R1 to R3.
- Prizes or awards for the Understanding Challenge: no amount or award structure found. **Critic: still unconfirmed.** Neither the README nor `rules/overview.md` mentions prizes.
- The AI policy. I could not confirm which AI tools or models are allowed, whether closed or proprietary models are allowed, whether AI use must be disclosed, or whether there are compute limits. The only confirmed tooling statement is the optional team edition of Open Math OS. **Critic: mostly resolved [R2].** The rule is "Use any tools, and say how you used them. The narration must be in your own voices." So any tools are allowed, closed models included by implication, and disclosure is required. No compute limit is stated in the overview.
- Eligibility limits beyond "anyone can enter": age, country, or exclusion of SIG or SAIR employees. **Critic: partly resolved [R2].** The overview says "Judges cannot take part as participants". It says nothing about age, country, or SIG and SAIR employees.
- Submission mechanics beyond registration on the SAIR platform and the video-plus-companion format: file formats, upload method, licensing of submissions, and whether entries are published by default. **Critic: partly resolved [R2].** The report is LaTeX and at most 10 pages, and the video narration must be in the team's own voices. Supplementary materials and a Lean 4 formalization are optional. The upload method, the licensing of submissions and publication defaults are still not stated.
- The topics of the 10 January list of results. The list is not published yet. (Critic [R3]: the list is published with the Lean and Mathlib versions to use, and anyone may propose a problem until Jan 10 2027.)

## Queries run

WebSearch (all on 2026-12-07; "ext" means extended mode):

1. `Susquehanna SIG AI math competition`
2. `Susquehanna International Group AI mathematical olympiad Kaggle`
3. `"SIG" "AI Math" competition 2026`
4. `Susquehanna sponsored AI math challenge prize`
5. `sig.com competition math AI students`
6. `Susquehanna "AI" "math competition" SIG sponsor` (ext)
7. `Kaggle competition hosted by Susquehanna International Group`
8. `"Susquehanna" "AI Math Olympiad" OR "AI math challenge" OR "math AI competition"`
9. `SAIR foundation Susquehanna competition Lean Kernel Challenge`
10. `SAIR Susquehanna XTX Markets supporters open research program mathematics` (ext)
11. `"Lean Kernel Challenge" SAIR` (ext)
12. `sig.com SAIR Susquehanna mathematics artificial intelligence support announcement`
13. `SAIR Susquehanna co-create competition announced` (ext)
14. `competition.sair.foundation competitions list 2026`
15. `SAIR "Understanding challenge" Susquehanna` (ext)
16. `terrytao.wordpress.com 2026/12/04 new SAIR competition understanding challenge rules format` (ext)
17. `sig.com neurips Susquehanna Understanding Challenge SAIR expert reviews shortlisted` (ext)
18. `github SAIRcompetition understanding-challenge rules` (ext)
19. `"SAIRcompetition" github understanding`
20. `"Understanding Challenge" SAIR Susquehanna prize money teams video 15 minutes` (ext)
21. `"Understanding Challenge" SAIR AI tools allowed language models disclosure rules` (ext)
22. `"Susquehanna" "math competition" 2026 AI university`
23. `competition.sair.foundation understanding challenge season 1 overview` (ext)
24. `"Susquehanna at NeurIPS 2026" challenge registration December 10` (ext)
25. `sig.com culture "Platinum Sponsor" "Junior Scholar Award Prize" AI panel`
26. `"Open Math OS" team edition Understanding challenge` (ext)
27. `huggingface blog SAIR Understanding challenge Susquehanna`
28. `AI Mathematical Olympiad Progress Prize 3 Kaggle answer format integer evaluation XTX Markets` (ext)
29. `aimoprize.com Progress Prize 3 results 2026`
30. `SAIR competition sponsored by Susquehanna Andrews-Curtis OR "Inverse Galois" OR IGP24`
31. `"SIG" Susquehanna "AI" math challenge 2027 announcement`

Direct reads attempted, all failed:

- WebFetch `https://blog.sair.foundation/an-open-commitment-to-mathematics-and-science/`: ENOTFOUND.
- WebFetch `https://sig.com/machinelearning`: ENOTFOUND.
- WebFetch `https://competition.sair.foundation/competitions/mathathon/overview`: ENOTFOUND.
- WebFetch `https://terrytao.wordpress.com/tag/sair/`: ENOTFOUND.
- `curl https://sig.com/`: proxy CONNECT 403.
- `gh api orgs/SAIRcompetition/repos`: 403, the session is bound to its configured repositories.
- `gh api repos/SAIRcompetition/{understanding-challenge, Understanding-Challenge, understanding, lean-kernel-challenge}`: 403, repository not enabled for the session.
- Hugging Face Hub search of `hf://spaces/SAIRfoundation`, `hf://datasets/SAIRfoundation` and `hf://spaces "understanding challenge"`: no challenge material. The datasets listed are equational-theories and IGP24 only.

Critic reads (2026-12-07 01:08 ET, `curl` to raw.githubusercontent.com):

- `SAIRcompetition/understanding-challenge-season1`: `README.md`, `rules/overview.md` and `problems/README.md` returned 200 (R1 to R3).
- `SAIRcompetition/lean-kernel-challenge`: `README.md` and `rules/overview.md` returned 200 (R4).
- These guessed paths returned 404: `understanding-challenge` (main and master), `Understanding-Challenge`, `understanding`, `understanding-challenge-s1` and `rules`.
- `https://github.com/SAIRcompetition` returned 403 from the proxy, and `git ls-remote` needs authentication.
- `sig.com/neurips/` and the Tao post failed to connect.
- Not tried: the platform page `competition.sair.foundation/competitions/understanding-challenge-s1`. Its host is blocked.

## Implications for a practice set

Unless marked "confirmed", everything in this section is inferred. (Critic: "confirmed" in the original bullets meant search-excerpt level. Where the critic has since read the rules [R2, R3], the bullet carries a note.)

- **Critic addition: problem-page template [R3].** The official problem page has the fields Area, Description (the result and "why its known proofs are hard to understand"), Known questions, References and an optional Lean statement. This is a ready-made format for practice items. The practice set should use it, with the sealed part being a reference "key idea" and a list of known questions. The rule that everything listed "counts as known" also gives a novelty test for the Discover half.

- **Answer format.** Confirmed: the Understanding Challenge is not answer-format. A submission is an exposition of a known hard proof's key idea plus a new question or new progress. It is delivered as a video of at most 15 minutes and a companion of at most 10 pages, in which every main claim carries an evidence label (proved, Lean-verified, computed, cited, heuristic, conjectured). A sealed-integer bank does not match it. Inferred: a matching practice item would seal a reference "key idea" and a short rubric, not a single answer. Its checkable parts would be the computed and Lean-verified sub-claims. The evidence labels map closely onto Math Commons' own receipt levels.
- **Timing.** Partly confirmed. Registration opens 10 December 2026, the list of results comes out around 10 January 2027, and the ceremony is 16 April 2027. The working window, roughly 20 January to 5 March 2027 or about six weeks, rests on unconfirmed platform dates. (Critic: now confirmed by the rules overview [R2]. Submission opens Jan 20 2027 and the deadline is Mar 5 2027.) Inferred: a timed practice attempt should model multi-day work on one result, not minutes per problem. Short timed runs can still drill sub-skills: locating the crux lemma, and stating and checking a follow-up question.
- **Difficulty.** Confirmed: the results are known theorems "whose proofs are currently not well understood", which is research level. Inferred: practice items should be published theorems with long or opaque proofs, not olympiad problems.
- **Topics.** Not known until the list is published. Inferred: assume broad pure mathematics. SAIR's past competitions covered equational theories, the inverse Galois problem in degree 24, modular arithmetic, and Lean kernel performance, which hints at number theory, algebra, combinatorics and formal verification, but nothing confirms the Understanding Challenge list will follow that pattern.
- **Tools.** Partly confirmed. AI models are on the judging panel, and Open Math OS (open models, scientific computing, Lean with Mathlib) is offered to teams. Inferred, and to be checked against the rules repository: open-model-first workflows and Lean-checked claims are probably favoured. Whether closed models are allowed is unknown. (Critic, checked against the rules repository [R2]: "Use any tools, and say how you used them." No model restriction is stated, and tool use must be disclosed. Lean is optional, but "evidence that the claims it verifies are correct". AI models on the judging panel "flag errors and known results", so overclaiming and missed prior art are directly penalised. That matches this harness's receipt discipline.)
- **If the team wants answer-format timed drills anyway.** The confirmed answer-format analogue is XTX's AIMO Progress Prize 3: integer answers from 0 to 99999, olympiad level, served one at a time through an API. It is a different competition with a different organiser, so practice built in that style should be labelled AIMO-style, not SIG-style.

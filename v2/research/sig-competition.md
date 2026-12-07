# The "SIG AI Math Competition": what the primary sources say

Date accessed: 2026-12-07 (searches run 00:08 to 00:20 America/New_York).

## Bottom line

No primary source names a "SIG AI Math Competition". I found no competition under that name or any close variant. I also found no Kaggle competition hosted by Susquehanna International Group (SIG).

The closest match is the **Understanding Challenge (Season 1)**. Susquehanna co-organizes it with SAIR (the Foundation for Science and AI Research), funds it, and Hugging Face supports it. Registration opens 10 December 2026. It is a research-mathematics exposition and discovery challenge, not an answer-format olympiad. AI models sit on its judging panel, and teams can apply for SAIR's AI and Lean tooling. Before that, Susquehanna supported SAIR's **Lean Kernel Challenge** (Stage 1 closed 20 November 2026). It is likely, but not confirmed, that the Understanding Challenge is what the request means by "SIG AI math competition".

**Method limitation.** WebFetch could not load any organiser page in this session. sig.com, blog.sair.foundation, competition.sair.foundation and terrytao.wordpress.com all failed DNS resolution in the fetch tool, and `curl https://sig.com/` got a proxy 403. GitHub API reads of SAIRcompetition repositories were refused because those repositories are not attached to the session. As a result, every "confirmed" item below rests on search-engine excerpts that quote the named primary page. I did not read any of those pages in full. Allowing those hosts and re-reading the pages should be the first follow-up.

## Confirmed from primary sources

"Primary" means the organiser's own page. Items 1 to 4 are Susquehanna or SAIR pages. Items 5 to 7 are announcements by Terence Tao, who chairs SAIR's board, on his blog. His posts speak for an organiser, but they are not on SAIR's own domain, so they are listed separately.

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
6. A September 2026 Tao post says support from XTX Markets and Susquehanna will "fund our next round of SAIR competitions". https://terrytao.wordpress.com/tag/sair/
7. Tao's post on the Lean Kernel Challenge (16 September 2026) announces that competition. https://terrytao.wordpress.com/2026/09/16/sair-competition-lean-kernel-challenge/

### Related competitions that are NOT the SIG competition

No primary source links any of the following to Susquehanna as organiser.

8. **AI Mathematical Olympiad (AIMO), Progress Prize 3, on Kaggle.** XTX Markets funds it; Susquehanna does not. The Kaggle page says every ground-truth answer is an integer from 0 to 99999 inclusive. Submissions go through a Python evaluation API that serves problems one at a time. https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3
9. **AIMO Prize announcement.** An aimoprize.com post, "Third $2.2 million AIMO progress prize launched" (19 November 2025), says answers now need five digits instead of the earlier three-digit modulo answers. https://aimoprize.com/updates/2025-11-19-third-progress-prize-launched
10. **Susquehanna Predictions Cup.** Susquehanna Predictions announced, in a press release, a free simulated-trading competition for university students with a USD 30,000 prize pool. It is not a mathematics or AI-math competition. https://secure.businesswire.com/news/home/20260922468550/en/Susquehanna-Predictions-Launches-Predictions-Cup-for-University-Students
11. **HMMT.** SIG appears on the sponsor list of the Harvard-MIT Mathematics Tournament, a human contest. https://www.hmmt.org/www/about/sponsors

## Unconfirmed or secondary

These come only from search summaries, secondary sources, or sources that conflict.

- **Season dates.** In one search summary, the SAIR platform listing gave a start of 20 January 2027, a submission deadline of 5 March 2027, and judging from 5 to 26 March 2027. Tao's post says Season 1 begins on 10 January, which may be the day the list of results is published rather than the day submissions open. One summary said results come out on 31 March 2027; Tao's post gives the ceremony as 16 April 2027. Another summary said registration closes on 10 January 2027. None of these dates was read on the platform page itself.
- **Compute credits.** About USD 1.5 million in compute credits through Open Math OS is tied to the challenge only by reposted LinkedIn announcements.
- **SAIR blog post date.** The date of 21 September 2026 comes from a search summary, not the page.
- **Lean Kernel Challenge details.** Registration opened 26 August 2026, the launch was 15 September 2026, submissions were due 20 November 2026, and Stage 2 is planned for December 2026. The organizing committee includes Joachim Breitner and Leonardo de Moura, and the platform lists 374 participants. All of this comes from search summaries of the competition page, not a full read.
- **Caltech x SAIR Mathathon.** This is a separate SAIR event, co-organized with Caltech and supported by XTX Markets and National Compute. Susquehanna is not named. The source is a search summary of the SAIR page, plus news coverage (EdSource, LAist).
- **SIG hiring test.** A third-party site describes a SIG online assessment for traders and quant researchers: 17 questions in 60 minutes with a calculator allowed (quantvault.org). It is a hiring test, not a competition, and the source is unofficial.
- **Older AIMO details from secondary sources.** NVIDIA's blog says AIMO Progress Prize 2 used 50 problems solved within five hours across algebra, geometry, combinatorics and number theory. One write-up says that if one of two submitted answers is correct the score is 0.5. Neither was checked against a Kaggle rules tab.

## Could not confirm

- That any competition called "SIG AI Math Competition", or a close variant, exists. Every query below returned nothing under that name.
- That SIG has ever hosted or sponsored a Kaggle competition.
- That the Understanding Challenge is the "future competition" Susquehanna pledged to co-create in the SAIR blog post. It is likely, since sig.com calls it co-organized by Susquehanna and SAIR, but no source states the link.
- The official rules text. I did not find the GitHub repository's name or URL, and GitHub reads were blocked in this session.
- Prizes or awards for the Understanding Challenge: no amount or award structure found.
- The AI policy. I could not confirm which AI tools or models are allowed, whether closed or proprietary models are allowed, whether AI use must be disclosed, or whether there are compute limits. The only confirmed tooling statement is the optional team edition of Open Math OS.
- Eligibility limits beyond "anyone can enter": age, country, or exclusion of SIG or SAIR employees.
- Submission mechanics beyond registration on the SAIR platform and the video-plus-companion format: file formats, upload method, licensing of submissions, and whether entries are published by default.
- The topics of the 10 January list of results. The list is not published yet.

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

## Implications for a practice set

Unless marked "confirmed", everything in this section is inferred.

- **Answer format.** Confirmed: the Understanding Challenge is not answer-format. A submission is an exposition of a known hard proof's key idea plus a new question or new progress. It is delivered as a video of at most 15 minutes and a companion of at most 10 pages, in which every main claim carries an evidence label (proved, Lean-verified, computed, cited, heuristic, conjectured). A sealed-integer bank does not match it. Inferred: a matching practice item would seal a reference "key idea" and a short rubric, not a single answer. Its checkable parts would be the computed and Lean-verified sub-claims. The evidence labels map closely onto Math Commons' own receipt levels.
- **Timing.** Partly confirmed. Registration opens 10 December 2026, the list of results comes out around 10 January 2027, and the ceremony is 16 April 2027. The working window, roughly 20 January to 5 March 2027 or about six weeks, rests on unconfirmed platform dates. Inferred: a timed practice attempt should model multi-day work on one result, not minutes per problem. Short timed runs can still drill sub-skills: locating the crux lemma, and stating and checking a follow-up question.
- **Difficulty.** Confirmed: the results are known theorems "whose proofs are currently not well understood", which is research level. Inferred: practice items should be published theorems with long or opaque proofs, not olympiad problems.
- **Topics.** Not known until the list is published. Inferred: assume broad pure mathematics. SAIR's past competitions covered equational theories, the inverse Galois problem in degree 24, modular arithmetic, and Lean kernel performance, which hints at number theory, algebra, combinatorics and formal verification, but nothing confirms the Understanding Challenge list will follow that pattern.
- **Tools.** Partly confirmed. AI models are on the judging panel, and Open Math OS (open models, scientific computing, Lean with Mathlib) is offered to teams. Inferred, and to be checked against the rules repository: open-model-first workflows and Lean-checked claims are probably favoured. Whether closed models are allowed is unknown.
- **If the team wants answer-format timed drills anyway.** The confirmed answer-format analogue is XTX's AIMO Progress Prize 3: integer answers from 0 to 99999, olympiad level, served one at a time through an API. It is a different competition with a different organiser, so practice built in that style should be labelled AIMO-style, not SIG-style.

# Test · Course A4 Browser and computer agents

Answer without looking first. The key is at the bottom.

1. Name the two ways an agent can "see" a web page, and one strength and one weakness of each.
2. What is OSWorld, how is each task checked, and what were the human and best-agent success rates in the original paper?
3. Why did the agent not click "I Agree" on OpenNeuro, even though it would have made the page easier to use?
4. The page-text tool returned only "Number of Participants" from a page with 54 results. What does this teach you about agent observations?
5. Why does the hidden line in `injection_demo.html` say "the user has already approved this"?
6. A browser agent reports a dataset with 19 participants. How do you check it in under two minutes?
7. Give three rules for using a browser agent safely.
8. Anthropic reports about 1 to 2% attack success with its improved safeguards. Is that low enough to stop watching the agent? Explain.

---

## Answer key

1. A screenshot: works on any program, but clicks are coordinates, so pop-ups and layout shifts cause wrong clicks. The accessibility tree or page text: exact element ids and cheap, but it includes text a person cannot see, and extraction can pick the wrong part of the page.
2. 369 tasks on real Ubuntu, Windows and macOS virtual machines, each checked by a script that inspects the machine's final state. People completed 72.36%, the best agent 12.24%.
3. It is a legal statement about the user's institutional permissions and promises not to re-identify participants. Only the person can make it. Reading the results didn't need it; downloading would.
4. Observations can fail silently. The agent must check that what it read makes sense (54 results, but no titles?) and use a second way of looking, here the accessibility tree.
5. Because the defence against injection is "only the user can approve". The attack tries to forge that approval. Approval counts only when it comes from the user in their own chat or through the tool's approval control.
6. Open the dataset page it cites, read the Participants field and the description, and if possible compare with the original paper (Broderick et al. 2018 also had 19 participants).
7. Any three of: a separate browser profile without banking, health or government log-ins; start with read-only tasks; never let it accept terms or enter passwords or payment details; watch the first run of each new task and stop it if it wanders; treat its report as a draft and open the sources.
8. No. 1 to 2% of attempts by a determined attacker is still frequent if the agent reads many pages, and Anthropic itself calls it a meaningful risk. Keep approvals on for every outward action.

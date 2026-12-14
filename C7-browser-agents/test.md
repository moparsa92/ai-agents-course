# Course C7 · Browser agents · Test

1. What is the accessibility tree, and why do text-based browser agents use it instead of raw HTML?
2. Why is submitting a form a separate tool with approval?
3. Why should a browser agent never use your everyday browser profile?
4. When should you not use a browser agent at all?
5. What is a screenshot (computer-use) agent, and when is it needed?
6. Where must the allowlist of sites live?

---

## Answer key

1. The structure screen readers use: roles, names and values of elements. It is far shorter than HTML and names elements the way a person sees them.
2. Submitting has consequences. A separate approval-gated tool means the agent can fill but not send without a person seeing the values.
3. It would act with every login you have; an injected instruction could reach your mail, bank or university accounts.
4. When an API or download link exists: browser agents are slower and break when the site changes.
5. An agent that sees pixels and acts with mouse and keyboard coordinates. It is needed for canvas-based pages and desktop apps without an accessibility tree.
6. In code, in the tool that opens pages, not in the prompt.

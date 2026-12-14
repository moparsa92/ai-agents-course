# Course C12 · Agents over databases · Test

1. Why harmonise codes in code before the agent sees the data?
2. Name three safety measures that must be in code.
3. Why does a tool that shows distinct values matter?
4. Why is "no rows" dangerous?
5. What is wrong with averaging averages?
6. What is a semantic layer?

---

## Answer key

1. An agent that "fixes" codes while answering does it differently on different days, and the errors are invisible.
2. A read-only connection; an authorizer that refuses writes, ATTACH and PRAGMA changes; row and time limits.
3. Without it, a filter like sex = 'female' on data coded 'F' returns zero rows and the model reports zero.
4. A wrong filter looks like a real zero. Check that the filter values exist.
5. When groups differ in size the result is wrong; aggregate over rows.
6. Written definitions of terms and metrics (what counts as a participant, which column means what) that the agent must use.

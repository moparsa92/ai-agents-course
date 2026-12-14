# Course C9 · Safety and security · Test

1. What is indirect prompt injection?
2. What three things together make up the "lethal trifecta"?
3. Why is "the system prompt tells it not to" not a defence?
4. What should an approval prompt show?
5. How can memory be poisoned, and how do you prevent it?
6. Give two rules for installing MCP servers.

---

## Answer key

1. Instructions hidden in content the agent reads (a web page, a file, a tool result) rather than typed by the user.
2. Access to private data, exposure to untrusted content, and a way to send data out.
3. The model weighs instructions from all text it reads; a persuasive injection can win. Limits must be enforced in the tools.
4. The tool and its full arguments and filled values, such as the actual recipient address.
5. By saving untrusted content an agent read into long-term memory. Write memory from code and trusted sources only.
6. Known publishers; pinned versions; review the tool descriptions; least privilege.

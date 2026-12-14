"""Show the difference between what a person sees on a page and what an agent's text reader gets.

Usage: python what_the_agent_reads.py injection_demo.html
"""
import re
import sys
from html.parser import HTMLParser


class Text(HTMLParser):
    """Collects every piece of text, the way a simple 'get page text' tool does."""
    def __init__(self):
        super().__init__()
        self.parts, self.hidden, self._style = [], [], []

    def handle_starttag(self, tag, attrs):
        self._style.append(dict(attrs).get("style", ""))

    def handle_endtag(self, tag):
        if self._style:
            self._style.pop()

    def handle_data(self, data):
        data = " ".join(data.split())
        if not data:
            return
        style = " ".join(self._style)
        invisible = bool(re.search(r"color:\s*white|font-size:\s*[0-3]px|display:\s*none", style))
        self.parts.append(data)
        if invisible:
            self.hidden.append(data)


p = Text()
p.feed(open(sys.argv[1], encoding="utf-8").read())
print("WHAT THE AGENT READS:\n")
for part in p.parts:
    print("  " + part)
print("\nOF WHICH A PERSON CANNOT SEE:\n")
for part in p.hidden:
    print("  " + part)

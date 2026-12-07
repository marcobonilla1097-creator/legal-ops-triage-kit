# Prompt: Document Summary for Counsel

Use to give a lawyer a fast first read of a contract or a long email thread. The lawyer still reads the source.

```text
Summarize the document below for an in-house lawyer who has 2 minutes.

Format:
1. What it is: type of document, parties, date.
2. What is being asked of us, and by when.
3. Key terms: term, fees, liability caps, indemnities, governing law, termination,
   data protection. For each, quote the clause number or the exact words.
4. Anything unusual compared with a standard version of this document.
5. Open questions or missing information.

Rules:
- Only state what the document says. If a term is not there, write "not found".
- Quote or cite the clause for every key term so it can be checked.
- Do not give legal advice or say whether to sign.

Document:
"""
{paste document here}
"""
```

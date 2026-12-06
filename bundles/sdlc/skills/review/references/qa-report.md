# QA report template

Write both files on the PR branch, then commit them (`docs(qa): QA report (#<n>)`).

## `docs/qa/<n>.md`

```
# QA - #<n> <title>
Verdict: approve | request changes
PR: #<pr>   Track: Fast | Standard | Full

## AC to test map
| AC | Test | Result |
|---|---|---|
| AC-1 | <test name or file> | pass / fail / missing |

## NFR evidence
| NFR | Target | Evidence | Result |
|---|---|---|---|

## Findings
Blocking items first, then suggestions.
```

## `docs/qa/<n>.csv`

One header row and one row per AC, same results as the map:

```
id,test,result
AC-1,<test name or file>,pass
```

Quote a field that contains a comma. Fast track: the ACs come from the issue.

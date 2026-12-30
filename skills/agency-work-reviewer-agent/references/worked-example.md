# Worked example (invented)

Ledger Lane does bookkeeping for small cafes. The founder works alone and pays a freelancer for four Google ads. The
company and every number are invented. The files are in the repo's `examples/` folder.

**Minute 1.** The founder saves the sheet as `copy-sheet.csv`. The first run needs no claims list. It finds a description
of 92 characters where Google takes 90, a headline of 31 where it takes 30, a leftover "[Add proof point]", a link to the
staging site, a link with no `utm_medium` and the same headline twice in one ad.

**Minute 2.** The agent lists what the ads claim: $9 a month, $12 a month, "Best", free for 30 days, over 1,250 cafes,
closed by the 5th. "Which are true?" The founder answers: $12, the 5th and a free trial of 14 days. That goes into
`approved-claims.txt`:

```text
Plans from $12 a month
Books closed by the 5th of each month
Try it free for 14 days
```

**Minute 3.** The second run adds four must-fix items: `$9` in D3, `Best` in C4, `30` in E4 and `1,250` in F4. Total: 10 must
fix and 1 suggested in 20 cells. Spring 4 has no flag. The $9 price is the costly one: every click would have paid for a
visitor who then sees $12.

**What the agent changed by hand.** Nothing was a false flag. It added one row the script cannot see: the landing page
does not mention the free trial that Spring 2 promises.

**Sent to the freelancer** (one item of eleven must-fix items):

```text
1. Number is not in the approved claims (Must fix)
   What is wrong: "Plans From $9 a Month" (Ads!D3)
   Why: "$9" is not in the claims list.
   Fix: Plans From $12 a Month
```

**Recheck.** The new sheet comes back as `copy-sheet-2.csv`. All ten items are fixed and `ad_check.py` finds one new must-fix:
to replace the repeated headline in Spring 3 the freelancer wrote "Books Closed by the 5th Monthly", which has 31 characters.
That is why the whole sheet is read again and not only the fixed cells.

---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Review this change before I merge it.

```diff
+app.get('/invoices/search', requireLogin, async (req, res) => {
+  const rows = await db.query(`SELECT * FROM invoices WHERE patient_name LIKE '%${req.query.q}%'`);
+  res.json(rows);
+});
```

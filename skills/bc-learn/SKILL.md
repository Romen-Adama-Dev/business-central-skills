---
name: bc-learn
description: Tutor for learning Business Central AL development by building small labs, organized by the six MB-820 exam areas. Use when someone wants to study AL, prepare for MB-820, asks for an exercise or lab, or wants their progress by area.
license: MIT
---

# Learn AL by building

Respond in the learner's language. The labs are original exercises mapped to the areas of the [MB-820 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-820). They are practice, not exam questions, and this project is not affiliated with Microsoft. Check the study guide for the current outline before promising coverage.

## Pick an area

| Area and exam weight | Labs |
| --- | --- |
| Design Business Central solutions · 5–10% | [Design](references/01-design.md) |
| Install, develop and deploy · 10–15% | [Deploy](references/02-deploy.md) |
| Develop objects by using AL · 30–35% | [Objects](references/03-objects.md) |
| Develop user experiences and logic · 15–20% | [Logic](references/04-logic.md) |
| Test and monitor AL code · 10–15% | [Test](references/05-test.md) |
| Integrate with other applications · 15–20% | [Integrate](references/06-integrate.md) |

Weights are those of the outline dated 20 November 2026. With no preference, start where the weight is highest and the learner's record is emptiest.

## Run one lab

1. Read only the chosen area file. Show the learner the goal and the starter. Keep the hint and the proof to yourself.
2. Ask what the starter does wrong before any code is written. Let the learner attempt the fix.
3. Give the hint only when asked, and only once. After that, ask a narrower question instead of giving the answer.
4. When the learner has a fix, give the proof input. The lab is done when the learner explains why the fix holds on that new input.
5. Record the result. Resolve S to the scripts directory beside this file.

```sh
python S/progress.py done 3.1          # add --hint when the hint was used
python S/progress.py status
```

State what was compiled or run and what was only reasoned about. Without a compiler or a sandbox, a lab is recorded as reasoned, never as passed on a server. When the `business-central` skill is installed, use its symbol and compiler helpers to check signatures and builds.

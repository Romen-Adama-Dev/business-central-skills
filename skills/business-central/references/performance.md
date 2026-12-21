# Measure before optimizing AL

A performance change is a claim about a number. Produce the number first.

## Loop

1. **Measure.** Reproduce with a realistic row count in a sandbox or test. Record elapsed time and database work for the same input three times. In a test, read `SessionInformation.SqlStatementsExecuted` and `SessionInformation.SqlRowsRead` before and after the call. In the client use the performance profiler, and in the editor the AL profiler.
2. **Locate.** Name the statement that produces most of the calls. A loop that issues one query per row is the usual cause.
3. **Change one thing.**
4. **Measure again** with the same input. Keep the change when the gain exceeds the spread between runs. Revert a neutral result, and revert when a test turns red.
5. **Guard.** Leave a test that fails if the statement count climbs back.

Report the command, the row count, the three readings before and after, and what was not measured. With no server, report the finding as a static deduction and give the expected number of statements as a formula of the row count.

## Rules that Microsoft Learn states

| Pattern in the code | Change | Check |
| --- | --- | --- |
| Loop that reads a few fields of a wide table | `SetLoadFields` before the read | Touching another field can trigger a just-in-time read. Leave it out for records that are inserted, deleted, renamed or copied to a temporary table. |
| `CalcFields` inside a loop | `SetAutoCalcFields` before `FindSet` | A cached result may avoid a statement |
| Loop that sums a column | `CalcSums`, with a SIFT key that holds every summed and filtered field | The key is ignored when one field is missing |
| `FindSet` to read one row, or `FindFirst` to loop | `FindFirst` for one row, `FindSet` for traversal | CodeCop AA0175, AA0181, AA0233 |
| Nested loops joining tables | Query object | Results are not cached, so measure both |
| `ModifyAll` or `DeleteAll` expected to be one statement | Count the statements | Runs row by row with trigger code, modify or delete subscribers, security filters, Media fields or table extension fields |
| Many inserts in a row | Leave the return value of `Insert` unused | Buffering stops on BLOB or `AutoIncrement` fields and is flushed by `Commit`, `Modify`, `Delete`, a find or a calc |
| Setup read inside a write transaction | Read setup first, lock late | `LockTable` holds the lock to the end of the transaction |
| API page over a temporary table | A real table above about a hundred rows | Learn's threshold |
| Report that reads without writing | `ReadIsolation` on the record, runtime 11.0 | `ReadUncommitted` can show data that is later rolled back |

Checking that a filtered set is empty with `IsEmpty()` in place of `Count()` or `FindFirst()` is common practice. No Learn page was found that states it, so treat it as a field rule.

## What the compiler stays silent about

A missing key for a filter, a FlowField read without `CalcFields`, a subscriber on a hot table event, and a `SetLoadFields` list that later code outgrows all compile cleanly. Read the callers and the subscribers before declaring a change safe.

Sources: [performance for developers](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/performance/performance-developer), [AL database methods and SQL](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/optimize-sql-al-database-methods-and-performance-on-server), [bulk inserts](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/optimize-sql-bulk-inserts), [partial records](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-partial-records), [read isolation](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-read-isolation). The loop adapts the measure-first routine in [agent-skills](https://github.com/addyosmani/agent-skills) (MIT).

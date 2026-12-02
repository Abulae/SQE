# Task 2 - White-box testing: `get_students()`

## Selected function

`backend/app.py`, function `get_students()`.

The function reads three optional query parameters (`search`, `program`, and `status`). It conditionally appends SQL predicates and parameter values, executes a parameterized query, orders the students by name, closes the connection, and returns JSON. It contains three decision points and is suitable for control-flow and branch analysis.

## Control-flow graph

```text
                 [START]
                    |
        [Read search, program, status]
                    |
             {search provided?}
              /           \
            Yes            No
             |              |
  [Add name/email LIKE]     |
             \              /
              {program provided?}
               /          \
             Yes           No
              |             |
     [Add program = ?]      |
              \            /
               {status provided?}
                /         \
              Yes          No
               |            |
      [Add status = ?]      |
               \           /
        [Add ORDER BY full_name]
                    |
          [Execute parameterized SQL]
                    |
             [Close connection]
                    |
              [Return JSON]
                    |
                  [END]
```

## Cyclomatic complexity

There are 3 predicate/decision nodes: `if search`, `if program`, and `if status`.

`V(G) = number of decisions + 1 = 3 + 1 = 4`.

Using the graph formula, `V(G) = E - N + 2P`; for one connected component (`P = 1`), `E - N + 2 = 4`.

## Independent execution paths

| Path | Search | Program | Status | Expected behavior |
|---|---|---|---|---|
| P1 | Absent | Absent | Absent | Return all students sorted by full name |
| P2 | Present | Absent | Absent | Apply name/email LIKE filter |
| P3 | Absent | Present | Absent | Apply exact program filter |
| P4 | Absent | Absent | Present | Apply exact status filter |

These four paths make each decision take both its True and False outcomes. Combined filters can be added as additional tests, but are not required to form the independent basis paths above.

The automated tests `test_02_student_list_contains_seed_data_and_is_sorted` and `test_03_get_students_search_program_and_status_filters` exercise these paths using the Flask test client.

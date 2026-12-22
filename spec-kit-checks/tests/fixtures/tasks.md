# Tasks: Notes

**Spec**: [spec.md](./spec.md) · **Plan**: [plan.md](./plan.md)

## Definition of Done

- Tests written before the code and seen failing first.

## Epic: Notes

- Description: A page where one person keeps short notes: add and delete them. No accounts, no sharing.
- Success criteria:
  - SC-001: a note is added in under 5 seconds
    - Verified by: manual: the user adds a note in the quickstart scenario and times it

## E01 Runnable, testable skeleton

- Description: An empty page with its build and test commands, the starting point of every story.
- Needed for: running and testing US1 and US2
- Acceptance criteria:
  - the empty page builds and every test level runs

### E01-T1 Build and test an empty page

- Goal: an empty page that builds and runs every test level
- Enables: US1, US2
- Depends on: —
- References: plan.md § Project Structure
- Done when:
  - the smoke test opens the empty page
- Steps:
  - [ ] smoke test for the empty page, seen failing
  - [x] project skeleton

## US1 Add a note (P1)

- Story: As a user, I want to add a note.
- Description: The user writes a short note and adds it to the list, in their own language.
- Details:
  - text field and Add button
  - blank texts are refused
- Out of scope: deleting (US2)
- Depends on: E01
- Requirements: FR-001, FR-002, FR-003
- Acceptance criteria:
  - AC1: adding "Milk" to no notes shows one note "Milk"
  - AC2: adding a blank text adds nothing
  - AC3 (FR-003): with an Italian browser the labels are in Italian

### US1-T1 Add valid notes

- Goal: a valid note is added and shown; a blank text is refused
- Covers: AC1, AC2
- Depends on: E01
- References: spec.md § User Story 1
- Done when:
  - adding "Milk" shows it and a blank text adds nothing
- Steps:
  - [ ] e2e tests for AC1 and AC2, seen failing
  - [ ] unit tests for validation, seen failing
    - Description: Check a blank text, a text of only spaces and a valid text. Files: `spec/unit/validation.test.js`.
  - [ ] validation, form and list
    - Description:

### [REMOVED] US1-T2 Old idea

### US1-T3 Show labels in the browser language

- Goal: labels follow the browser language
- Covers: AC3
- Depends on: US1-T1
- References: contracts/ui.md
- Done when:
  - with an Italian browser the labels are in Italian
- Steps:
  - [ ] e2e test for AC3, seen failing
  - [ ] labels in Italian and English

**Coverage**:

| AC | US1-T1 | US1-T3 |
| --- | --- | --- |
| AC1 | ✓ | |
| AC2 | ✓ | |
| AC3 | | ✓ |

## US2 Delete a note (P2)

- Story: As a user, I want to delete a note.
- Description: The user removes a note they no longer need.
- Depends on: US1
- Requirements: FR-004
- Acceptance criteria:
  - AC1: deleting a note makes it disappear

### US2-T1 Delete notes

- Goal: a note can be deleted and its acceptance test passes
- Covers: AC1
- Depends on: US1-T3
- References: spec.md § User Story 2
- Done when:
  - the deleted note is no longer shown
- Steps:
  - [ ] e2e test for AC1, seen failing
  - [ ] delete button

**Coverage**:

| AC | US2-T1 |
| --- | --- |
| AC1 | ✓ |

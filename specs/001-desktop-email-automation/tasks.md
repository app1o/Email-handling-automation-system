# Tasks: Desktop Email Automation

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 Create Python desktop project structure in `src/desktop_email_automation/` and `tests/`
- [X] T002 Initialize `pyproject.toml` or `requirements.txt` with Python dependencies for PySide6, google-auth-oauthlib, google-api-python-client, httpx, and SQLite support
- [X] T003 [P] Add the provided Gmail OAuth client secret file to the project root as `client_secret_765868473761-adi0nuhum1mb3enk8roips2q9tbo3qq2.apps.googleusercontent.com.json`
- [X] T004 [P] Add secure configuration loading for the Gemini API key and local app settings in `src/desktop_email_automation/config.py`
- [X] T005 [P] Create `src/desktop_email_automation/main.py` as the application entrypoint with desktop startup logic

---

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T006 Create Gmail OAuth helper module in `src/desktop_email_automation/auth.py`
- [X] T007 Create Gmail client integration module in `src/desktop_email_automation/gmail_client.py`
- [X] T008 Create Gemini client integration module in `src/desktop_email_automation/gemini_client.py`
- [X] T009 Create local persistence module in `src/desktop_email_automation/storage.py` with schema for received emails, generated replies, and processing status
- [X] T010 Create automation service coordinator in `src/desktop_email_automation/service.py` with start/stop state management and event callback support
- [X] T011 [P] Add application-wide error handling and status reporting support in `src/desktop_email_automation/service.py` and `src/desktop_email_automation/ui.py`

---

## Phase 3: User Story 1 - Start and stop the email automation service (Priority: P1)

**Goal**: Deliver the core automation flow with a desktop Start/Stop interface.

**Independent Test**: Start the automation service, confirm emails are processed and the UI shows running/stopped states.

- [X] T012 [US1] Implement Google account authentication and token refresh in `src/desktop_email_automation/auth.py`
- [X] T013 [US1] Implement unread email retrieval from Gmail in `src/desktop_email_automation/gmail_client.py`
- [X] T014 [US1] Implement reply generation using Gemini API in `src/desktop_email_automation/gemini_client.py`
- [X] T015 [US1] Implement sending replies through Gmail API in `src/desktop_email_automation/gmail_client.py`
- [X] T016 [US1] Implement the automation processing loop in `src/desktop_email_automation/service.py` to fetch unread messages, generate replies, send responses, and persist outcomes
- [X] T017 [US1] Implement the desktop main window UI in `src/desktop_email_automation/ui.py` with Start and Stop buttons and a visible service status indicator
- [X] T018 [US1] Wire the Start and Stop buttons to the automation service methods in `src/desktop_email_automation/main.py`
- [X] T019 [US1] Persist service activity summaries and last processed status in `src/desktop_email_automation/storage.py`

---

## Phase 4: User Story 2 - Store and review email records (Priority: P2)

**Goal**: Provide a dialog-based history viewer for received emails and generated replies.

**Independent Test**: Open the records dialog to verify stored email/reply history is displayed.

- [X] T020 [US2] Implement a records dialog in `src/desktop_email_automation/ui.py` to display saved message history
- [X] T021 [US2] Implement storage query functions in `src/desktop_email_automation/storage.py` for retrieving received email and reply pairs
- [X] T022 [US2] Wire the records dialog to load stored records from `storage.py` in `src/desktop_email_automation/ui.py`
- [X] T023 [US2] Implement record detail views in the dialog to show sender, subject, original email content, generated reply content, and send status
- [X] T024 [US2] Add UI feedback for no-record and error states in the record dialog within `src/desktop_email_automation/ui.py`

---

## Phase 5: User Story 3 - Persist email and response records locally (Priority: P3)

**Goal**: Ensure processed emails and generated replies survive app restarts.

**Independent Test**: Restart the app and verify previously processed records remain visible in the dialog.

- [X] T025 [US3] Implement storage persistence for received email records in `src/desktop_email_automation/storage.py`
- [X] T026 [US3] Implement storage persistence for generated reply records in `src/desktop_email_automation/storage.py`
- [X] T027 [US3] Load persisted records at application startup in `src/desktop_email_automation/main.py` or `src/desktop_email_automation/ui.py`
- [X] T028 [US3] Validate duplicate reply prevention by tracking processed Gmail message IDs in `src/desktop_email_automation/storage.py`
- [X] T029 [US3] Add startup recovery behavior for previously saved automation state and record history in `src/desktop_email_automation/ui.py`

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improve reliability, test coverage, documentation, and user experience.

- [ ] T030 [P] Add unit tests for OAuth, Gmail client, Gemini client, storage, and service logic in `tests/unit/`
- [ ] T031 [P] Add integration tests for the end-to-end automation flow with mocked Gmail and Gemini APIs in `tests/integration/`
- [X] T032 [P] Create `README.md` with setup, Gmail OAuth instructions, Gemini API configuration, and run steps
- [ ] T033 [P] Refine UI messaging, error dialogs, and service status labels in `src/desktop_email_automation/ui.py`
- [ ] T034 [P] Perform manual validation of duplicate reply prevention, API error handling, and record persistence across restarts

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; establishes the project layout and configuration.
- **Foundational (Phase 2)**: Depends on Setup completion; builds the core integration and persistence layers.
- **User Stories (Phase 3-5)**: Depend on Foundational completion and can then proceed in priority order.
- **Polish (Phase 6)**: Depends on completed story work and improves cross-cutting quality.

### User Story Dependencies

- **User Story 1 (P1)**: Requires the automation service, OAuth, Gmail, and Gemini integrations.
- **User Story 2 (P2)**: Requires persistent storage and the service flow to have saved records.
- **User Story 3 (P3)**: Requires storage persistence and record loading on startup.

### Parallel Opportunities

- `T003`, `T004`, and `T011` can be executed in parallel during Setup and Foundational phases.
- UI tasks in each user story can be developed in parallel with service implementation once the backend contract is defined.
- Test tasks in Phase 6 are parallelizable across unit and integration coverage.

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2.
2. Implement User Story 1 fully and validate service start/stop and end-to-end email processing.
3. Add record viewing for User Story 2.
4. Add persistence and restart recovery for User Story 3.
5. Finish polish and testing in Phase 6.

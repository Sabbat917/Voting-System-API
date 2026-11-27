# Voting System API

## Project overview

This project is a FastAPI backend developed from my original procedural Python voting system. It allows users to create accounts, manage candidates, cast one vote per account, view election results and identify the current winner or a tie. It replaces the original menu-based interaction with HTTP requests that can be sent through Postman.

The project was developed in Python using VS Code, FastAPI and Uvicorn. It uses functions, loops, conditional statements, lists and dictionaries, without a database or a separate frontend.

## How to run the project

1. Open the project folder in VS Code and open a terminal.
2. Create a virtual environment if you do not already have one:

   ```powershell
   python -m venv venv
   ```

3. Activate it on Windows PowerShell:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal and try again.

4. Install the required packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the server:

   ```powershell
   python -m uvicorn voting:app --reload
   ```

The API runs at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`. Press Ctrl+C in the terminal to stop the server.

## API endpoints

| Method | Endpoint | Query parameters | JSON body fields | Purpose |
| --- | --- | --- | --- | --- |
| POST | `/register` | name, password, secret_word | None | Create an account |
| POST | `/login` | name, password | None | Verify login details |
| POST | `/forgot_password` | name, secret_word | None | Verify identity for password recovery |
| PUT | `/reset_password` | name, secret_word, new_password | None | Replace an existing password |
| GET | `/all_candidates` | None | None | Display all candidates |
| GET | `/find_candidate` | id | None | Find a candidate by ID |
| GET | `/search_candidates` | name | None | Search by full or partial name |
| POST | `/add_candidate` | None | name, description | Add a candidate |
| PUT | `/update_candidate` | id | name, description | Fully update editable candidate details |
| PATCH | `/patch_candidate` | id | name and/or description | Partially update candidate details |
| DELETE | `/delete_candidate` | id | None | Remove a candidate with no votes |
| POST | `/cast_vote` | name, password, candidate_id | None | Record a vote |
| GET | `/results` | None | None | Display candidate votes and total votes |
| GET | `/winner` | None | None | Display the current winner, tie or empty-state message |

## Example requests

Use Postman to send the following requests to the running local server. The credentials below are fictional test values.

Register a voter (POST):

```text
http://127.0.0.1:8000/register?name=James&password=Kigali123&secret_word=Mountain
```

Cast a vote (POST):

```text
http://127.0.0.1:8000/cast_vote?name=James&password=Kigali123&candidate_id=1
```

View results (GET):

```text
http://127.0.0.1:8000/results
```

Add a candidate (POST): `http://127.0.0.1:8000/add_candidate`. Select Body > raw > JSON and enter:

```json
{
    "name": "Daniel",
    "description": "Candidate 4"
}
```

## Data storage

The `users` list stores registered account dictionaries, the `candidates` list stores candidate dictionaries containing IDs, names, descriptions and vote counts, and the `used_ids` list records the IDs of users who have voted. The initial candidates are Chris, David and Mike, each with zero votes. Data is stored in memory and resets when the server restarts or reloads.

## Validation and verification

The API rejects blank required fields, passwords shorter than six characters, non-positive candidate IDs, incorrect data types in candidate request bodies, duplicate account or candidate names, nonexistent records and incorrect credentials. It prevents a user account from voting twice. Candidates with recorded votes cannot be deleted or renamed, but their descriptions can still be updated. PUT requires both editable fields, while PATCH accepts either field independently. The winner function handles single winners, ties, no votes and empty candidate lists.

## Testing with Postman

The Postman collection contains named requests for account registration, login, password recovery, candidate management, voting, election results and winner detection. Testing covers successful operations, invalid inputs, duplicate records, incorrect credentials, missing fields and boundary cases.

Import the exported collection into Postman and start the local server before sending requests. Some tests depend on earlier requests, such as registering a user before voting or casting a vote before testing duplicate voting. Restart the server when a test requires fresh data. Requests for different election states must be run with their appropriate setup; running the entire collection in order without resets is not guaranteed to reproduce every expected response.

## Limitations

This is an educational prototype for local testing, not a production election platform. Data is not persistent, passwords and secret words are stored in plain text, and credentials are passed in query parameters. Login does not create a session or token, candidate management has no administrator access controls, and separate accounts can be created by the same person. The winner endpoint reports the current result rather than closing an election. Concurrent requests are not protected by transactions or locks. Most application-level errors use clear text messages with HTTP 200, while FastAPI rejects malformed or missing typed inputs with HTTP 422. Only fictional credentials should be used.

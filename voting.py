from fastapi import FastAPI

app = FastAPI()

# Registered users
users = []

# Election candidates
candidates = [
    {"id": 1, "name": "Chris", "description": "Candidate 1", "votes": 0},
    {"id": 2, "name": "David", "description": "Candidate 2", "votes": 0},
    {"id": 3, "name": "Mike", "description": "Candidate 3", "votes": 0}
]

# IDs of users who have already voted
used_ids = []


# Register a new user
@app.post("/register")
def register_user(name: str, password: str, secret_word: str):

    # Validate required fields
    if name.strip() == "" or password.strip() == "" or secret_word.strip() == "":
        return "All fields are required"

    # Validate password length
    if len(password) < 6:
        return "Password must contain at least 6 characters"

    # Prevent duplicate accounts
    for existing_user in users:
        if existing_user["name"].lower() == name.strip().lower():
            return "An account with this name already exists"

    # Register the user
    new_user = {
        "id": len(users) + 1,
        "name": name.strip(),
        "password": password,
        "secret_word": secret_word
    }

    users.append(new_user)

    return {
        "message": "Account created successfully",
        "id": new_user["id"],
        "name": new_user["name"]
    }

# Log in to an existing account
@app.post("/login")
def login(name: str, password: str):

    # Check required fields
    if name.strip() == "" or password.strip() == "":
        return "All fields are required"

    # Find the registered user
    for user in users:
        if user["name"].lower() == name.strip().lower():
            if user["password"] == password:
                return {
                    "message": "Login successful",
                    "id": user["id"],
                    "name": user["name"]
                }
            else:
                return "Incorrect password"

    return "User not found"
# Verify the user for password recovery
@app.post("/forgot_password")
def forgot_password(name: str, secret_word: str):

    # Validate required fields
    if name.strip() == "" or secret_word.strip() == "":
        return "All fields are required"

    # Find the registered user
    for user in users:
        if user["name"].lower() == name.strip().lower():
            if user["secret_word"] == secret_word:
                return "Identity verified. You can reset your password"
            else:
                return "Incorrect secret word"

    return "User not found" 
# Reseting user's password
@app.put("/reset_password")
def reset_password(name: str, secret_word: str, new_password: str):

    # Validating required fields
    if name.strip() == "" or secret_word.strip() == "" or new_password.strip() == "":
        return "All fields are required"

    # Validating password length
    if len(new_password) < 6:
        return "Password must contain at least 6 characters"

    # Find and verify the user
    for user in users:
        if user["name"].lower() == name.strip().lower():
            if user["secret_word"] == secret_word:
                user["password"] = new_password
                return "Password reset successfully"
            else:
                return "Incorrect secret word"

    return "User not found"

# Display all election candidates
@app.get("/all_candidates")
def get_all_candidates():
    return candidates

# Find a candidate by ID
@app.get("/find_candidate")
def find_candidate(id: int):

    if id <= 0:
        return "Candidate ID must be positive"

    for candidate in candidates:
        if candidate["id"] == id:
            return candidate

    return "Candidate not found"

# Search candidates by name
@app.get("/search_candidates")
def search_candidates(name: str):

    if name.strip() == "":
        return "Enter a candidate name"

    results = []

    for candidate in candidates:
        if name.strip().lower() in candidate["name"].lower():
            results.append(candidate)

    if len(results) == 0:
        return "No matching candidates found"

    return results

# Add a new candidate
@app.post("/add_candidate")
def add_candidate(candidate: dict):

    # Check required fields
    if "name" not in candidate or "description" not in candidate:
        return "All fields are required"

    name = candidate["name"]
    description = candidate["description"]

    # Validate data types
    if type(name) != str or type(description) != str:
        return "Name and description must be text"

    # Reject empty values
    if name.strip() == "" or description.strip() == "":
        return "All fields are required"

    # Prevent duplicate candidates
    for existing_candidate in candidates:
        if existing_candidate["name"].lower() == name.strip().lower():
            return "Candidate already exists"

    # Generate a unique candidate ID
    new_id = 1

    for existing_candidate in candidates:
        if existing_candidate["id"] >= new_id:
            new_id = existing_candidate["id"] + 1

    # Create the candidate
    new_candidate = {
        "id": new_id,
        "name": name.strip(),
        "description": description.strip(),
        "votes": 0
    }

    candidates.append(new_candidate)

    return {
        "message": "Candidate added successfully",
        "candidate": new_candidate
    }

# Fully update a candidate
@app.put("/update_candidate")
def update_candidate(id: int, updated_candidate: dict):

    # Validate candidate ID
    if id <= 0:
        return "Candidate ID must be positive"

    # Check required fields
    if "name" not in updated_candidate or "description" not in updated_candidate:
        return "All fields are required"

    name = updated_candidate["name"]
    description = updated_candidate["description"]

    # Validate data types
    if type(name) != str or type(description) != str:
        return "Name and description must be text"

    # Reject empty values
    if name.strip() == "" or description.strip() == "":
        return "All fields are required"

    # Find the candidate
    for candidate in candidates:
        if candidate["id"] == id:

            # Protect candidate identity after voting
            if candidate["votes"] > 0:
                if candidate["name"] != name.strip():
                    return "Cannot change the name of a candidate who has received votes"

            # Prevent duplicate names
            for existing_candidate in candidates:
                if existing_candidate["id"] != id:
                    if existing_candidate["name"].lower() == name.strip().lower():
                        return "Candidate already exists"

            candidate["name"] = name.strip()
            candidate["description"] = description.strip()

            return {
                "message": "Candidate updated successfully",
                "candidate": candidate
            }

    return "Candidate not found"

# Partially update a candidate
@app.patch("/patch_candidate")
def patch_candidate(id: int, changes: dict):

    # Validate candidate ID
    if id <= 0:
        return "Candidate ID must be positive"

    # Check that at least one editable field is provided
    if "name" not in changes and "description" not in changes:
        return "Provide a name or description to update"

    # Find the candidate
    for candidate in candidates:
        if candidate["id"] == id:

            # Validate the new name
            if "name" in changes:
                if type(changes["name"]) != str:
                    return "Name must be text"

                if changes["name"].strip() == "":
                    return "Name cannot be empty"

                # Protect candidate identity after voting
                if candidate["votes"] > 0:
                    if candidate["name"] != changes["name"].strip():
                        return "Cannot change the name of a candidate who has received votes"

                # Prevent duplicate names
                for existing_candidate in candidates:
                    if existing_candidate["id"] != id:
                        if existing_candidate["name"].lower() == changes["name"].strip().lower():
                            return "Candidate already exists"

            # Validate the new description
            if "description" in changes:
                if type(changes["description"]) != str:
                    return "Description must be text"

                if changes["description"].strip() == "":
                    return "Description cannot be empty"

            # Apply the validated changes
            if "name" in changes:
                candidate["name"] = changes["name"].strip()

            if "description" in changes:
                candidate["description"] = changes["description"].strip()

            return {
                "message": "Candidate partially updated successfully",
                "candidate": candidate
            }

    return "Candidate not found"

# Delete a candidate
@app.delete("/delete_candidate")
def delete_candidate(id: int):

    # Validate candidate ID
    if id <= 0:
        return "Candidate ID must be positive"

    # Find the candidate
    for candidate in candidates:
        if candidate["id"] == id:

            # Protect existing votes
            if candidate["votes"] > 0:
                return "Cannot delete a candidate who has received votes"

            # Remove the candidate
            candidates.remove(candidate)

            return "Candidate deleted successfully"

    return "Candidate not found"

# Cast a vote
@app.post("/cast_vote")
def cast_vote(name: str, password: str, candidate_id: int):

    # Validate required fields
    if name.strip() == "" or password.strip() == "":
        return "All fields are required"

    # Validate candidate ID
    if candidate_id <= 0:
        return "Candidate ID must be positive"

    # Find and verify the voter
    for user in users:
        if user["name"].lower() == name.strip().lower():

            if user["password"] != password:
                return "Incorrect password"

            # Prevent duplicate voting
            if user["id"] in used_ids:
                return "You have already voted"

            # Find the selected candidate
            for candidate in candidates:
                if candidate["id"] == candidate_id:

                    candidate["votes"] += 1
                    used_ids.append(user["id"])

                    return {
                        "message": "Vote cast successfully",
                        "candidate": candidate["name"]
                    }

            return "Candidate not found"

    return "User not found"

# View election results
@app.get("/results")
def view_results():

    results = []
    total_votes = 0

    for candidate in candidates:

        results.append({
            "name": candidate["name"],
            "votes": candidate["votes"]
        })

        total_votes += candidate["votes"]

    return {
        "results": results,
        "total_votes": total_votes
    }

# Declare election winner
@app.get("/winner")
def declare_winner():

    # Check if candidates exist
    if len(candidates) == 0:
        return "No candidates available"

    highest_votes = 0
    winners = []

    # Find the highest number of votes
    for candidate in candidates:
        if candidate["votes"] > highest_votes:
            highest_votes = candidate["votes"]

    # Check if any votes have been cast
    if highest_votes == 0:
        return "No votes have been cast"

    # Find candidates with the highest votes
    for candidate in candidates:
        if candidate["votes"] == highest_votes:
            winners.append(candidate["name"])

    # Declare a single winner
    if len(winners) == 1:
        return {
            "message": "Election winner",
            "winner": winners[0],
            "votes": highest_votes
        }

    # Declare a tie
    else:
        return {
            "message": "Election tie",
            "candidates": winners,
            "votes": highest_votes
        }


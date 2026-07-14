import json
import os

# Added quotes around the file name string
SAVE_FILE = "level.json"

def save_game(username, x, y):
    # Added quotes to dictionary keys and file mode
    data = {
        "username": username,
        "x": x,
        "y": y
    }
    with open(SAVE_FILE, "w") as file:
        json.dump(data, file)
    print("Game Saved.")

# Added parentheses and colon to function definition
def load_game():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as file:
            data = json.load(file)
        # Fixed quotes inside the f-string
        print(f"Welcome back, {data['username']}! Loading your progress...")
        return data["username"], data["x"], data["y"]
    return None

x = 0
y = 0

print("Moving Game Version Dev-0.1.3 By Anything Games Studios")

saved_data = load_game()
if saved_data:
    name, x, y = saved_data
else:
    name = input("Enter Your Username: ")
    print(f"Hello, {name}!")

while True:
    print(f"\nYour coordinates are: {x},{y}")
    print("Would you like to move:")
    print("1. North")
    print("2. South")
    print("3. East")
    print("4. West")
    print("5. Quit and Save")  # Clarified option 5
    print("6. Changelog")
    print("7. Say Goodbye to the text version")

    choice = input("Enter your choice (1-7): ")

    if choice == "1":
        y += 1
    elif choice == "2":
        y -= 1
    elif choice == "3":
        x += 1
    elif choice == "4":
        x -= 1
    elif choice == "5":
        # Automatically saves progress right before exiting
        save_game(name, x, y)
        print("Thanks for playing!")
        break
    elif choice == "6":
        print("Changelog:\n- Focusing More on Digital Version, This is the last text version.")
    elif choice == "7":
        print("Goodbye, Welcome to the new Digital Version..")
    else:
        print("Error: Invalid choice!")
        continue # Skips printing coordinates if the choice was invalid

    print(f"Your coordinates are now: {x},{y}")

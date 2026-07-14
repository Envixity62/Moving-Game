x = 0 
y = 0 

print("Moving Game Version Dev-0.1.0") 
name = input("Enter Your Username: ") 
print(f"Hello, {name}!") 

while True: 
    print(f"\nYour coordinates are: {x},{y}") 
    print("Would you like to move:") 
    print("1. North") 
    print("2. South") 
    print("3. East") 
    print("4. West") 
    print("5. Exit Game") 
    
    choice = input("Enter your choice (1-5): ") 
    
    if choice == "1": 
        y += 1 
    elif choice == "2": 
        y -= 1 
    elif choice == "3": 
        x += 1 
    elif choice == "4": 
        x -= 1 
    elif choice == "5": 
        print("Thanks for playing!") 
        break 
    else: 
        print("Error") 
        
    print(f"Your coordinates are now: {x},{y}")

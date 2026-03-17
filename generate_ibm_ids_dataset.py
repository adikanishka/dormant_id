import random
import json
from datetime import datetime, timedelta

def generate_ibm_id():
    """Generate a random IBM ID in the format IBMid-XXXXXXXXXX"""
    # Generate 10 random alphanumeric characters (uppercase letters and digits)
    chars = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    random_part = ''.join(random.choice(chars) for _ in range(10))
    return f"IBMid-{random_part}"

def random_date(start_date, end_date):
    """Generate a random date between start_date and end_date"""
    time_between = end_date - start_date
    days_between = time_between.days
    random_days = random.randint(0, days_between)
    return start_date + timedelta(days=random_days)

def generate_recent_user():
    """Generate a recent user record (last_login within 0-1 year, created within last 3 years)"""
    today = datetime.now()
    
    # created_date: within last 3 years
    created_start = today - timedelta(days=3*365)
    created_date = random_date(created_start, today)
    
    # last_login: within last 0-1 year, but after created_date
    login_start = max(created_date, today - timedelta(days=365))
    last_login = random_date(login_start, today)
    
    return {
        "id": generate_ibm_id(),
        "created_date": created_date.strftime("%Y-%m-%d"),
        "last_login": last_login.strftime("%Y-%m-%d"),
        "status": "active"
    }

def generate_4year_dormant_user():
    """Generate a 4-year dormant user (last_login ~4 years ago, created 4-6 years ago)"""
    today = datetime.now()
    
    # last_login: around 4 years ago (3.5 to 4.5 years)
    login_start = today - timedelta(days=int(4.5*365))
    login_end = today - timedelta(days=int(3.5*365))
    last_login = random_date(login_start, login_end)
    
    # created_date: 4-6 years ago, but before last_login
    created_start = today - timedelta(days=6*365)
    created_end = last_login - timedelta(days=1)  # At least 1 day before last_login
    created_date = random_date(created_start, created_end)
    
    return {
        "id": generate_ibm_id(),
        "created_date": created_date.strftime("%Y-%m-%d"),
        "last_login": last_login.strftime("%Y-%m-%d"),
        "status": "dormant"
    }

def generate_5year_dormant_user():
    """Generate a 5-year dormant user (last_login ~5 years ago, created 5-7 years ago)"""
    today = datetime.now()
    
    # last_login: around 5 years ago (4.5 to 5.5 years)
    login_start = today - timedelta(days=int(5.5*365))
    login_end = today - timedelta(days=int(4.5*365))
    last_login = random_date(login_start, login_end)
    
    # created_date: 5-7 years ago, but before last_login
    created_start = today - timedelta(days=7*365)
    created_end = last_login - timedelta(days=1)  # At least 1 day before last_login
    created_date = random_date(created_start, created_end)
    
    return {
        "id": generate_ibm_id(),
        "created_date": created_date.strftime("%Y-%m-%d"),
        "last_login": last_login.strftime("%Y-%m-%d"),
        "status": "dormant"
    }

def generate_dataset():
    """Generate the complete dataset of 1000 IBM ID records"""
    dataset = []
    
    # Group 1: Recent Users (400 records)
    print("Generating Group 1: Recent Users (400 records)...")
    for i in range(400):
        dataset.append(generate_recent_user())
    
    # Group 2: 4-Year Dormant Users (300 records)
    print("Generating Group 2: 4-Year Dormant Users (300 records)...")
    for i in range(300):
        dataset.append(generate_4year_dormant_user())
    
    # Group 3: 5-Year Dormant Users (300 records)
    print("Generating Group 3: 5-Year Dormant Users (300 records)...")
    for i in range(300):
        dataset.append(generate_5year_dormant_user())
    
    # Shuffle the dataset to mix the groups
    random.shuffle(dataset)
    
    return dataset

def main():
    """Main function to generate and save the dataset"""
    print("Starting IBM ID Test Dataset Generation...")
    print(f"Total records to generate: 1000")
    print("-" * 50)
    
    # Generate the dataset
    dataset = generate_dataset()
    
    # Save to JSON file
    output_file = "ibm_ids_test_dataset.json"
    with open(output_file, 'w') as f:
        json.dump(dataset, f, indent=2)
    
    print("-" * 50)
    print(f"✓ Dataset generated successfully!")
    print(f"✓ Total records: {len(dataset)}")
    print(f"✓ Saved to: {output_file}")
    
    # Display sample records
    print("\nSample records:")
    for i in range(min(10, len(dataset))):
        print(f"\nRecord {i+1}:")
        print(json.dumps(dataset[i], indent=2))

if __name__ == "__main__":
    main()

# Made with Bob

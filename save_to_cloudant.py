import json
from ibmcloudant.cloudant_v1 import CloudantV1, Document
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from ibm_cloud_sdk_core import ApiException
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_cloudant_client():
    """
    Initialize and return a Cloudant client using IAM authentication.
    
    Required environment variables:
    - CLOUDANT_URL: Your Cloudant service URL
    - CLOUDANT_APIKEY: Your IBM Cloud API key
    """
    # Get credentials from environment variables
    cloudant_url = os.getenv('CLOUDANT_URL')
    cloudant_apikey = os.getenv('CLOUDANT_APIKEY')
    
    if not cloudant_url or not cloudant_apikey:
        raise ValueError(
            "Missing required environment variables. "
            "Please set CLOUDANT_URL and CLOUDANT_APIKEY in your .env file"
        )
    
    # Create IAM authenticator
    authenticator = IAMAuthenticator(cloudant_apikey)
    
    # Create Cloudant client
    client = CloudantV1(authenticator=authenticator)
    client.set_service_url(cloudant_url)
    
    return client

def create_database_if_not_exists(client, db_name):
    """
    Create a database if it doesn't already exist.
    
    Args:
        client: Cloudant client instance
        db_name: Name of the database to create
    
    Returns:
        bool: True if database was created or already exists
    """
    try:
        # Try to get database info (checks if it exists)
        client.get_database_information(db=db_name).get_result()
        print(f"✓ Database '{db_name}' already exists")
        return True
    except ApiException as e:
        if e.code == 404:
            # Database doesn't exist, create it
            try:
                client.put_database(db=db_name).get_result()
                print(f"✓ Database '{db_name}' created successfully")
                return True
            except ApiException as create_error:
                print(f"✗ Error creating database: {create_error}")
                return False
        else:
            print(f"✗ Error checking database: {e}")
            return False

def save_records_to_cloudant(client, db_name, records, batch_size=100):
    """
    Save records to Cloudant database in batches using bulk operations.
    
    Args:
        client: Cloudant client instance
        db_name: Name of the database
        records: List of records to save
        batch_size: Number of records to save per batch (default: 100)
    
    Returns:
        dict: Summary of the operation
    """
    total_records = len(records)
    successful = 0
    failed = 0
    
    print(f"\nSaving {total_records} records to Cloudant database '{db_name}'...")
    print(f"Batch size: {batch_size}")
    print("-" * 60)
    
    # Process records in batches
    for i in range(0, total_records, batch_size):
        batch = records[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (total_records + batch_size - 1) // batch_size
        
        print(f"Processing batch {batch_num}/{total_batches} ({len(batch)} records)...", end=" ")
        
        try:
            # Convert records to Document objects
            docs = []
            for record in batch:
                # Use the IBM ID as the document _id for easy retrieval
                # Create a copy of the record and rename 'id' to '_id'
                doc_data = record.copy()
                doc_data['_id'] = doc_data.pop('id')
                docs.append(doc_data)
            
            # Bulk insert documents
            response = client.post_bulk_docs(
                db=db_name,
                bulk_docs={'docs': docs}
            ).get_result()
            
            # Count successful and failed operations
            batch_successful = sum(1 for r in response if 'ok' in r and r['ok'])
            batch_failed = len(batch) - batch_successful
            
            successful += batch_successful
            failed += batch_failed
            
            print(f"✓ Success: {batch_successful}, Failed: {batch_failed}")
            
        except ApiException as e:
            print(f"✗ Error: {e}")
            failed += len(batch)
    
    print("-" * 60)
    print(f"\n📊 Summary:")
    print(f"  Total records: {total_records}")
    print(f"  Successfully saved: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Success rate: {(successful/total_records)*100:.2f}%")
    
    return {
        'total': total_records,
        'successful': successful,
        'failed': failed
    }

def load_json_file(filename):
    """
    Load data from a JSON file.
    
    Args:
        filename: Path to the JSON file
    
    Returns:
        list: List of records from the JSON file
    """
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        print(f"✓ Loaded {len(data)} records from '{filename}'")
        return data
    except FileNotFoundError:
        print(f"✗ Error: File '{filename}' not found")
        return []
    except json.JSONDecodeError as e:
        print(f"✗ Error parsing JSON file: {e}")
        return []

def main():
    """
    Main function to load data from JSON and save to Cloudant.
    """
    print("=" * 60)
    print("IBM IDs Dataset → Cloudant Database")
    print("=" * 60)
    
    # Configuration
    json_file = "ibm_ids_test_dataset.json"
    db_name = "ibm_ids_database"  # Change this to your desired database name
    batch_size = 100  # Adjust batch size as needed
    
    try:
        # Step 1: Load data from JSON file
        print("\n[1/4] Loading data from JSON file...")
        records = load_json_file(json_file)
        
        if not records:
            print("✗ No records to save. Exiting.")
            return
        
        # Step 2: Initialize Cloudant client
        print("\n[2/4] Connecting to Cloudant...")
        client = get_cloudant_client()
        print("✓ Connected to Cloudant successfully")
        
        # Step 3: Create database if it doesn't exist
        print(f"\n[3/4] Checking/creating database '{db_name}'...")
        if not create_database_if_not_exists(client, db_name):
            print("✗ Failed to create/access database. Exiting.")
            return
        
        # Step 4: Save records to Cloudant
        print(f"\n[4/4] Saving records to Cloudant...")
        result = save_records_to_cloudant(client, db_name, records, batch_size)
        
        print("\n" + "=" * 60)
        if result['failed'] == 0:
            print("✓ All records saved successfully!")
        else:
            print(f"⚠ Completed with {result['failed']} failures")
        print("=" * 60)
        
    except ValueError as e:
        print(f"\n✗ Configuration Error: {e}")
        print("\nPlease create a .env file with the following variables:")
        print("  CLOUDANT_URL=https://your-instance.cloudantnosqldb.appdomain.cloud")
        print("  CLOUDANT_APIKEY=your-ibm-cloud-api-key")
    except Exception as e:
        print(f"\n✗ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

# Made with Bob
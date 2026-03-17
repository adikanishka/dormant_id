"""
Fetch Records from Cloudant View with Pagination
Retrieves records from a Cloudant database view using pagination,
processes them in batches, and appends each batch to a flat file.
"""

import json
import os
import time
from datetime import datetime
from typing import List, Dict, Optional
from ibmcloudant.cloudant_v1 import CloudantV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from ibm_cloud_sdk_core import ApiException
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def connect_to_cloudant() -> CloudantV1:
    """
    Initialize and return a Cloudant client using IAM authentication.
    
    Returns:
        CloudantV1: Authenticated Cloudant client
    
    Raises:
        ValueError: If required environment variables are missing
    """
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
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] ✓ Connected to Cloudant successfully")
    return client


def fetch_batch(
    client: CloudantV1,
    db_name: str,
    design_doc: str,
    view_name: str,
    limit: int = 100,
    skip: int = 0
) -> List[Dict]:
    """
    Fetch a batch of records from a Cloudant view.
    
    Args:
        client: Cloudant client instance
        db_name: Name of the database
        design_doc: Design document name (without '_design/' prefix)
        view_name: View name
        limit: Number of records to fetch (default: 100)
        skip: Number of records to skip (default: 0)
    
    Returns:
        List of records from the view
    
    Raises:
        ApiException: If there's an error fetching from Cloudant
    """
    try:
        # Query the view with pagination parameters
        response = client.post_view(
            db=db_name,
            ddoc=design_doc,
            view=view_name,
            limit=limit,
            skip=skip,
            include_docs=True  # Include full document content
        ).get_result()
        
        # Extract documents from the response
        records = []
        for row in response.get('rows', []):
            if 'doc' in row:
                # Get the document and remove Cloudant metadata
                doc = row['doc'].copy()
                # Rename _id back to id for consistency
                if '_id' in doc:
                    doc['id'] = doc.pop('_id')
                # Remove _rev (revision) field
                doc.pop('_rev', None)
                records.append(doc)
        
        return records
    
    except ApiException as e:
        print(f"✗ Error fetching batch: {e}")
        raise


def write_batch_to_file(records: List[Dict], filename: str) -> None:
    """
    Append a batch of records to a JSON Lines file.
    
    Each record is written as a single JSON object per line.
    
    Args:
        records: List of records to write
        filename: Path to the output file
    """
    try:
        with open(filename, 'a', encoding='utf-8') as f:
            for record in records:
                # Write each record as a single line of JSON
                json_line = json.dumps(record, ensure_ascii=False)
                f.write(json_line + '\n')
    except Exception as e:
        print(f"✗ Error writing to file: {e}")
        raise


def fetch_all_records_from_view(
    db_name: str,
    design_doc: str,
    view_name: str,
    output_file: str = "dormant_ids_batches.jsonl",
    batch_size: int = 100
) -> Dict:
    """
    Fetch all records from a Cloudant view using pagination and save to file.
    
    Args:
        db_name: Name of the database
        design_doc: Design document name (without '_design/' prefix)
        view_name: View name
        output_file: Path to output file (default: dormant_ids_batches.jsonl)
        batch_size: Number of records per batch (default: 100)
    
    Returns:
        Dictionary with summary statistics
    """
    start_time = time.time()
    start_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print("=" * 70)
    print(f"[{start_timestamp}] Starting fetch operation")
    print(f"Fetching records from view: {design_doc}/{view_name}")
    print(f"Database: {db_name}")
    print(f"Output file: {output_file}")
    print(f"Batch size: {batch_size}")
    print("=" * 70)
    
    # Clear the output file if it exists (start fresh)
    if os.path.exists(output_file):
        os.remove(output_file)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] ✓ Cleared existing file: {output_file}")
    
    # Connect to Cloudant
    client = connect_to_cloudant()
    
    # Initialize counters
    total_records = 0
    batch_num = 0
    skip = 0
    
    try:
        while True:
            batch_num += 1
            batch_start_time = time.time()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print(f"\n[{timestamp}] Fetching batch {batch_num}")
            print(f"Skip: {skip}, Limit: {batch_size}")
            
            # Fetch batch
            records = fetch_batch(
                client=client,
                db_name=db_name,
                design_doc=design_doc,
                view_name=view_name,
                limit=batch_size,
                skip=skip
            )
            
            batch_elapsed = time.time() - batch_start_time
            
            # Check if we got any records
            if not records:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] ✓ No more records to fetch")
                break
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] Records in batch: {len(records)} (fetched in {batch_elapsed:.2f}s)")
            
            # Write batch to file
            write_start = time.time()
            write_batch_to_file(records, output_file)
            write_elapsed = time.time() - write_start
            
            # Update counters
            total_records += len(records)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] Total records processed: {total_records} (written in {write_elapsed:.2f}s)")
            
            # If we got fewer records than the batch size, we've reached the end
            if len(records) < batch_size:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] ✓ Reached end of view (partial batch)")
                break
            
            # Move to next batch
            skip += batch_size
        
        total_elapsed = time.time() - start_time
        end_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print("\n" + "=" * 70)
        print(f"[{end_timestamp}] ✓ FETCH COMPLETED SUCCESSFULLY")
        print("=" * 70)
        print(f"Total batches processed: {batch_num}")
        print(f"Total records fetched: {total_records}")
        print(f"Output file: {output_file}")
        print(f"Total execution time: {total_elapsed:.2f}s ({total_elapsed/60:.2f} minutes)")
        if total_records > 0:
            print(f"Average time per record: {(total_elapsed/total_records)*1000:.2f}ms")
            print(f"Records per second: {total_records/total_elapsed:.2f}")
        print("=" * 70)
        
        return {
            'total_batches': batch_num,
            'total_records': total_records,
            'output_file': output_file,
            'execution_time_seconds': total_elapsed,
            'start_time': start_timestamp,
            'end_time': end_timestamp
        }
    
    except Exception as e:
        total_elapsed = time.time() - start_time
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n[{timestamp}] ✗ Error during fetch operation: {e}")
        print(f"Execution time before error: {total_elapsed:.2f}s")
        import traceback
        traceback.print_exc()
        return {
            'total_batches': batch_num,
            'total_records': total_records,
            'error': str(e),
            'execution_time_seconds': total_elapsed
        }


def main():
    """
    Main function to fetch records from Cloudant view.
    """
    start_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("\n" + "=" * 70)
    print(f"[{start_timestamp}] CLOUDANT VIEW FETCH WITH PAGINATION")
    print("=" * 70 + "\n")
    
    # Configuration
    db_name = "ibm_ids_database"
    design_doc = "greater_than_3"  # Design document name (without '_design/' prefix)
    view_name = ">3"  # View name as shown in screenshot
    output_file = "dormant_ids_batches.jsonl"
    batch_size = 100
    
    try:
        # Fetch all records from the view
        result = fetch_all_records_from_view(
            db_name=db_name,
            design_doc=design_doc,
            view_name=view_name,
            output_file=output_file,
            batch_size=batch_size
        )
        
        if 'error' not in result:
            end_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{end_timestamp}] ✓ All records successfully fetched and saved!")
            print(f"✓ Check '{output_file}' for the results")
        else:
            end_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{end_timestamp}] ✗ Fetch completed with errors")
    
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
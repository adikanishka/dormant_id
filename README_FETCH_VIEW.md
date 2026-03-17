# Fetch Records from Cloudant View with Pagination

This script retrieves records from a Cloudant database view using pagination, processes them in batches, and appends each batch to a flat file in JSON Lines format.

## Features

- ✅ Connects to Cloudant using IBM Cloud SDK
- ✅ Fetches records from database views with pagination
- ✅ Processes records in configurable batches (default: 100 records)
- ✅ Appends batches to a JSON Lines file (`dormant_ids_batches.jsonl`)
- ✅ Handles large datasets efficiently (1M+ records)
- ✅ Progress logging for each batch
- ✅ Modular, reusable functions

## Prerequisites

1. **Python 3.7+**
2. **Required packages** (install via `requirements.txt`):
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment variables** in `.env` file:
   ```
   CLOUDANT_URL=https://your-instance.cloudantnosqldb.appdomain.cloud
   CLOUDANT_APIKEY=your-ibm-cloud-api-key
   ```

## Database Setup

Based on the screenshot, your Cloudant database should have:

- **Database name**: `ibm_ids_database`
- **Design documents** with views:
  - `greater_than_3` design document with `>3` view
  - `less_than_3` design document with `<3` view

### Example Document Structure

```json
{
  "id": "user123@ibm.com",
  "created_date": "2018-01-02",
  "last_login": "2019-02-10",
  "status": "active"
}
```

## Usage

### Basic Usage

Run the script with default settings:

```bash
python fetch_from_cloudant_view.py
```

This will:
- Connect to the `ibm_ids_database` database
- Fetch records from the `greater_than_3/>3` view
- Save results to `dormant_ids_batches.jsonl`
- Use batch size of 100 records

### Customize Configuration

Edit the `main()` function in the script to change:

```python
# Configuration
db_name = "ibm_ids_database"
design_doc = "greater_than_3"  # Design document name
view_name = ">3"               # View name
output_file = "dormant_ids_batches.jsonl"
batch_size = 100               # Records per batch
```

### Fetch from Different Views

To fetch from the `<3` view instead:

```python
design_doc = "less_than_3"
view_name = "<3"
output_file = "active_ids_batches.jsonl"
```

## Output Format

The script creates a **JSON Lines** file where each line is a valid JSON object:

```jsonl
{"id":"user12@ibm.com","created_date":"2017-01-01","last_login":"2018-02-02","status":"active"}
{"id":"user13@ibm.com","created_date":"2016-03-01","last_login":"2019-05-05","status":"inactive"}
{"id":"user14@ibm.com","created_date":"2015-06-15","last_login":"2017-08-20","status":"active"}
```

### Reading the Output File

```python
import json

# Read all records
with open('dormant_ids_batches.jsonl', 'r') as f:
    for line in f:
        record = json.loads(line)
        print(record['id'], record['last_login'])
```

## Progress Logging

The script provides detailed progress information:

```
======================================================================
Fetching records from view: greater_than_3/>3
Database: ibm_ids_database
Output file: dormant_ids_batches.jsonl
Batch size: 100
======================================================================
✓ Connected to Cloudant successfully
✓ Cleared existing file: dormant_ids_batches.jsonl

Fetching batch 1
Skip: 0, Limit: 100
Records in batch: 100
Total records processed: 100

Fetching batch 2
Skip: 100, Limit: 100
Records in batch: 100
Total records processed: 200

Fetching batch 3
Skip: 200, Limit: 100
Records in batch: 50
Total records processed: 250
✓ Reached end of view (partial batch)

======================================================================
✓ FETCH COMPLETED SUCCESSFULLY
======================================================================
Total batches processed: 3
Total records fetched: 250
Output file: dormant_ids_batches.jsonl
======================================================================
```

## Functions

### `connect_to_cloudant()`
Initializes and returns an authenticated Cloudant client.

### `fetch_batch(client, db_name, design_doc, view_name, limit, skip)`
Fetches a single batch of records from a view.

**Parameters:**
- `client`: Cloudant client instance
- `db_name`: Database name
- `design_doc`: Design document name (without `_design/` prefix)
- `view_name`: View name
- `limit`: Number of records to fetch (default: 100)
- `skip`: Number of records to skip (default: 0)

**Returns:** List of records

### `write_batch_to_file(records, filename)`
Appends a batch of records to a JSON Lines file.

**Parameters:**
- `records`: List of records to write
- `filename`: Output file path

### `fetch_all_records_from_view(db_name, design_doc, view_name, output_file, batch_size)`
Main function that orchestrates the entire fetch operation.

**Parameters:**
- `db_name`: Database name
- `design_doc`: Design document name
- `view_name`: View name
- `output_file`: Output file path (default: `dormant_ids_batches.jsonl`)
- `batch_size`: Records per batch (default: 100)

**Returns:** Dictionary with summary statistics

## Performance Considerations

### Memory Efficiency
- Processes records in batches to avoid loading all data into memory
- Suitable for datasets with millions of records
- Batch size can be adjusted based on available memory

### Pagination Strategy
- Uses `skip` and `limit` parameters for pagination
- Automatically detects end of view (partial batch or empty result)
- Continues until no more records are available

### File Handling
- Opens file in append mode for each batch
- Ensures data is written incrementally
- Prevents data loss if script is interrupted

## Error Handling

The script handles common errors:

- **Missing credentials**: Checks for required environment variables
- **Connection errors**: Catches Cloudant API exceptions
- **File I/O errors**: Handles file write failures
- **Empty views**: Gracefully handles views with no records

## Troubleshooting

### "Missing required environment variables"
- Ensure `.env` file exists with `CLOUDANT_URL` and `CLOUDANT_APIKEY`
- Check that values are correct

### "Error fetching batch"
- Verify database name is correct
- Ensure design document and view exist
- Check Cloudant credentials have read access

### "No records to fetch"
- View might be empty
- Check view definition in Cloudant dashboard
- Verify documents match view criteria

## Integration with Workflow

This script can be integrated into the dormant ID detection workflow:

1. **Fetch dormant IDs** from `greater_than_3/>3` view
2. **Process batches** for dormancy analysis
3. **Generate reports** based on fetched data

## Example: Processing Fetched Records

```python
import json

def process_dormant_ids(input_file):
    """Process fetched dormant IDs"""
    dormant_count = 0
    
    with open(input_file, 'r') as f:
        for line in f:
            record = json.loads(line)
            # Process each record
            if record.get('status') == 'inactive':
                dormant_count += 1
                print(f"Dormant ID: {record['id']}")
    
    print(f"Total dormant IDs: {dormant_count}")

# Process the fetched data
process_dormant_ids('dormant_ids_batches.jsonl')
```

## Notes

- The script clears the output file on each run (starts fresh)
- Cloudant metadata (`_id`, `_rev`) is cleaned from output
- Records are written in the order they appear in the view
- Batch size of 100 is recommended for optimal performance

## Support

For issues or questions:
1. Check Cloudant service status
2. Verify credentials and permissions
3. Review error logs for detailed messages
4. Ensure view definitions are correct

---

**Made with Bob**
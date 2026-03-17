# Saving IBM IDs Dataset to Cloudant Database

This guide explains how to save your IBM IDs test dataset to an IBM Cloudant database.

## Prerequisites

1. **IBM Cloud Account**: You need an IBM Cloud account
2. **Cloudant Service**: Create a Cloudant service instance in IBM Cloud
3. **Python 3.7+**: Ensure Python is installed on your system

## Setup Instructions

### Step 1: Install Required Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

This will install:
- `ibmcloudant` - IBM Cloudant SDK for Python
- `ibm-cloud-sdk-core` - IBM Cloud SDK Core
- `python-dotenv` - Environment variable management

### Step 2: Get Your Cloudant Credentials

#### Option A: Using IBM Cloud Console

1. Log in to [IBM Cloud Console](https://cloud.ibm.com/)
2. Navigate to your Cloudant service instance
3. Go to **Service Credentials** tab
4. Click **New Credential** if you don't have one
5. Copy the following values:
   - `url` - Your Cloudant service URL
   - `apikey` - Your IBM Cloud API key

#### Option B: Using IBM Cloud CLI

```bash
# Login to IBM Cloud
ibmcloud login

# Get service credentials
ibmcloud resource service-key <your-cloudant-service-key-name>
```

### Step 3: Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` file and add your credentials:
   ```
   CLOUDANT_URL=https://your-instance.cloudantnosqldb.appdomain.cloud
   CLOUDANT_APIKEY=your-ibm-cloud-api-key
   ```

   **Important**: Never commit the `.env` file to version control!

### Step 4: Run the Script

Execute the script to save data to Cloudant:

```bash
python save_to_cloudant.py
```

The script will:
1. Load data from `ibm_ids_test_dataset.json`
2. Connect to your Cloudant database
3. Create the database if it doesn't exist (default name: `ibm_ids_database`)
4. Save all records in batches of 100
5. Display a summary of the operation

## Script Configuration

You can customize the script by modifying these variables in `save_to_cloudant.py`:

```python
json_file = "ibm_ids_test_dataset.json"  # Source JSON file
db_name = "ibm_ids_database"              # Cloudant database name
batch_size = 100                          # Records per batch
```

## Features

### Bulk Operations
- Uses Cloudant's bulk API for efficient data insertion
- Processes records in configurable batches (default: 100)
- Provides progress updates for each batch

### Error Handling
- Validates environment variables before execution
- Creates database automatically if it doesn't exist
- Reports success/failure for each batch
- Provides detailed error messages

### Document IDs
- Uses IBM ID as the document `_id` for easy retrieval
- Prevents duplicate entries (updates existing if ID matches)

## Querying Your Data

After saving data to Cloudant, you can query it using:

### Python SDK

```python
from ibmcloudant.cloudant_v1 import CloudantV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator

# Initialize client
authenticator = IAMAuthenticator('your-api-key')
client = CloudantV1(authenticator=authenticator)
client.set_service_url('your-cloudant-url')

# Get a specific document by IBM ID
doc = client.get_document(
    db='ibm_ids_database',
    doc_id='IBMid-XXXXXXXXXX'
).get_result()

# Query all documents
result = client.post_all_docs(
    db='ibm_ids_database',
    include_docs=True
).get_result()
```

### Cloudant Dashboard

1. Go to IBM Cloud Console
2. Open your Cloudant service
3. Click **Launch Dashboard**
4. Select your database (`ibm_ids_database`)
5. Browse, search, and query your documents

### Create Indexes for Better Performance

For querying by status or dates, create indexes:

```python
# Create an index on status field
client.post_index(
    db='ibm_ids_database',
    index={
        'fields': ['status']
    },
    name='status-index',
    type='json'
).get_result()

# Query dormant users
result = client.post_find(
    db='ibm_ids_database',
    selector={'status': 'dormant'}
).get_result()
```

## Troubleshooting

### Authentication Errors
- Verify your API key is correct
- Ensure your Cloudant service URL is correct
- Check that your API key has proper permissions

### Connection Errors
- Verify internet connectivity
- Check if Cloudant service is running
- Ensure firewall allows HTTPS connections

### Import Errors
- Run `pip install -r requirements.txt` again
- Verify Python version is 3.7 or higher
- Try creating a virtual environment:
  ```bash
  python -m venv venv
  source venv/bin/activate  # On Windows: venv\Scripts\activate
  pip install -r requirements.txt
  ```

## Security Best Practices

1. **Never commit credentials**: Add `.env` to `.gitignore`
2. **Use IAM authentication**: Preferred over legacy credentials
3. **Rotate API keys**: Regularly update your API keys
4. **Limit permissions**: Use service-specific API keys with minimal required permissions
5. **Use HTTPS**: Always use secure connections (enforced by SDK)

## Additional Resources

- [IBM Cloudant Documentation](https://cloud.ibm.com/docs/Cloudant)
- [Python SDK Documentation](https://github.com/IBM/cloudant-python-sdk)
- [Cloudant Query Language](https://cloud.ibm.com/docs/Cloudant?topic=Cloudant-query)
- [IBM Cloud API Keys](https://cloud.ibm.com/docs/account?topic=account-manapikey)

## Support

For issues or questions:
- IBM Cloud Support: https://cloud.ibm.com/unifiedsupport/supportcenter
- SDK Issues: https://github.com/IBM/cloudant-python-sdk/issues

---

Made with Bob
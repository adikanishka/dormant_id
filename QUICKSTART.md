# Quick Start Guide: Save to Cloudant

Follow these 4 simple steps to save your IBM IDs dataset to Cloudant:

## 1️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

## 2️⃣ Set Up Credentials

Create a `.env` file with your Cloudant credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```
CLOUDANT_URL=https://your-instance.cloudantnosqldb.appdomain.cloud
CLOUDANT_APIKEY=your-ibm-cloud-api-key
```

**Where to find credentials:**
- Go to [IBM Cloud Console](https://cloud.ibm.com/)
- Open your Cloudant service
- Click "Service Credentials" → View credentials
- Copy `url` and `apikey`

## 3️⃣ Run the Script

```bash
python save_to_cloudant.py
```

## 4️⃣ Verify in Cloudant Dashboard

1. Go to IBM Cloud Console
2. Open your Cloudant service
3. Click "Launch Dashboard"
4. You should see `ibm_ids_database` with 1000 documents

---

## What the Script Does

✅ Loads 1000 records from `ibm_ids_test_dataset.json`  
✅ Connects to your Cloudant database  
✅ Creates database if it doesn't exist  
✅ Saves records in batches of 100  
✅ Uses IBM ID as document ID (prevents duplicates)  
✅ Shows progress and summary  

## Customization

Edit these variables in `save_to_cloudant.py`:

```python
json_file = "ibm_ids_test_dataset.json"  # Your data file
db_name = "ibm_ids_database"              # Database name
batch_size = 100                          # Batch size
```

## Need Help?

See [README_CLOUDANT.md](README_CLOUDANT.md) for detailed documentation.

---

Made with Bob
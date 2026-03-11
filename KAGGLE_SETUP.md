# Kaggle API Setup Instructions

## Quick Setup (3 minutes)

### Step 1: Get Your Kaggle API Token
1. **Browser opened**: Go to the API section on the Kaggle settings page
2. Click **"Create New API Token"** button
3. A file named `kaggle.json` will download to your Downloads folder

### Step 2: Move the kaggle.json File
**Option A - PowerShell Command (Easy):**
```powershell
Move-Item -Force "$env:USERPROFILE\Downloads\kaggle.json" "$env:USERPROFILE\.kaggle\kaggle.json"
```

**Option B - Manual:**
1. Open File Explorer
2. Navigate to your Downloads folder
3. Find `kaggle.json` file
4. Move it to: `C:\Users\mirac\.kaggle\kaggle.json`

### Step 3: Verify Setup
Run this command to verify the credentials are working:
```powershell
python download_data.py --dataset2
```

---

## What This Does
- Downloads the ULB Credit Card Fraud Detection dataset from Kaggle
- ~144 MB CSV file with 284,807 transactions
- Places it in: `data/dataset_ulb/creditcard.csv`

---

## Troubleshooting

### Error: "403 Forbidden"
- You need to accept the dataset's terms of use
- Visit: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
- Click "Download" button (this accepts the terms)
- Then run the download script again

### Error: "Could not find kaggle.json"
- Make sure the file is at: `C:\Users\mirac\.kaggle\kaggle.json`
- Check that the .kaggle folder exists
- Verify there are no extra extensions (e.g., kaggle.json.txt)

# Bank Statement PDF to CSV Extractor

A privacy-focused, fully local tool to extract transaction data from PDF bank statements and convert them to CSV format for accounting software.

## Features

- **100% Local Processing** - No data sent to cloud services or AI APIs
- **Dockerized** - No need to install Python or dependencies on your machine
- **Smart Extraction** - Automatically filters out headers, footers, and balance information
- **Flexible Format Support** - Works with various PDF table formats
- **Clean Output** - Generates clean CSV with date, time, description, and amount columns

## Privacy Guarantee

All processing happens locally on your machine inside a Docker container. Your bank statements **never leave your computer**.

## Prerequisites

- Docker and Docker Compose installed on your system
- Your bank statement PDF file

## Quick Start

### 1. Build the Docker Image

```bash
docker-compose build
```

### 2. Extract Transactions from PDF

```bash
# Place your PDF in this directory, then run:
docker-compose run --rm extractor your-statement.pdf

# Or specify a custom output file:
docker-compose run --rm extractor your-statement.pdf -o transactions.csv
```

The CSV file will be created in the same directory.

## Usage Examples

### Basic Usage

```bash
# Extract from statement.pdf → creates statement.csv
docker-compose run --rm extractor statement.pdf
```

### Custom Output File

```bash
# Extract to a specific CSV file
docker-compose run --rm extractor bank_jan_2024.pdf -o january_transactions.csv
```

### View Help

```bash
docker-compose run --rm extractor --help
```

## Output Format

The generated CSV contains the following columns:

| Column      | Description                           |
|-------------|---------------------------------------|
| date        | Transaction date (DD/MM/YY)           |
| payee       | Clean payee name (extracted)          |
| category    | Auto-categorized spending category    |
| description | Full transaction description          |
| amount      | Transaction amount (signed)           |

### Categories

Transactions are automatically categorized into:

**Regular Spending:**
- Digital Services (Spotify, Netflix, Steam, etc.)
- Dine Out (Restaurants, cafes)
- Diving (Scuba gear, dive trips)
- Gaming (Steam, etc.)
- Groceries (Supermarkets, convenience stores)
- Hobbies (Gym, climbing, etc.)
- Housing (Rent, utilities)
- Medical (Clinics, pharmacies)
- Personal Care (Haircuts, salons)
- Socialising (Bars, social dining)
- Transportation (Petrol, Grab, parking)
- Misc (Uncategorized)

**Travel Spending:**
- Activities (Parks, museums, attractions)
- Accommodation (Hotels)
- Flights
- Drinks (Coffee, beverages)
- Meal (Food while traveling)
- Transportation (Airport transfers, local transport)

## Budget Tracker Template

In addition to the extractor, `create_budget_tracker.py` generates a
`Budget_Tracker.xlsx` workbook designed to track and budget the extracted
transactions (ready to upload to Google Sheets).

```bash
# Via Docker (writes Budget_Tracker.xlsx to the current directory):
docker-compose run --rm --entrypoint python extractor /app/create_budget_tracker.py

# Or directly with Python:
python create_budget_tracker.py
```

The generated workbook includes:

- **Categories** - master category/subcategory list used for dropdown validation
- **Budget** - monthly per-category targets
- **Per-account sheets** - separate transaction sheets (Maybank, Bigpay, Wise, Cash) for easy CSV import
- **All Transactions** - combined view across accounts
- **Dashboard** - overview and metrics
- **Import Instructions** - how to load the extracted CSVs

It uses signed amounts (no separate type column) and subcategory-driven
category auto-fill rather than manual category entry.

## How It Works

1. **PDF Parsing**: Uses `pdfplumber` to extract tables from the PDF
2. **Noise Filtering**: Automatically removes headers, footers, balance rows
3. **Pattern Matching**: Identifies dates, times, descriptions, and amounts using regex
4. **Normalization**: Cleans and standardizes the extracted data
5. **CSV Export**: Outputs clean CSV ready for import into accounting software

## Customizing Categories

Categorization rules live in a JSON config file, **not** in the source code, so
your personal data (names, merchants, addresses) is never committed.

1. Copy the template to your local, gitignored config:

   ```bash
   cp config.example.json config.json
   ```

2. Edit `config.json`. It has four sections:

   ```json
   {
     "category_rules": {
       "Digital Services": ["spotify", "netflix", "steam"],
       "Groceries": ["your local store", "familymart"]
     },
     "noise_patterns": ["your account holder name here", "your address line"],
     "payee_aliases": [{ "match": "MAXIS", "replace": "Maxis" }],
     "brand_names": { "spotify": "Spotify" }
   }
   ```

   - **category_rules** — keyword → category mapping
   - **noise_patterns** — header/footer/PII lines to strip from descriptions
   - **payee_aliases** — substring → clean payee name (applied before title-casing)
   - **brand_names** — keyword → canonical brand casing

**Tips:**
- `config.json` is gitignored — put real names/merchants/addresses there only
- Keywords are case-insensitive and match anywhere in the description
- First match wins (order matters!)
- If `config.json` is absent the tool falls back to `config.example.json`
- You can also point at a specific file: `extract.py statement.pdf --config myrules.json`

## Troubleshooting

### No transactions extracted?

The script tries to be smart about detecting transactions, but bank statement formats vary widely. If extraction fails:

1. Check if your PDF has actual text (not scanned images)
2. The script shows a preview of extracted transactions - review what was captured
3. You may need to adjust the extraction patterns for your specific bank format

### How to customize for your bank's format?

Edit `extract.py` and modify:
- `_parse_row()` - adjust date/time/amount regex patterns
- `_is_header_row()` - add your bank's header keywords
- `_is_balance_row()` - add balance row patterns

Then rebuild: `docker-compose build`

### Getting text from scanned PDFs?

If your PDF is a scanned image rather than text, you'll need OCR. Consider:
- Using your bank's online portal to download text-based PDFs
- Converting to text-based PDF first using OCR tools
- Or switch to Option 2 (local AI with OCR) for scanned documents

## File Structure

```
.
├── extract.py           # Main extraction script
├── create_budget_tracker.py  # Budget tracker spreadsheet generator
├── config.example.json  # Generic categorization rules template (committed)
├── config.json          # Your personal rules (gitignored, create from example)
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container definition
├── docker-compose.yml  # Easy orchestration
├── .gitignore          # Prevents committing sensitive files
└── README.md           # This file
```

## Security Notes

- The `.gitignore` is configured to **never commit PDF or CSV files**
- Always verify the generated CSV before importing to accounting software
- Keep your PDF files secure and delete them after extraction if no longer needed

## Advanced: Running Without Docker

If you prefer to run directly with Python:

```bash
# Install dependencies
pip install -r requirements.txt

# Run extraction
python extract.py your-statement.pdf
```

## License

This tool is provided as-is for personal use. Use at your own discretion.

## Contributing

Feel free to modify the extraction patterns to better suit your bank's statement format.

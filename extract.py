#!/usr/bin/env python3
"""
Bank Statement PDF to CSV Extractor - Maybank Format

Extracts transaction data from Maybank PDF bank statements and outputs clean CSV.
Handles multi-line descriptions and Maybank-specific formatting.
"""

import pdfplumber
import pandas as pd
import re
import sys
import csv
from pathlib import Path
import argparse


class MaybankStatementExtractor:
    def __init__(self, pdf_path, output_path=None, travel_mode=False):
        self.pdf_path = Path(pdf_path)
        self.output_path = output_path or self.pdf_path.with_suffix('.csv')
        self.transactions = []
        self.travel_mode = travel_mode

        # Category rules - customize these as needed
        self.category_rules = {
            # Regular spending categories
            'Digital Services': [
                'spotify', 'netflix', 'classpass', 'aws', 'steam', 'bookmyshow',
                'wise payments', 'razorpay', 'maxis'
            ],
            'Dine Out': [
                'tastebud', 'burger king', 'myburgerlab', 'christine',
                'cabana', 'robataya', 'jeju bingsu', 'heytea', 'myburgerlab',
                'hometown hainan', 'kin rai dee', 'the barn', 'dip n dip'
            ],
            'Diving': [
                'bjb scuba', 'scubatex', 'scuba', 'dive', 'diving'
            ],
            'Gaming': [
                'steam', 'steamgames'
            ],
            'Groceries': [
                'kk super mart', 'familymart', 'watson', '99 speedmart',
                'jaya grocer', 'hyeong jin mart', 'bilabila mart', 'aman mini mart'
            ],
            'Hobbies': [
                'f45', 'camp five', 'viewnet computer'
            ],
            'Housing': [
                'redacted payee', 'air selangor', 'timedotcom', 'time dotcom',
                'tenaga nasional', 'mtrustee', 'maxis'
            ],
            'Medical': [
                'klinik', 'mediviron', 'caring pharmacy', 'pharmacy'
            ],
            'Personal Care': [
                'huuk barbershop', 'barbershop'
            ],
            'Socialising': [
                'taps beer', 'brussels', 'beer', 'bar', 'peko peko'
            ],
            'Transportation': [
                'petron', 'shell', 'express rail', 'putrajaya sentral',
                'motorcyc', 'parking'
            ],
            'Transfer': [
                'bigpay'
            ],

            # Travel categories (used when travel_mode=True)
            'Activities': [
                'zoo', 'park', 'museum', 'aquarium', 'theme park', 'bookmyshow',
                'oc sunway', 'isetan', 'kamikaze'
            ],
            'Accommodation': [
                'hotel', 'hostel', 'airbnb', 'booking'
            ],
            'Flights': [
                'airasia', 'malindo', 'malaysia airlines', 'flight'
            ],
        }

    def _categorize_transaction(self, description):
        """
        Categorize transaction based on description.
        Returns category name or empty string if no match found.
        """
        text = description.lower()

        # Check each category
        for category, keywords in self.category_rules.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    return category

        # Default: return empty string to let accounting software handle it
        return ''

    def extract_transactions(self):
        """Extract transactions from all pages of the PDF"""
        print(f"📄 Opening PDF: {self.pdf_path}")

        with pdfplumber.open(self.pdf_path) as pdf:
            print(f"📊 Found {len(pdf.pages)} page(s)")

            for page_num, page in enumerate(pdf.pages, 1):
                print(f"   Processing page {page_num}...")
                self._process_page_text(page, page_num)

        print(f"✓ Extracted {len(self.transactions)} transactions")
        return self.transactions

    def _process_page_text(self, page, page_num):
        """Extract and process text from page"""
        text = page.extract_text()
        if not text:
            return

        lines = text.split('\n')
        current_transaction = None

        # NOTE: Known limitation - transactions split across page boundaries
        # Sometimes a transaction at the end of a page has only the pattern keyword
        # (e.g., "SALE DEBIT", "PAYMENT VIA MYDEBIT", "SVG GIRO CR") and the merchant
        # name appears on the next page. These will be extracted as incomplete transactions
        # with the pattern as the payee. They can be identified by:
        # - Payee names like "Sale Debit", "Payment Via Mydebit", "Svg Giro Cr"
        # - Correct amount is preserved
        # - You can manually match them with continuation text if needed

        for line_num, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            # Try to parse as transaction line (starts with date DD/MM/YY)
            transaction_match = self._parse_transaction_line(line)

            if transaction_match:
                # Save previous transaction
                if current_transaction:
                    self.transactions.append(current_transaction)

                # Start new transaction
                current_transaction = transaction_match
                current_transaction['source'] = f"page_{page_num}_line_{line_num}"

            elif current_transaction:
                # This might be a continuation of the description
                # Skip if it's noise
                if self._is_noise(line):
                    continue

                # Add to description if it looks like a continuation
                if self._is_description_continuation(line):
                    current_transaction['description'] += ' ' + line

        # Don't forget the last transaction
        if current_transaction:
            self.transactions.append(current_transaction)

    def _parse_transaction_line(self, line):
        """
        Parse a transaction line that starts with date and amount.
        Format: DD/MM/YY DESCRIPTION AMOUNT+/- BALANCE
        Example: "01/11/25 REV PREAUTH MYDEBIT 3.00+ 22,136.02"
        """
        # Pattern: date at start, amount with +/- near end, optional balance at end
        # Date: DD/MM/YY
        # Amount: number with optional comma, decimal point, and +/- sign
        # Balance: optional number at the end

        pattern = r'^(\d{2}/\d{2}/\d{2})\s+(.+?)\s+(\d{1,3}(?:,\d{3})*\.\d{2})([+-])\s+(?:\d{1,3}(?:,\d{3})*\.\d{2})?'

        match = re.match(pattern, line)
        if match:
            date_str = match.group(1)
            description = match.group(2).strip()
            amount = match.group(3).replace(',', '')
            sign = match.group(4)

            # Convert date from DD/MM/YY to YYYY-MM-DD
            day, month, year = date_str.split('/')
            # Assume 20XX for years
            full_year = f"20{year}"
            date = f"{full_year}-{month}-{day}"

            # Apply sign to amount
            if sign == '-':
                amount = f"-{amount}"

            return {
                'date': date,
                'description': description,
                'amount': amount
            }

        return None

    def _is_description_continuation(self, line):
        """Check if line is a continuation of transaction description"""
        # Skip if it looks like a date line
        if re.match(r'^\d{2}/\d{2}/\d{2}', line):
            return False

        # Skip if it's just numbers (likely amounts or balances)
        if re.match(r'^[\d,.\s+-]+$', line):
            return False

        # Skip if it contains typical header/footer keywords
        if self._is_noise(line):
            return False

        # If it contains letters and is short-ish, it's probably a description continuation
        if re.search(r'[a-zA-Z]', line) and len(line) < 150:
            return True

        return False

    def _is_noise(self, text):
        """Check if text is header, footer, or other noise"""
        text_lower = text.lower()

        noise_patterns = [
            'beginning balance',
            'ending balance',
            'total credit',
            'total debit',
            'entry date',
            'transaction description',
            'transaction amount',
            'statement balance',
            'tarikh masuk',
            'butir urusniaga',
            'jumlah urusniaga',
            'baki penyata',
            'protected by pidm',
            'malayan banking',
            'account number',
            'statement date',
            'nombor akaun',
            'muka/',
            'page :',
            '進支',
            '戶口',
            'perhation',
            'semua maklumat',
            'tempoh 21 hari',
            'all items and balances',
            'sila beritahu kami',
            'please notify',
            'kuala lumpur, malaysia',
            '14th floor',
            'menara maybank',
            'jalan tun perak',
            'jalan tun razak',
            'bangsar south',
            'tower a',
            'redacted unit',
            'redacted account holder',
            'savings account',
        ]

        return any(pattern in text_lower for pattern in noise_patterns)

    def _extract_payee(self, description):
        """
        Extract clean payee name from noisy bank description.
        Handles Malaysian bank transaction formats including FPX, MyDebit, transfers, etc.
        """
        desc_upper = description.upper()
        payee = None

        # Pattern 1: PRE-AUTH DEBIT (temporary authorization holds)
        # Format: "PRE-AUTH DEBIT [PAYEE WITH LOCATION] SALE DEBIT" or "PRE-AUTH DEBIT [LOCATION] PREAUTH DEBIT"
        if 'PRE-AUTH DEBIT' in desc_upper or 'PREAUTH DEBIT' in desc_upper:
            # Check for SALE DEBIT pattern first (more specific)
            if 'SALE DEBIT' in desc_upper:
                match = re.search(r'PRE-AUTH DEBIT\s+(.+?)\s+SALE DEBIT', description, re.IGNORECASE)
                if match:
                    payee = match.group(1).strip()
            else:
                # Pattern: PRE-AUTH DEBIT [LOCATION], [COUNTRY] PREAUTH DEBIT
                match = re.search(r'PRE-AUTH DEBIT\s+(.+?)\s+PREAUTH DEBIT', description, re.IGNORECASE)
                if match:
                    payee = match.group(1).strip()

        # Pattern 2: FPX PAYMENT FR A/
        # Format: "FPX PAYMENT FR A/ [ID]* [COMPANY]" or "FPX PAYMENT FR A/ [COMPANY]"
        # Extract what's between "FPX PAYMENT FR A/" and end keywords
        elif 'FPX PAYMENT FR A/' in desc_upper:
            # Extract everything after "FPX PAYMENT FR A/"
            match = re.search(r'FPX PAYMENT FR A/\s+(.+?)$', description, re.IGNORECASE)
            if match:
                full_text = match.group(1).strip()

                # Remove payment gateway suffixes that appear at the end (not company names)
                end_keywords = [
                    'DUITNOW ONLINE BANKI',
                ]

                payee = full_text
                # Remove end keywords if found
                for keyword in end_keywords:
                    if keyword in full_text.upper():
                        # Extract everything before the keyword
                        parts = re.split(re.escape(keyword), full_text, flags=re.IGNORECASE)
                        payee = parts[0].strip()
                        break

                # Clean up: remove trailing asterisk and spaces
                payee = re.sub(r'\s*\*\s*$', '', payee)

        # Pattern 3: IBK FUND TFR FR A/C (debits/transfers out)
        # Format: "IBK FUND TFR FR A/C [PAYEE]* [reference]" or "IBK FUND TFR FR A/C [PAYEE] [reference]"
        # Try with asterisk first, then fall back to other patterns
        elif 'IBK FUND TFR FR A/C' in desc_upper:
            # Try with asterisk first
            match = re.search(r'A/C\s+(.+?)\s*\*', description, re.IGNORECASE)
            if not match:
                # No asterisk - stop at QR code, MBBQR, DUITNOW, or reference notes (& lowercase)
                match = re.search(r'A/C\s+(.+?)(?:\s+&\s+[a-z]|\s+QR\d+|\s+MBBQR|\s+DUITNOW|\s+MBB\s+CT)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 3b: IBK FUND TFR TO A/C (credits/refunds coming in)
        # Format: "IBK FUND TFR TO A/C [PAYEE]* [reference/note]"
        elif 'IBK FUND TFR TO A/C' in desc_upper:
            # Try with asterisk first
            match = re.search(r'TO A/C\s+(.+?)\s*\*', description, re.IGNORECASE)
            if not match:
                # No asterisk - stop at common reference patterns
                match = re.search(r'TO A/C\s+(.+?)(?:\s+[A-Z][a-z]+\s+[A-Z][a-z]+\s+[A-Z]|\s+RF\d+)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 4: TRANSFER FROM A/C
        # Format: "TRANSFER FROM A/C [PAYEE]* [reference]" or "TRANSFER FROM A/C [PAYEE] [Lowercase_reference]"
        # The asterisk or word starting with uppercase followed by lowercase is the delimiter
        elif 'TRANSFER FROM A/C' in desc_upper:
            match = re.search(r'A/C\s+(.+?)\s*\*', description, re.IGNORECASE)
            if not match:
                # No asterisk - stop at reference starting with uppercase then lowercase (e.g., "Sender") or 9+ digit numeric reference
                match = re.search(r'A/C\s+(.+?)(?:\s+[A-Z][a-z]{2,}|\s+\d{9,}|$)', description)
            if match:
                payee = match.group(1).strip()

        # Pattern 5: PYMT FROM A/C
        # Format: "PYMT FROM A/C [PAYEE] [long_reference_code]"
        # Special handling for GrabPay and others with long alphanumeric references
        elif 'PYMT FROM A/C' in desc_upper:
            # Try with asterisk first
            match = re.search(r'A/C\s+(.+?)\s*\*', description, re.IGNORECASE)
            if not match:
                # No asterisk - stop at long alphanumeric reference (e.g., GrabPay codes)
                match = re.search(r'A/C\s+(.+?)(?:\s+[A-Za-z0-9]{15,}|\s+MBBQR|\s+QR\s+PAY)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 6: PAYMENT VIA MYDEBIT
        # Format: "PAYMENT VIA MYDEBIT [PAYEE]* [LOCATION] PAYMENT VIA MYDEBIT" or "PAYMENT VIA MYDEBIT [PAYEE LOCATION] PAYMENT VIA MYDEBIT"
        elif 'PAYMENT VIA MYDEBIT' in desc_upper:
            # Try with asterisk first (stops before location)
            match = re.search(r'MYDEBIT\s+(.+?)\s*\*', description, re.IGNORECASE)
            if not match:
                # No asterisk - capture everything up to "PAYMENT VIA MYDEBIT" (includes location)
                match = re.search(r'MYDEBIT\s+(.+?)\s+PAYMENT\s+VIA\s+MYDEBIT', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 7: PRE-AUTH MYDEBIT
        elif 'PRE-AUTH MYDEBIT' in desc_upper:
            match = re.search(r'PRE-AUTH MYDEBIT\s+(.+?)(?:\s+KUALA LUMPUR|\s+SELANGOR|\s+PRE-AUTH|$)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 8: REV PREAUTH MYDEBIT (reversals)
        elif 'REV PREAUTH' in desc_upper:
            match = re.search(r'REV PREAUTH MYDEBIT\s+(.+?)(?:\s+KUALA LUMPUR|\s+REV\s+PREAUTH|$)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 9: SALE DEBIT
        # Format: "SALE DEBIT [PAYEE WITH LOCATION] SALE DEBIT"
        # Extract middle part between two "SALE DEBIT" occurrences
        elif 'SALE DEBIT' in desc_upper and not 'PRE-AUTH' in desc_upper:
            match = re.search(r'SALE DEBIT\s+(.+?)\s+SALE DEBIT', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 10: PRE-AUTH REFUND (temporary authorization refunds)
        # Format: "PRE-AUTH REFUND [PAYEE WITH LOCATION] PRE-AUTH REFUND" or "PRE-AUTH REFUND [LOCATION] SALE DEBIT"
        elif 'PRE-AUTH REFUND' in desc_upper:
            # Check for PRE-AUTH REFUND pattern first
            match = re.search(r'PRE-AUTH REFUND\s+(.+?)\s+PRE-AUTH REFUND', description, re.IGNORECASE)
            if not match and 'SALE DEBIT' in desc_upper:
                # Alternative pattern: PRE-AUTH REFUND [LOCATION] SALE DEBIT
                match = re.search(r'PRE-AUTH REFUND\s+(.+?)\s+SALE DEBIT', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 11: E-GIRO DEBIT / SVG GIRO CR
        elif 'GIRO' in desc_upper:
            # Stop at reference codes like RF30383631-4129 or long numeric references
            match = re.search(r'(?:E-GIRO DEBIT|SVG GIRO CR)\s+(.+?)(?:\s+RF\d+|\s+\d{9,}|\s+[A-Z][a-z]+\s+[A-Z][a-z]+\s+\d{4}|$)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()
            elif 'E-GIRO DEBIT' in desc_upper:
                # Sometimes there's nothing after it
                payee = "E-Giro Payment"

        # Pattern 12: REFUND SALE
        elif 'REFUND SALE' in desc_upper:
            match = re.search(r'REFUND SALE\s+(.+?)(?:\s+PETALING|\s+KUALA|$)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # Pattern 13: Book Transfer Third
        elif 'BOOK TRANSFER' in desc_upper:
            match = re.search(r'BOOK TRANSFER\s+(?:THIRD\s+)?(.+?)(?:\s+CPAYAUTOPAY|$)', description, re.IGNORECASE)
            if match:
                payee = match.group(1).strip()

        # If no pattern matched, use the whole description
        if not payee:
            payee = description

        # Final cleanup
        # Remove trailing asterisks only (not embedded ones like Google*Service)
        payee = re.sub(r'\*+$', '', payee)

        # Remove trailing dashes
        payee = re.sub(r'[\s\-]+$', '', payee)

        # Clean up spacing
        payee = ' '.join(payee.split())

        # Special cases: simplify specific merchant names
        if 'MAXIS' in payee.upper():
            payee = "Maxis"
        elif 'REDACTED ACCOUNT HOLDER' in payee.upper():
            payee = "Bigpay"

        # Title case for better readability
        payee = payee.title()

        # Special handling for known brands (keep proper casing)
        payee_lower = payee.lower()
        if 'spotify' in payee_lower:
            payee = 'Spotify'
        elif 'netflix' in payee_lower:
            payee = 'Netflix'
        elif 'steam' in payee_lower or 'steamgames' in payee_lower:
            payee = 'Steam'
        elif 'classpass' in payee_lower:
            payee = 'Classpass'
        elif 'shopee' in payee_lower:
            payee = 'Shopee'
        elif 'wise payments' in payee_lower or 'wise payment' in payee_lower:
            payee = 'Wise'

        return payee if payee else description

    def clean_transactions(self):
        """Clean and normalize extracted transactions"""
        print(f"🧹 Cleaning transactions...")

        cleaned = []
        for trans in self.transactions:
            # Skip if missing essential data
            if not trans.get('date') or not trans.get('description'):
                continue

            # Skip if description is noise
            if self._is_noise(trans['description']):
                continue

            # Clean description - remove extra whitespace and asterisks
            desc = trans['description']
            desc = ' '.join(desc.split())  # Normalize whitespace
            desc = desc.replace(' *', '')  # Remove trailing asterisks
            desc = desc.strip()

            # Skip if description is too short (likely noise)
            if len(desc) < 3:
                continue

            trans['description'] = desc

            # Extract clean payee name
            trans['payee'] = self._extract_payee(desc)

            # Categorize transaction
            trans['category'] = self._categorize_transaction(desc)

            cleaned.append(trans)

        self.transactions = cleaned
        print(f"✓ {len(self.transactions)} valid transactions after cleaning")
        return self.transactions

    def to_csv(self):
        """Export transactions to CSV"""
        if not self.transactions:
            print("⚠️  No transactions to export")
            return

        print(f"💾 Exporting to CSV: {self.output_path}")

        # Create DataFrame
        df = pd.DataFrame(self.transactions)

        # Select and reorder columns
        output_columns = ['date', 'payee', 'category', 'description', 'amount']
        df = df[output_columns]

        # Export to CSV with consistent quoting
        df.to_csv(self.output_path, index=False, quoting=csv.QUOTE_ALL)
        print(f"✅ Exported {len(df)} transactions to {self.output_path}")

        # Show preview
        print("\n📋 Preview (first 10 rows):")
        print(df.head(10).to_string(index=False))

        if len(df) > 10:
            print(f"\n... and {len(df) - 10} more transactions")

    def run(self):
        """Run the complete extraction pipeline"""
        try:
            self.extract_transactions()
            self.clean_transactions()
            self.to_csv()
            return True
        except Exception as e:
            print(f"❌ Error: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc()
            return False


def main():
    parser = argparse.ArgumentParser(
        description='Extract Maybank statement transactions from PDF to CSV',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python extract.py statement.pdf
  python extract.py statement.pdf -o transactions.csv
        """
    )

    parser.add_argument('pdf_file', help='Path to the PDF bank statement')
    parser.add_argument('-o', '--output', help='Output CSV file path (default: same name as PDF)')

    args = parser.parse_args()

    # Check if PDF exists
    pdf_path = Path(args.pdf_file)
    if not pdf_path.exists():
        print(f"❌ Error: PDF file not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    # Run extraction
    extractor = MaybankStatementExtractor(pdf_path, args.output)
    success = extractor.run()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
